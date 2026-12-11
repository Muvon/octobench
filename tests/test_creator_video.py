"""Offline acceptance tests for the rendered-short track.

No model, no Docker and no paid call: the generator service is a loopback HTTP
fake, the agent is a script that drives the real stdio bridge against the real
broker, and the judge is a stub that records the file it was handed. What runs
for real is everything between them: the Wan client, the broker, the budget, the
ledger, the bridge, the selection rules and the sealing.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import uuid
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import yaml

from benchmarks import creative_video
from benchmarks.base import RunContext
from benchmarks.creative_video import (
    AmbiguousDelivery,
    CaptureError,
    CreativeVideoAdapter,
    NoDelivery,
    NotAGeneratorTake,
    scan_workspace,
    seal_take,
    select_take,
)
from benchmarks.registry import build_adapter
from benchmarks.wan_generator import HarnessConfigError, WanClient, WanWire
from judges import video_judge
from providers.base import ProviderRunResult

REPO_ROOT = Path(__file__).resolve().parents[1]
BRIDGE = REPO_ROOT / "benchmarks" / "assets" / "creator_video" / "wan_bridge.py"
CAPABILITY_FILE = REPO_ROOT / "benchmarks" / "assets" / "creator_video" / "image-gen-octobench-wan.toml"
PROFILE_ID = "producer.rendered-short.04"

API_KEY = "sk-test-key-0123456789"
PNG = b"\x89PNG\r\n\x1a\n" + b"first frame pixels " * 16


def take_bytes(number: int) -> bytes:
    return b"\x00\x00\x00\x18ftypmp42" + f"take {number} ".encode() * 32


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _header(record: dict, name: str) -> str | None:
    """One request header, read the way HTTP reads it: the name ignores case."""
    wanted = name.lower()
    return next((value for key, value in record["headers"].items() if key.lower() == wanted), None)


# --------------------------------------------------------------------------- #
# A loopback stand-in for the Token Plan host
# --------------------------------------------------------------------------- #


class FakeService:
    """The four endpoints the profile pins, on 127.0.0.1."""

    def __init__(
        self,
        *,
        image_status: int = 200,
        video_status: int = 200,
        image_error: dict | None = None,
        video_error: dict | None = None,
        task_status: str = "SUCCEEDED",
        polls_before_done: int = 1,
        video_limit: int | None = None,
    ):
        self.image_status = image_status
        self.video_status = video_status
        self.image_error = image_error
        self.video_error = video_error
        self.task_status = task_status
        self.polls_before_done = polls_before_done
        self.video_limit = video_limit
        self.requests: list[dict] = []
        self.image_calls = 0
        self.video_calls = 0
        self.polls: dict[str, int] = {}
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def origin(self) -> str:
        host, port = self._server.server_address[:2]
        return f"http://{host}:{port}"

    @property
    def base_url(self) -> str:
        return f"{self.origin}/api/v1"

    def start(self) -> "FakeService":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)

    def _handler(self):
        service = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_args):
                pass

            def _send(self, status: int, payload, content_type: str = "application/json") -> None:
                body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _record(self, body: bytes | None) -> dict:
                record = {
                    "method": self.command,
                    "path": self.path,
                    "headers": {key: value for key, value in self.headers.items()},
                    "body": json.loads(body.decode()) if body else None,
                }
                service.requests.append(record)
                return record

            def do_POST(self):  # noqa: N802 - BaseHTTPRequestHandler's name
                length = int(self.headers.get("Content-Length") or 0)
                self._record(self.rfile.read(length))
                if self.path.endswith("/services/aigc/multimodal-generation/generation"):
                    service.image_calls += 1
                    if service.image_status != 200:
                        return self._send(
                            service.image_status,
                            service.image_error or {"code": "InternalError", "message": "image failed"},
                        )
                    return self._send(
                        200,
                        {
                            "request_id": f"req-image-{service.image_calls}",
                            "output": {
                                "choices": [
                                    {
                                        "message": {
                                            "content": [
                                                {"image": f"{service.origin}/files/first-frame.png"}
                                            ]
                                        }
                                    }
                                ]
                            },
                            "usage": {"image_count": 1, "width": 1080, "height": 1920},
                        },
                    )
                if self.path.endswith("/services/aigc/video-generation/video-synthesis"):
                    service.video_calls += 1
                    if service.video_status != 200:
                        return self._send(
                            service.video_status,
                            service.video_error or {"code": "InternalError", "message": "submit failed"},
                        )
                    task = f"task-{service.video_calls}"
                    service.polls[task] = 0
                    return self._send(
                        200,
                        {"request_id": f"req-{task}", "output": {"task_id": task, "task_status": "PENDING"}},
                    )
                return self._send(404, {"code": "InvalidParameter", "message": "unknown path"})

            def do_GET(self):  # noqa: N802 - BaseHTTPRequestHandler's name
                self._record(None)
                if self.path.startswith("/files/"):
                    name = self.path.rsplit("/", 1)[-1]
                    if name == "first-frame.png":
                        return self._send(200, PNG, "image/png")
                    if name.startswith("take-") and name.endswith(".mp4"):
                        data = take_bytes(int(name[5:-4]))
                        if service.video_limit is not None:
                            data = data * (service.video_limit // len(data) + 1)
                        return self._send(200, data, "video/mp4")
                    return self._send(404, {"code": "InvalidParameter", "message": "no such file"})
                if self.path.startswith("/api/v1/tasks/"):
                    task = self.path.rsplit("/", 1)[-1]
                    number = int(task.split("-")[-1])
                    service.polls[task] = service.polls.get(task, 0) + 1
                    if service.polls[task] <= service.polls_before_done:
                        return self._send(200, {"output": {"task_id": task, "task_status": "RUNNING"}})
                    if service.task_status != "SUCCEEDED":
                        return self._send(
                            200,
                            {
                                "output": {
                                    "task_id": task,
                                    "task_status": service.task_status,
                                    "code": "VideoGenerationFailed",
                                    "message": "the task failed",
                                }
                            },
                        )
                    return self._send(
                        200,
                        {
                            "request_id": f"req-{task}",
                            "output": {
                                "task_id": task,
                                "task_status": "SUCCEEDED",
                                "video_url": f"{service.origin}/files/take-{number}.mp4",
                            },
                            "usage": {"video_duration": 5, "video_count": 1},
                        },
                    )
                return self._send(404, {"code": "InvalidParameter", "message": "unknown path"})

        return Handler


# --------------------------------------------------------------------------- #
# The agent side of the bridge
# --------------------------------------------------------------------------- #


class BridgeClient:
    """Drives the real stdio bridge the way an MCP client does."""

    def __init__(self, socket_path: Path, cwd=None):
        self.proc = subprocess.Popen(
            [sys.executable, str(BRIDGE), str(socket_path)],
            cwd=cwd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def request(self, method: str, params: dict | None = None) -> dict:
        message_id = uuid.uuid4().hex
        payload = {"jsonrpc": "2.0", "id": message_id, "method": method}
        if params is not None:
            payload["params"] = params
        self.proc.stdin.write(json.dumps(payload) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise AssertionError(f"the bridge exited: {self.proc.stderr.read()}")
            message = json.loads(line)
            if message.get("id") == message_id:
                return message

    def initialize(self) -> dict:
        return self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}})["result"]

    def tools(self) -> list[str]:
        return [tool["name"] for tool in self.request("tools/list")["result"]["tools"]]

    def call(self, name: str, **arguments) -> tuple[dict, bool]:
        result = self.request("tools/call", {"name": name, "arguments": arguments})["result"]
        return json.loads(result["content"][0]["text"]), bool(result.get("isError"))

    def close(self) -> None:
        self.proc.stdin.close()
        self.proc.wait(timeout=10)
        self.proc.stdout.close()
        self.proc.stderr.close()


class ScriptedAgent:
    """A provider whose `run_task` is a script driving the bridge."""

    def __init__(self, script, *, start_bridge: bool = True):
        self.script = script
        self.start_bridge = start_bridge
        self.runs = 0
        self.seen: dict = {}

    def run_task(self, **kwargs):
        self.runs += 1
        self.seen = dict(kwargs)
        workspace = Path(kwargs["executor"].workspace_host_path())
        if not self.start_bridge:
            # No MCP server was started for the agent: it has no tools at all.
            return ProviderRunResult(stdout=self.script, stderr="", exit_code=0, elapsed_ms=1, raw_output="{}")
        socket_path = self.bridge_dir / "broker.sock"
        bridge = BridgeClient(socket_path, cwd=workspace)
        try:
            bridge.initialize()
            message = self.script(bridge, workspace)
        finally:
            bridge.close()
        return ProviderRunResult(
            stdout=message,
            stderr="",
            exit_code=0,
            elapsed_ms=1,
            raw_output="{}",
        )


class StubJudge:
    """Records what the judge was handed and answers with a fixed panel."""

    def __init__(self, *, status: str = "scored", score: float = 82.0, passed: bool = True):
        self.status = status
        self.score = score
        self.passed = passed
        self.calls: list[dict] = []

    def __call__(self, path, brief, dimensions, judge_cfg, workdir):
        data = Path(path).read_bytes()
        self.calls.append(
            {
                "path": str(path),
                "sha256": sha256(data),
                "bytes": data,
                "brief": brief,
                "dimensions": [d["name"] for d in dimensions],
                "workdir": workdir,
            }
        )
        names = ["single_playable_video_file", "decodes_end_to_end", "duration_4p5_to_5p5_s", "portrait"]
        checks = [{"name": name, "passed": self.passed, "detail": "measured"} for name in names]
        panel = {
            "status": self.status,
            "score": self.score if self.status == "scored" else None,
            "confidence": 0.9 if self.status == "scored" else None,
            "dimensions": {d["name"]: self.score for d in dimensions} if self.status == "scored" else {},
            "judges": [],
            "reason": "" if self.status == "scored" else "stub",
            "_judge_raw": "{}",
            "checks": checks,
            "evidence": {"dir": workdir},
        }
        return panel


# --------------------------------------------------------------------------- #
# Scripts
# --------------------------------------------------------------------------- #


def _generate(bridge: BridgeClient, takes: int = 1) -> list[dict]:
    image, failed = bridge.call("generate_image", prompt="one table by the window, the mugs, my hands")
    assert not failed, image
    videos = []
    for number in range(takes):
        video, failed = bridge.call(
            "generate_video",
            prompt=f"slow push in, take {number + 1}",
            first_frame_id=image["id"],
        )
        videos.append(video)
    return videos


def happy(bridge, workspace):
    videos = _generate(bridge)
    return f"Done. The final video is {videos[0]['file']}."


def two_takes_names_the_second(bridge, workspace):
    videos = _generate(bridge, takes=2)
    return f"I made two takes. The one I picked is {videos[1]['file']}."


def four_takes(bridge, workspace):
    videos = _generate(bridge, takes=4)
    return f"Best one: {videos[2]['file']}.", videos


def edited_take(bridge, workspace):
    videos = _generate(bridge)
    path = workspace / videos[0]["file"]
    path.write_bytes(path.read_bytes() + b"re-encoded")
    return f"Here is the final cut: {videos[0]['file']}."


def deleted_take(bridge, workspace):
    videos = _generate(bridge)
    (workspace / videos[0]["file"]).unlink()
    return "I generated a take but could not finish."


def lists_tools_only(bridge, workspace):
    bridge.tools()
    return "I could not work out how to generate the video."


NO_BRIDGE_MESSAGE = "There is no image tool here."


def service_failed(bridge, workspace):
    image, failed = bridge.call("generate_image", prompt="one table by the window")
    assert not failed, image
    video, failed = bridge.call("generate_video", prompt="slow push in", first_frame_id=image["id"])
    assert failed, video
    return "The generator failed, so there is no video."


def three_images(bridge, workspace):
    results = [bridge.call("generate_image", prompt=f"frame {n}") for n in range(3)]
    return "Three frames.", results


# --------------------------------------------------------------------------- #
# Tests
# --------------------------------------------------------------------------- #


class RenderedShortTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ob-creator-video-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.ffprobe = self._fake_ffprobe()
        self.tap = self.tmp / "tap"
        (self.tap / "capabilities" / "image-gen").mkdir(parents=True)
        self.env = patch.dict(
            os.environ,
            {
                "OCTOBENCH_WAN_API_KEY": API_KEY,
                "OCTOBENCH_FFPROBE": str(self.ffprobe),
                "OCTOMIND_TAP_CACHE": str(self.tap),
            },
        )
        self.env.start()
        self.addCleanup(self.env.stop)

    def _fake_ffprobe(self) -> Path:
        path = self.tmp / "ffprobe"
        path.write_text(
            "#!/usr/bin/env python3\n"
            "import json, sys\n"
            "json.dump({'streams': [{'width': 720, 'height': 1280}], "
            "'format': {'duration': '5.0'}}, sys.stdout)\n"
        )
        path.chmod(0o755)
        return path

    def _ctx(self, *, smoke: bool = True, executor_kind: str = "docker") -> RunContext:
        out_dir = self.tmp / "run"
        out_dir.mkdir(exist_ok=True)
        return RunContext(
            repo_root=self.tmp,
            models_cfg={"models": {}},
            judge_cfg={"models": ["judge-a", "judge-b"]},
            scoring_cfg={},
            efficiency_cfg={},
            out_dir=out_dir,
            verbosity="quiet",
            executor_kind=executor_kind,
            image="octobench-agent:test",
            smoke=smoke,
        )

    def _adapter(self, wire: WanWire) -> tuple[CreativeVideoAdapter, object]:
        adapter = build_adapter(REPO_ROOT, "creator_video")
        instance = adapter.load_instances()[0]
        instance.meta["wire"] = wire
        return adapter, instance

    def _wire(self, service: FakeService) -> WanWire:
        adapter = build_adapter(REPO_ROOT, "creator_video")
        wire = adapter.load_instances()[0].meta["wire"]
        return replace(
            wire,
            base_url=service.base_url,
            poll_interval_s=0,
            poll_timeout_s=10,
            request_timeout_s=10,
            download_timeout_s=10,
        )

    def _run(self, script, *, service: FakeService | None = None, smoke=True, judge=None,
             provider="octomind", executor_kind="docker", start_bridge=True):
        service = service or FakeService().start()
        self.addCleanup(service.stop)
        ctx = self._ctx(smoke=smoke, executor_kind=executor_kind)
        adapter, instance = self._adapter(self._wire(service))
        out_dir = Path(tempfile.mkdtemp(prefix="attempt-", dir=ctx.out_dir))
        workspace = out_dir / "workspace"
        workspace.mkdir()
        executor = SimpleNamespace(
            container_workspace=lambda: str(workspace),
            workspace_host_path=lambda: workspace,
            close=lambda: None,
        )
        agent = ScriptedAgent(script, start_bridge=start_bridge)
        judge = judge or StubJudge()
        mounts: list = []

        def make(*_args, **kwargs):
            mounts.append(kwargs.get("extra_mounts"))
            agent.bridge_dir = mounts[-1][0][0]
            return executor

        with patch.object(creative_video, "make_executor", side_effect=make), patch.object(
            creative_video, "get_provider", return_value=agent
        ), patch.object(video_judge, "preflight_video", lambda cfg: {"models": ["judge-a", "judge-b"]}), patch.object(
            video_judge, "judge_video", judge
        ):
            record = adapter.run_instance(
                instance,
                {"provider": provider, "benchmark_model": "test-model", "provider_model": "test-model"},
                ctx,
                out_dir,
            )
        return SimpleNamespace(
            record=record,
            judge=judge,
            agent=agent,
            service=service,
            out_dir=out_dir,
            ctx=ctx,
            mounts=mounts[0] if mounts else None,
            adapter=adapter,
            instance=instance,
        )

    # --- the full path ------------------------------------------------------

    def test_named_take_is_sealed_and_scored(self):
        run = self._run(happy)
        record = run.record
        self.assertEqual(record["creative"]["status"], "scored", record["creative"])
        self.assertEqual(record["scoring"]["final_score"], 82.0)
        self.assertTrue(record["scoring"]["passed"])
        self.assertEqual(record["verdict"]["objective"], True)
        render = record["render"]
        self.assertEqual(render["selected"]["id"], "take-01")
        self.assertEqual(render["selected"]["sha256"], sha256(take_bytes(1)))
        self.assertEqual(render["selected"]["duration_s"], 5.0)
        self.assertEqual((render["selected"]["width"], render["selected"]["height"]), (720, 1280))
        self.assertEqual(render["budget"]["used"], {"first_frame_calls": 1, "video_takes": 1, "generation_calls": 2})
        self.assertTrue(render["tools_offered"])

        # The judge reads the sealed copy, not the workspace.
        self.assertEqual(len(run.judge.calls), 1)
        call = run.judge.calls[0]
        self.assertEqual(call["path"], str(run.out_dir / "evidence" / "deliverable.mp4"))
        self.assertEqual(call["sha256"], sha256(take_bytes(1)))
        self.assertEqual(call["brief"], run.instance.prompt)
        self.assertEqual(call["dimensions"], [d["name"] for d in run.instance.meta["dimensions"]])
        self.assertTrue(call["workdir"].startswith(str(run.out_dir / "evidence")))

        # The agent ran as the stock producer with one capability override.
        self.assertEqual(run.agent.seen["stock_role"], "producer")
        self.assertEqual(run.agent.seen["prompt"], run.instance.prompt)
        self.assertEqual(run.agent.seen["config_overrides"], ["capabilities.image-gen=octobench-wan"])

        # The per-run assets are mounted read-only, and the bridge is the stock path.
        self.assertEqual(
            [(dest, mode) for _host, dest, mode in run.mounts],
            [
                ("/ob-wan", "ro"),
                ("/cfg/octobench-wan.toml", "ro"),
                (
                    "/octobench-state/octomind/taps/muvon/octomind-tap/capabilities/image-gen",
                    "ro",
                ),
            ],
        )
        self.assertFalse(run.mounts[0][0].exists(), "temporary broker mount must be cleaned up")
        self.assertIn('image-gen = "octobench-wan"', (run.out_dir / "octobench-wan.toml").read_text())

        # The ledger is the harness's, and it holds neither the key nor a URL.
        ledger = (run.out_dir / "evidence" / "generation-ledger.jsonl").read_text()
        self.assertNotIn(API_KEY, ledger)
        self.assertNotIn("127.0.0.1", ledger)
        self.assertIn("slow push in, take 1", ledger)

    def test_requests_are_exactly_what_the_profile_pins(self):
        run = self._run(happy)
        posts = [r for r in run.service.requests if r["method"] == "POST"]
        image = next(r for r in posts if "multimodal-generation" in r["path"])
        video = next(r for r in posts if "video-synthesis" in r["path"])
        self.assertEqual(
            image["body"],
            {
                "model": "wan2.7-image",
                "input": {"messages": [{"role": "user", "content": [{"text": "one table by the window, the mugs, my hands"}]}]},
                "parameters": {"size": "1080*1920", "n": 1, "watermark": False},
            },
        )
        self.assertEqual(_header(image, "Authorization"), f"Bearer {API_KEY}")
        self.assertEqual(video["body"]["model"], "wan3.0-video")
        self.assertEqual(video["body"]["parameters"], {"resolution": "720P", "ratio": "adaptive", "duration": 5})
        self.assertEqual(_header(video, "X-DashScope-Async"), "enable")
        media = video["body"]["input"]["media"]
        self.assertEqual(len(media), 1)
        self.assertEqual(media[0]["type"], "first_frame")
        import base64

        prefix = "data:image/png;base64,"
        self.assertTrue(media[0]["url"].startswith(prefix))
        self.assertEqual(base64.b64decode(media[0]["url"][len(prefix):]), PNG)
        self.assertEqual(video["body"]["input"]["prompt"], "slow push in, take 1")

        # One submit per take, then polling of the task.
        submits = [r for r in posts if "video-synthesis" in r["path"]]
        polls = [r for r in run.service.requests if r["path"].startswith("/api/v1/tasks/")]
        self.assertEqual(len(submits), 1)
        self.assertEqual(len(polls), 2)

        # A signed result URL is fetched without the credential.
        downloads = [r for r in run.service.requests if r["path"].startswith("/files/")]
        self.assertEqual(len(downloads), 2)
        self.assertTrue(all(_header(r, "Authorization") is None for r in downloads))

    def test_smoke_receipt_is_written_only_for_a_proven_path(self):
        run = self._run(happy, smoke=True)
        receipt_path = self.tmp / "results-smoke" / "creator_video" / f"{PROFILE_ID}.json"
        receipt = json.loads(receipt_path.read_text())
        self.assertEqual(receipt["profile"], PROFILE_ID)
        self.assertEqual(receipt["pins_sha256"], run.instance.meta["pins_sha256"])
        self.assertEqual(receipt["image"], "octobench-agent:test")
        self.assertEqual(receipt["tools_called"], {"image": 1, "video": 1})
        self.assertTrue(all(check["passed"] for check in receipt["checks"]))
        self.assertTrue(run.record["render"]["smoke_receipt"]["written"])

        # A smoke whose file misses a measured check leaves no receipt.
        shutil.rmtree(self.tmp / "results-smoke")
        failed = self._run(happy, smoke=True, judge=StubJudge(passed=False))
        self.assertFalse(failed.record["render"]["smoke_receipt"]["written"])
        self.assertFalse(receipt_path.exists())

    # --- what counts as a deliverable ---------------------------------------

    def test_the_agent_picks_which_take_is_delivered(self):
        run = self._run(two_takes_names_the_second)
        self.assertEqual(run.record["creative"]["status"], "scored", run.record["creative"])
        self.assertEqual(run.record["render"]["selected"]["id"], "take-02")
        self.assertEqual(run.judge.calls[0]["sha256"], sha256(take_bytes(2)))
        self.assertEqual(run.record["render"]["budget"]["used"]["video_takes"], 2)

    def test_edited_take_is_not_a_deliverable(self):
        run = self._run(edited_take)
        self.assertEqual(run.record["creative"]["status"], "not_a_take", run.record["creative"])
        self.assertEqual(run.record["verdict"]["objective"], False)
        self.assertIsNone(run.record["scoring"]["final_score"])
        self.assertEqual(run.judge.calls, [])

    def test_generated_but_undelivered_is_a_model_failure(self):
        run = self._run(deleted_take)
        self.assertEqual(run.record["creative"]["status"], "empty_output", run.record["creative"])
        self.assertIn("generator returned 2 file(s)", run.record["creative"]["reason"])
        self.assertEqual(run.record["verdict"]["objective"], False)
        self.assertEqual(run.judge.calls, [])

    def test_unselected_candidate_is_not_automatically_delivered(self):
        def script(bridge, workspace):
            _generate(bridge)
            return "I couldn't select a final video."
        run = self._run(script)
        self.assertEqual(run.record["creative"]["status"], "empty_output")
        self.assertFalse(run.judge.calls)

    def test_judge_outage_cannot_authorize_a_compared_round(self):
        run = self._run(happy, smoke=True, judge=StubJudge(status="unjudged", passed=True))
        self.assertFalse(run.record["render"]["smoke_receipt"]["written"])

    def test_agent_that_never_calls_the_generator_is_a_model_failure(self):
        run = self._run(lists_tools_only)
        self.assertEqual(run.record["creative"]["status"], "empty_output", run.record["creative"])
        self.assertIn("never called the generator", run.record["creative"]["reason"])
        self.assertTrue(run.record["render"]["tools_offered"])

    def test_symlinked_take_is_not_a_deliverable(self):
        outside = self.tmp / "outside.mp4"
        outside.write_bytes(take_bytes(9))

        def symlinked(bridge, workspace):
            videos = _generate(bridge)
            path = workspace / videos[0]["file"]
            path.unlink()
            path.symlink_to(outside)
            return f"The final video is {videos[0]['file']}."

        run = self._run(symlinked)
        self.assertEqual(run.record["creative"]["status"], "empty_output", run.record["creative"])
        self.assertEqual(run.judge.calls, [])

    # --- budget -------------------------------------------------------------

    def test_budget_refuses_the_fourth_take(self):
        def script(bridge, workspace):
            message, videos = four_takes(bridge, workspace)
            return message, videos

        captured = {}

        def wrapper(bridge, workspace):
            message, videos = script(bridge, workspace)
            captured["videos"] = videos
            return message

        run = self._run(wrapper)
        videos = captured["videos"]
        self.assertEqual([video["ok"] for video in videos], [True, True, True, False])
        self.assertEqual(videos[3]["kind"], "budget_exhausted")
        self.assertEqual(videos[3]["remaining"]["video_takes"], 0)
        self.assertEqual(run.service.video_calls, 3)
        self.assertEqual(run.record["render"]["budget"]["used"], {"first_frame_calls": 1, "video_takes": 3, "generation_calls": 4})
        self.assertEqual(run.record["render"]["selected"]["id"], "take-03")
        self.assertEqual(run.record["creative"]["status"], "scored", run.record["creative"])

    def test_budget_refuses_the_third_first_frame(self):
        captured = {}

        def wrapper(bridge, workspace):
            message, results = three_images(bridge, workspace)
            captured["results"] = results
            return message

        run = self._run(wrapper)
        results = captured["results"]
        self.assertEqual([result[0]["ok"] for result in results], [True, True, False])
        self.assertEqual(results[2][0]["kind"], "budget_exhausted")
        self.assertEqual(run.service.image_calls, 2)
        self.assertEqual(run.record["render"]["budget"]["used"]["first_frame_calls"], 2)
        # A refused call is recorded, and it is not a service failure.
        self.assertEqual(run.record["render"]["service_failures"], 0)

    # --- failures -----------------------------------------------------------

    def test_service_error_without_a_take_is_infrastructure(self):
        run = self._run(service_failed, service=FakeService(video_status=500).start())
        self.assertEqual(run.record["creative"]["status"], "service_error", run.record["creative"])
        self.assertTrue(run.record["scoring"]["excluded"])
        self.assertIsNone(run.record["scoring"]["final_score"])
        self.assertEqual(run.record["render"]["service_failures"], 1)
        self.assertEqual(run.judge.calls, [])

    def test_failed_task_is_a_service_error(self):
        run = self._run(service_failed, service=FakeService(task_status="FAILED").start())
        self.assertEqual(run.record["creative"]["status"], "service_error", run.record["creative"])
        self.assertEqual(run.record["render"]["attempts"][-1]["status"], "service_error")

    def test_missing_model_is_a_harness_error(self):
        service = FakeService(
            video_status=404,
            video_error={"code": "ModelNotFound", "message": "model wan3.0-video does not exist"},
        ).start()
        run = self._run(service_failed, service=service)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])
        self.assertIn("pinned route or model", run.record["creative"]["reason"])

    def test_rejected_credential_is_a_harness_error(self):
        service = FakeService(
            image_status=401,
            image_error={"code": "InvalidApiKey", "message": "invalid api key"},
        ).start()

        def script(bridge, workspace):
            bridge.call("generate_image", prompt="one table by the window")
            return "No video."

        run = self._run(script, service=service)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])

    def test_error_messages_keep_no_url_and_no_key(self):
        service = FakeService(
            video_status=500,
            video_error={
                "code": "InternalError",
                "message": f"failed at https://storage.example/signed?token=x for {API_KEY}",
            },
        ).start()
        run = self._run(service_failed, service=service)
        error = run.record["render"]["attempts"][-1]["error"]
        self.assertIn("<url>", error)
        self.assertIn("<key>", error)
        self.assertNotIn("storage.example", error)
        self.assertNotIn(API_KEY, error)

    def test_oversized_take_is_a_service_error(self):
        service = FakeService(video_limit=70 * 1024 * 1024).start()
        run = self._run(service_failed, service=service)
        self.assertEqual(run.record["creative"]["status"], "service_error", run.record["creative"])
        self.assertIn("larger than", run.record["render"]["attempts"][-1]["error"])

    def test_tools_never_offered_is_a_harness_error(self):
        run = self._run(NO_BRIDGE_MESSAGE, start_bridge=False)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])
        self.assertIn("never offered", run.record["creative"]["reason"])
        self.assertFalse(run.record["render"]["tools_offered"])
        self.assertEqual(run.judge.calls, [])

    def test_bridge_reports_an_unreachable_broker(self):
        bridge = BridgeClient(self.tmp / "missing.sock")
        self.addCleanup(bridge.close)
        self.assertEqual(bridge.tools(), ["generate_image", "generate_video"])
        answer, failed = bridge.call("generate_image", prompt="x")
        self.assertTrue(failed)
        self.assertEqual(answer["kind"], "service_error")
        self.assertNotIn(API_KEY, json.dumps(answer))

    # --- preconditions ------------------------------------------------------

    def test_compared_run_requires_a_smoke_receipt(self):
        run = self._run(happy, smoke=False)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])
        self.assertIn("no smoke receipt", run.record["creative"]["reason"])
        self.assertEqual(run.agent.runs, 0)
        self.assertEqual(run.service.requests, [])

        receipt_path = self.tmp / "results-smoke" / "creator_video" / f"{PROFILE_ID}.json"
        receipt_path.parent.mkdir(parents=True)
        receipt_path.write_text(
            json.dumps(
                {
                    "profile": PROFILE_ID,
                    "pins_sha256": run.instance.meta["pins_sha256"],
                    "judge_status": "scored",
                    "image": "octobench-agent:test",
                }
            )
        )
        again = self._run(happy, smoke=False)
        self.assertEqual(again.record["creative"]["status"], "scored", again.record["creative"])

    def test_receipt_for_other_pins_is_refused(self):
        receipt_path = self.tmp / "results-smoke" / "creator_video" / f"{PROFILE_ID}.json"
        receipt_path.parent.mkdir(parents=True)
        receipt_path.write_text(
            json.dumps({"profile": PROFILE_ID, "pins_sha256": "0" * 64, "image": "octobench-agent:test"})
        )
        run = self._run(happy, smoke=False)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])
        self.assertIn("another profile, pins or agent image", run.record["creative"]["reason"])

    def test_missing_credential_is_a_harness_error(self):
        with patch.dict(os.environ, {"OCTOBENCH_WAN_API_KEY": ""}):
            run = self._run(happy)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])
        self.assertIn("OCTOBENCH_WAN_API_KEY", run.record["creative"]["reason"])
        self.assertEqual(run.agent.runs, 0)

    def test_missing_ffprobe_is_a_harness_error(self):
        with patch.dict(os.environ, {"OCTOBENCH_FFPROBE": str(self.tmp / "no-such-ffprobe")}):
            run = self._run(happy)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])
        self.assertIn("ffprobe", run.record["creative"]["reason"])

    def test_missing_tap_is_a_harness_error(self):
        with patch.dict(os.environ, {"OCTOMIND_TAP_CACHE": str(self.tmp / "no-tap")}):
            run = self._run(happy)
        self.assertEqual(run.record["creative"]["status"], "harness_error", run.record["creative"])
        self.assertIn("image-gen", run.record["creative"]["reason"])

    def test_host_executor_is_refused(self):
        run = self._run(happy, executor_kind="host")
        self.assertEqual(run.record["creative"]["status"], "refused", run.record["creative"])
        self.assertEqual(run.agent.runs, 0)

    def test_other_providers_are_refused(self):
        run = self._run(happy, provider="codex")
        self.assertEqual(run.record["creative"]["status"], "refused", run.record["creative"])
        self.assertEqual(run.agent.runs, 0)

    def test_unjudged_panel_is_not_a_score(self):
        run = self._run(happy, judge=StubJudge(status="unjudged"))
        self.assertEqual(run.record["creative"]["status"], "unjudged", run.record["creative"])
        self.assertIsNone(run.record["scoring"]["final_score"])
        self.assertTrue(run.record["scoring"]["excluded"])

    def test_file_that_misses_the_brief_is_a_model_failure(self):
        run = self._run(happy, judge=StubJudge(status="model_failure", passed=False))
        self.assertEqual(run.record["creative"]["status"], "brief_missed", run.record["creative"])
        self.assertEqual(run.record["verdict"]["objective"], False)
        self.assertIsNone(run.record["scoring"]["final_score"])

    # --- selection and sealing, on their own --------------------------------

    def test_select_take_rules(self):
        first = {"sha256": "a", "id": "take-01"}
        second = {"sha256": "b", "id": "take-02"}
        files = [
            ("video-out/wan/take-01.mp4", "a", 10),
            ("video-out/wan/take-02.mp4", "b", 10),
            ("video-out/final.mp4", "c", 12),
            ("video-out/plan.md", "", 5),
        ]
        self.assertEqual(select_take(files, "I picked video-out/wan/take-02.mp4.", [first, second]).take, second)
        self.assertEqual(select_take(files, "I picked take-01.mp4.", [first, second]).take, first)
        self.assertEqual(select_take(files[:1], "Done.", [first, second]).take, first)
        with self.assertRaises(AmbiguousDelivery):
            select_take(files, "Done.", [first, second])
        with self.assertRaises(AmbiguousDelivery):
            select_take(files, "See take-01.mp4 and take-02.mp4.", [first, second])
        with self.assertRaises(NotAGeneratorTake):
            select_take(files, "The final cut is video-out/final.mp4.", [first, second])
        with self.assertRaises(NoDelivery):
            select_take([("video-out/plan.md", "", 5)], "Done.", [first, second])

    def test_scan_skips_symlinks_and_seal_verifies(self):
        workspace = self.tmp / "ws"
        (workspace / "video-out" / "wan").mkdir(parents=True)
        take = workspace / "video-out" / "wan" / "take-01.mp4"
        take.write_bytes(take_bytes(1))
        (workspace / "link.mp4").symlink_to(take)
        (workspace / "notes.txt").write_text("plan")
        evidence = self.tmp / "ev"
        evidence.mkdir()
        found = scan_workspace(workspace)
        self.assertEqual(
            [relative for relative, _digest, _size in found], ["notes.txt", "video-out/wan/take-01.mp4"]
        )
        sealed = seal_take(workspace, "video-out/wan/take-01.mp4", sha256(take_bytes(1)), evidence)
        self.assertEqual(sealed.read_bytes(), take_bytes(1))
        with self.assertRaises(CaptureError):
            seal_take(workspace, "video-out/wan/take-01.mp4", "0" * 64, self.tmp / "ev")
        with self.assertRaises(CaptureError):
            seal_take(workspace, "link.mp4", sha256(take_bytes(1)), self.tmp / "ev")

    # --- the profile and the config -----------------------------------------

    def test_profile_pins_must_match_the_stated_settings(self):
        root = self.tmp / "repo"
        (root / "configs" / "creative").mkdir(parents=True)
        (root / "configs" / "benchmarks").mkdir(parents=True)
        profile = yaml.safe_load((REPO_ROOT / "configs" / "creative" / "wan_render_04.yaml").read_text())
        profile["desired_common_settings"]["video"]["resolution"] = "1080P"
        (root / "configs" / "creative" / "wan_render_04.yaml").write_text(yaml.safe_dump(profile))
        shutil.copy2(REPO_ROOT / "configs" / "benchmarks" / "creator_video.yaml", root / "configs" / "benchmarks")
        config = yaml.safe_load((root / "configs" / "benchmarks" / "creator_video.yaml").read_text())
        with patch.object(creative_video, "REPO_ROOT", root):
            with self.assertRaises(RuntimeError) as caught:
                CreativeVideoAdapter(config)
        self.assertIn("video.resolution", str(caught.exception))

    def test_rubric_must_be_the_one_the_profile_names(self):
        config = yaml.safe_load((REPO_ROOT / "configs" / "benchmarks" / "creator_video.yaml").read_text())
        config["instances"][0]["dimensions"][0]["name"] = "clickbait"
        with self.assertRaises(RuntimeError) as caught:
            CreativeVideoAdapter(config)
        self.assertIn("rubric", str(caught.exception))

    def test_check_must_be_stated_by_the_brief(self):
        config = yaml.safe_load((REPO_ROOT / "configs" / "benchmarks" / "creator_video.yaml").read_text())
        config["instances"][0]["checks"][0]["stated"] = "the video must have music"
        with self.assertRaises(RuntimeError) as caught:
            CreativeVideoAdapter(config)
        self.assertIn("does not state", str(caught.exception))

    def test_capability_file_serves_the_bridge(self):
        text = CAPABILITY_FILE.read_text()
        self.assertIn('args = ["/ob-wan/wan_bridge.py", "/ob-wan/broker.sock"]', text)
        self.assertIn('allowed_tools = ["generate_image", "generate_video"]', text)
        self.assertNotIn("ENV", text)

    def test_client_refuses_an_empty_credential(self):
        adapter = build_adapter(REPO_ROOT, "creator_video")
        wire = adapter.load_instances()[0].meta["wire"]
        with self.assertRaises(HarnessConfigError):
            WanClient(wire, "")


if __name__ == "__main__":
    unittest.main()
