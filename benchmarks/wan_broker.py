"""Host-side broker: the only path from the agent's container to the generator.

The container holds no generator credential. What it holds is a stdio MCP bridge
(benchmarks/assets/creator_video/wan_bridge.py) that forwards a tool call to a
UNIX socket this broker opens for one run. The broker then calls the generator
with the key that stays in the harness process, writes the result into the
workspace and records the attempt in a ledger the container cannot reach.

What the broker refuses matters as much as what it forwards:

- The only inputs are a prompt and the id of a first frame this run generated.
  No URL, no path and no model id crosses the socket, so a tool call cannot make
  the harness fetch an arbitrary address, write an arbitrary file or call a
  model the profile does not pin.
- Every accepted call is counted before it is made, so a failed call still
  costs budget, and a refused call costs nothing.
- The ledger keeps the prompt, the model, the outcome and the digest of what
  was written. It keeps no key and no signed URL.
"""
from __future__ import annotations

import hashlib
import json
import os
import socket
import subprocess
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from benchmarks.wan_generator import GeneratorError, ServiceError, WanClient, WanWire, sanitize

#: Where generated files land inside the workspace, relative to its root. The
#: stock producer keeps its work under ./video-out, so this sits beside it.
OUTPUT_DIR = "video-out/wan"

MAX_REQUEST_CHARS = 1_000_000
PROBE_TIMEOUT_S = 60
#: How often the accept loop wakes to notice that the broker is stopping.
ACCEPT_TIMEOUT_S = 0.5
IMAGE = "image"
VIDEO = "video"


@dataclass
class Budget:
    """The profile's per-run caps. Inclusive, and every call is counted."""

    first_frame_calls_max: int
    video_takes_max: int
    generation_calls_max: int
    first_frame_calls: int = 0
    video_takes: int = 0
    generation_calls: int = 0

    def refusal(self, kind: str) -> Optional[str]:
        if self.generation_calls >= self.generation_calls_max:
            return f"the run has used all {self.generation_calls_max} generation calls"
        if kind == IMAGE and self.first_frame_calls >= self.first_frame_calls_max:
            return f"the run has used all {self.first_frame_calls_max} first-frame calls"
        if kind == VIDEO and self.video_takes >= self.video_takes_max:
            return f"the run has used all {self.video_takes_max} video takes"
        return None

    def spend(self, kind: str) -> None:
        self.generation_calls += 1
        if kind == IMAGE:
            self.first_frame_calls += 1
        else:
            self.video_takes += 1

    def remaining(self) -> Dict[str, int]:
        return {
            "first_frame_calls": self.first_frame_calls_max - self.first_frame_calls,
            "video_takes": self.video_takes_max - self.video_takes,
            "generation_calls": self.generation_calls_max - self.generation_calls,
        }


def probe_video(ffprobe: str, path: Path) -> Dict[str, float]:
    """Measure one video the harness just wrote: duration, width and height."""
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-protocol_whitelist", "file",
            "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height:format=duration",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        timeout=PROBE_TIMEOUT_S,
        check=False,
    )
    if proc.returncode != 0:
        raise ServiceError(
            "the downloaded video could not be read by ffprobe: "
            + sanitize(proc.stderr.strip().splitlines()[:1])
        )
    try:
        data = json.loads(proc.stdout)
        stream = data["streams"][0]
        return {
            "duration_s": round(float(data["format"]["duration"]), 3),
            "width": int(stream["width"]),
            "height": int(stream["height"]),
        }
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise ServiceError(
            f"ffprobe answered in an unreadable way: {type(exc).__name__}"
        ) from None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class GenerationBroker:
    """One run's generator path: socket, budget, ledger and output files."""

    def __init__(
        self,
        *,
        client: WanClient,
        wire: WanWire,
        budget: Budget,
        workspace: Path,
        ledger_path: Path,
        socket_path: Path,
        ffprobe: str,
    ):
        self._client = client
        self._wire = wire
        self._budget = budget
        self._workspace = Path(workspace)
        self._ledger_path = Path(ledger_path)
        self._socket_path = Path(socket_path)
        self._ffprobe = ffprobe
        self._lock = threading.Lock()
        self._stopping = threading.Event()
        self._records: List[Dict] = []
        self._frames: Dict[str, Tuple[bytes, str]] = {}
        self._server: Optional[socket.socket] = None
        self._thread: Optional[threading.Thread] = None

    # --- lifecycle ----------------------------------------------------------

    def __enter__(self) -> "GenerationBroker":
        self.start()
        return self

    def __exit__(self, *_exc_info) -> bool:
        self.stop()
        return False

    def start(self) -> None:
        self._ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self._socket_path.parent.mkdir(parents=True, exist_ok=True)
        if self._socket_path.exists():
            self._socket_path.unlink()
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(str(self._socket_path))
        os.chmod(self._socket_path, 0o600)
        server.listen(4)
        server.settimeout(ACCEPT_TIMEOUT_S)
        self._stopping.clear()
        self._server = server
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stopping.set()
        server, self._server = self._server, None
        if server is not None:
            server.close()
        if self._thread is not None:
            self._thread.join(timeout=5)
            self._thread = None
        try:
            self._socket_path.unlink()
        except FileNotFoundError:
            pass

    @property
    def records(self) -> List[Dict]:
        with self._lock:
            return [dict(record) for record in self._records]

    # --- connections --------------------------------------------------------

    def _accept_loop(self) -> None:
        server = self._server
        while not self._stopping.is_set():
            try:
                connection, _address = server.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            self._record({"event": "connect", "at": _now()})
            threading.Thread(target=self._serve, args=(connection,), daemon=True).start()

    def _serve(self, connection: socket.socket) -> None:
        with connection:
            reader = connection.makefile("r", encoding="utf-8")
            writer = connection.makefile("w", encoding="utf-8")
            while True:
                line = reader.readline(MAX_REQUEST_CHARS + 1)
                if not line:
                    return
                if len(line) > MAX_REQUEST_CHARS:
                    self._write(writer, _failure("invalid_request", "the request is too long"))
                    continue
                try:
                    request = json.loads(line)
                except ValueError:
                    self._write(writer, _failure("invalid_request", "the request is not JSON"))
                    continue
                if not isinstance(request, dict):
                    self._write(writer, _failure("invalid_request", "the request is not an object"))
                    continue
                self._dispatch(request, writer)

    def _dispatch(self, request: Dict, writer) -> None:
        operation = request.get("op")
        if operation == "hello":
            self._record({"event": "tools_offered", "at": _now()})
            self._write(writer, {"event": "result", "ok": True, "kind": "hello"})
            return
        if operation == IMAGE:
            self._generate(IMAGE, request, writer)
            return
        if operation == VIDEO:
            self._generate(VIDEO, request, writer)
            return
        self._write(writer, _failure("invalid_request", "unknown operation"))

    # --- generation ---------------------------------------------------------

    def _generate(self, kind: str, request: Dict, writer) -> None:
        prompt = request.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            self._write(writer, _failure("invalid_request", "the prompt is empty"))
            return
        if len(prompt) > self._wire.max_prompt_chars:
            self._write(
                writer,
                _failure(
                    "invalid_request",
                    f"the prompt is longer than {self._wire.max_prompt_chars} characters",
                ),
            )
            return
        first_frame: Optional[Tuple[bytes, str]] = None
        if kind == VIDEO:
            frame_id = request.get("first_frame_id")
            with self._lock:
                first_frame = self._frames.get(str(frame_id or ""))
            if first_frame is None:
                self._write(
                    writer,
                    _failure(
                        "invalid_request",
                        "first_frame_id must name a first frame this run generated",
                    ),
                )
                return
        with self._lock:
            refusal = self._budget.refusal(kind)
            if refusal is None:
                self._budget.spend(kind)
                number = (
                    self._budget.first_frame_calls
                    if kind == IMAGE
                    else self._budget.video_takes
                )
            remaining = self._budget.remaining()
        if refusal is not None:
            self._record(
                {
                    "event": "refused",
                    "kind": kind,
                    "reason": refusal,
                    "at": _now(),
                }
            )
            self._write(writer, _failure("budget_exhausted", refusal, remaining))
            return

        name = f"first-frame-{number:02d}" if kind == IMAGE else f"take-{number:02d}"
        model = self._wire.image_model if kind == IMAGE else self._wire.video_model
        started = time.monotonic()
        record = {
            "event": "attempt",
            "kind": kind,
            "id": name,
            "model": model,
            "prompt": prompt,
            "started_at": _now(),
        }
        if first_frame is not None:
            record["first_frame_id"] = str(request.get("first_frame_id"))
        try:
            if kind == IMAGE:
                image = self._client.generate_image(prompt)
                data, extension = image.data, image.extension
                measured: Dict[str, object] = {"width": image.width, "height": image.height}
                mime = image.mime
                record["request_id"] = image.request_id
            else:
                assert first_frame is not None
                video = self._client.generate_video(
                    prompt,
                    first_frame[0],
                    first_frame[1],
                    lambda message: self._write(
                        writer,
                        {"event": "progress", "message": message, "elapsed_s": round(time.monotonic() - started, 1)},
                    ),
                )
                data, extension, mime = video.data, "mp4", ""
                record["task_id"] = video.task_id
                record["request_id"] = video.request_id
                measured = {}
        except GeneratorError as exc:
            self._finish(record, started, status=exc.kind, error=sanitize(exc), code=exc.code)
            self._write(writer, _failure("service_error", sanitize(exc), remaining))
            return
        except Exception as exc:  # isolation point: one call must not sink the run
            message = f"the broker failed unexpectedly: {type(exc).__name__}"
            self._finish(record, started, status="unclassified", error=message)
            self._write(writer, _failure("service_error", message, remaining))
            return

        relative = f"{OUTPUT_DIR}/{name}.{extension}"
        path = self._workspace / relative
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            if kind == VIDEO:
                measured = probe_video(self._ffprobe, path)
        except GeneratorError as exc:
            path.unlink(missing_ok=True)
            self._finish(record, started, status=exc.kind, error=sanitize(exc), code=exc.code)
            self._write(writer, _failure("service_error", sanitize(exc), remaining))
            return
        except OSError as exc:
            path.unlink(missing_ok=True)
            message = f"the generated file could not be written: {exc.strerror or type(exc).__name__}"
            self._finish(record, started, status="harness_error", error=message)
            self._write(writer, _failure("service_error", message, remaining))
            return

        digest = hashlib.sha256(data).hexdigest()
        if kind == IMAGE:
            with self._lock:
                self._frames[name] = (data, mime)
        record.update(
            {
                "file": relative,
                "sha256": digest,
                "bytes": len(data),
                **{key: value for key, value in measured.items() if value is not None},
            }
        )
        self._finish(record, started, status="ok")
        self._write(
            writer,
            {
                "event": "result",
                "ok": True,
                "kind": kind,
                "id": name,
                "file": relative,
                "sha256": digest,
                "bytes": len(data),
                **{key: value for key, value in measured.items() if value is not None},
                "remaining": remaining,
            },
        )

    # --- ledger -------------------------------------------------------------

    def _finish(self, record: Dict, started: float, *, status: str, error: str = "", code: str = "") -> None:
        record.update(
            {
                "status": status,
                "ended_at": _now(),
                "elapsed_s": round(time.monotonic() - started, 2),
            }
        )
        if error:
            record["error"] = error
        if code:
            record["code"] = code
        self._record(record)

    def _record(self, record: Dict) -> None:
        line = json.dumps(record, ensure_ascii=True, sort_keys=True)
        with self._lock:
            self._records.append(record)
            with open(self._ledger_path, "a", encoding="utf-8") as handle:
                handle.write(line + "\n")
                handle.flush()

    @staticmethod
    def _write(writer, payload: Dict) -> None:
        writer.write(json.dumps(payload, ensure_ascii=True) + "\n")
        writer.flush()


def _failure(kind: str, message: str, remaining: Optional[Dict[str, int]] = None) -> Dict:
    payload = {"event": "result", "ok": False, "kind": kind, "message": message}
    if remaining is not None:
        payload["remaining"] = remaining
    return payload
