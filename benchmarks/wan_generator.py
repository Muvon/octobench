"""QwenCloud Token Plan client for the rendered-short profile.

One image call (wan2.7-image) and one video call (wan3.0-video) over the Token
Plan host, with the stdlib only: the harness adds no dependency for a tool the
agent reaches through a broker. Every request the profile pins is sent as the
references state it; nothing here substitutes a model, a size or a route.

What the references state (checked 2026-12-11):

- image: POST {base}/services/aigc/multimodal-generation/generation with
  model, input.messages[0].content[0].text and parameters; the image URL is
  output.choices[0].message.content[0].image and expires, so it is downloaded
  at once.
- video: POST {base}/services/aigc/video-generation/video-synthesis with the
  X-DashScope-Async header, then GET {base}/tasks/{task_id} until the status
  is terminal; SUCCEEDED carries output.video_url.

A call is classified once, here, so the harness can tell a service failure
(infrastructure, rerun) from a pinned-path failure (a precondition is unmet)
from an answer nobody has seen before (stop and investigate). Messages keep no
URL and no key: a signed download URL and the credential must never reach a
log, a ledger or the agent.
"""
from __future__ import annotations

import base64
import json
import re
import socket
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from http.client import HTTPException
from typing import Callable, Dict, Optional, Tuple

#: Kinds a failed call is recorded under. They are the profile's
#: failure_classification, not a new vocabulary.
SERVICE = "service_error"
HARNESS = "harness_error"
UNCLASSIFIED = "unclassified"

_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
_KEY_RE = re.compile(r"\bsk-[A-Za-z0-9_-]{8,}")
_MESSAGE_CHARS = 300
_ERROR_BODY_BYTES = 65_536

#: Magic bytes of the first-frame formats the video reference accepts.
_IMAGE_TYPES: Tuple[Tuple[bytes, str, str], ...] = (
    (b"\x89PNG\r\n\x1a\n", "image/png", "png"),
    (b"\xff\xd8\xff", "image/jpeg", "jpg"),
    (b"BM", "image/bmp", "bmp"),
)


class GeneratorError(RuntimeError):
    """A generator call that did not produce output. Its kind says whose fault."""

    kind = UNCLASSIFIED

    def __init__(self, message: str, *, code: str = "", http_status: Optional[int] = None):
        super().__init__(message)
        self.code = code
        self.http_status = http_status


class ServiceError(GeneratorError):
    """The service answered with an error, a limit or nothing at all."""

    kind = SERVICE


class HarnessConfigError(GeneratorError):
    """The credential path or a pinned model/route/parameter was refused."""

    kind = HARNESS


class UnclassifiedError(GeneratorError):
    """An answer the references do not describe: stop and investigate."""

    kind = UNCLASSIFIED


def sanitize(text: object) -> str:
    """One line of an error message with every URL and key removed."""
    flat = " ".join(str(text or "").split())
    flat = _URL_RE.sub("<url>", flat)
    flat = _KEY_RE.sub("<key>", flat)
    if len(flat) > _MESSAGE_CHARS:
        flat = flat[: _MESSAGE_CHARS - 3] + "..."
    return flat


def image_type(data: bytes) -> Tuple[str, str]:
    """(mime, extension) of a first-frame image, read from its own bytes."""
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp", "webp"
    for magic, mime, extension in _IMAGE_TYPES:
        if data.startswith(magic):
            return mime, extension
    raise ServiceError("the first frame is not a PNG, JPEG, WEBP or BMP image")


@dataclass(frozen=True)
class WanWire:
    """Everything one run sends, read from the frozen profile's pins."""

    base_url: str
    image_model: str
    image_size: str
    image_n: int
    image_watermark: bool
    video_model: str
    video_duration_s: int
    video_resolution: str
    video_ratio: str
    request_timeout_s: int
    download_timeout_s: int
    poll_interval_s: int
    poll_timeout_s: int
    max_image_bytes: int
    max_video_bytes: int
    max_prompt_chars: int

    @classmethod
    def from_pins(cls, pins: Dict) -> "WanWire":
        image = pins["image"]
        video = pins["video"]
        limits = pins["limits"]
        return cls(
            base_url=str(pins["base_url"]).rstrip("/"),
            image_model=str(image["model"]),
            image_size=str(image["size"]),
            image_n=int(image["n"]),
            image_watermark=bool(image["watermark"]),
            video_model=str(video["model"]),
            video_duration_s=int(video["duration_s"]),
            video_resolution=str(video["resolution"]),
            video_ratio=str(video["ratio"]),
            request_timeout_s=int(limits["request_timeout_s"]),
            download_timeout_s=int(limits["download_timeout_s"]),
            poll_interval_s=int(limits["poll_interval_s"]),
            poll_timeout_s=int(limits["poll_timeout_s"]),
            max_image_bytes=int(limits["max_image_bytes"]),
            max_video_bytes=int(limits["max_video_bytes"]),
            max_prompt_chars=int(limits["max_prompt_chars"]),
        )


@dataclass(frozen=True)
class GeneratedImage:
    data: bytes
    mime: str
    extension: str
    width: Optional[int]
    height: Optional[int]
    request_id: str


@dataclass(frozen=True)
class GeneratedVideo:
    data: bytes
    task_id: str
    request_id: str
    usage: Dict


def _classify(status: int, code: str, message: str, wire: WanWire) -> GeneratorError:
    """Map one refused request to the profile's failure classes."""
    named = f" (HTTP {status}, code {code or 'none'}): {message}" if status else f": {message}"
    if status in (401, 403):
        return HarnessConfigError(
            "the generator credential was rejected" + named, code=code, http_status=status
        )
    if status == 404:
        return HarnessConfigError(
            "the pinned route or model was not found" + named, code=code, http_status=status
        )
    if status in (402, 429) or status >= 500:
        return ServiceError("the service refused the call" + named, code=code, http_status=status)
    text = f"{code} {message}".lower()
    if "model" in text or wire.image_model.lower() in text or wire.video_model.lower() in text:
        return HarnessConfigError(
            "the service refused a pinned model" + named, code=code, http_status=status
        )
    if "quota" in text or "throttl" in text or "rate limit" in text:
        return ServiceError("the service limited the call" + named, code=code, http_status=status)
    return UnclassifiedError(
        "the service answered in a way the references do not describe" + named,
        code=code,
        http_status=status,
    )


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class WanClient:
    """The two calls of the profile. One submit per take, then polling."""

    def __init__(
        self,
        wire: WanWire,
        api_key: str,
        *,
        opener: Optional[urllib.request.OpenerDirector] = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ):
        if not api_key:
            raise HarnessConfigError("no generator credential was given to the client")
        self._wire = wire
        self._key = api_key
        self._open = opener or urllib.request.build_opener(_NoRedirect)
        self._sleep = sleep
        self._clock = clock

    # --- the two calls ------------------------------------------------------

    def generate_image(self, prompt: str) -> GeneratedImage:
        wire = self._wire
        body = {
            "model": wire.image_model,
            "input": {"messages": [{"role": "user", "content": [{"text": prompt}]}]},
            "parameters": {
                "size": wire.image_size,
                "n": wire.image_n,
                "watermark": wire.image_watermark,
            },
        }
        data = self._json(
            "POST",
            f"{wire.base_url}/services/aigc/multimodal-generation/generation",
            body=body,
        )
        try:
            url = data["output"]["choices"][0]["message"]["content"][0]["image"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ServiceError(f"the image answer carries no image URL: {sanitize(exc)}") from None
        raw = self._download(str(url), wire.max_image_bytes, "image")
        mime, extension = image_type(raw)
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        return GeneratedImage(
            data=raw,
            mime=mime,
            extension=extension,
            width=_int_or_none(usage.get("width")),
            height=_int_or_none(usage.get("height")),
            request_id=str(data.get("request_id") or ""),
        )

    def generate_video(
        self,
        prompt: str,
        first_frame: bytes,
        mime: str,
        progress: Callable[[str], None],
    ) -> GeneratedVideo:
        wire = self._wire
        body = {
            "model": wire.video_model,
            "input": {
                "prompt": prompt,
                "media": [
                    {
                        "type": "first_frame",
                        "url": "data:%s;base64,%s"
                        % (mime, base64.b64encode(first_frame).decode("ascii")),
                    }
                ],
            },
            "parameters": {
                "resolution": wire.video_resolution,
                "ratio": wire.video_ratio,
                "duration": wire.video_duration_s,
            },
        }
        submit = self._json(
            "POST",
            f"{wire.base_url}/services/aigc/video-generation/video-synthesis",
            body=body,
            headers={"X-DashScope-Async": "enable"},
        )
        output = submit.get("output") if isinstance(submit.get("output"), dict) else {}
        task_id = str(output.get("task_id") or "")
        if not task_id:
            raise _classify(
                0,
                str(submit.get("code") or ""),
                sanitize(submit.get("message") or "the submit answer carries no task id"),
                wire,
            )
        status = str(output.get("task_status") or "PENDING")
        started = self._clock()
        query_url = f"{wire.base_url}/tasks/{urllib.parse.quote(task_id, safe='')}"
        data = submit
        while status not in ("SUCCEEDED", "FAILED", "CANCELED", "UNKNOWN"):
            elapsed = self._clock() - started
            if elapsed >= wire.poll_timeout_s:
                raise ServiceError(
                    f"the video task did not finish within {wire.poll_timeout_s} s "
                    f"(last status {status})"
                )
            progress(f"{status} after {elapsed:.0f} s")
            self._sleep(wire.poll_interval_s)
            data = self._json("GET", query_url)
            output = data.get("output") if isinstance(data.get("output"), dict) else {}
            status = str(output.get("task_status") or "UNKNOWN")
        if status != "SUCCEEDED":
            code = str(output.get("code") or "")
            message = sanitize(output.get("message") or "no message")
            if "model" in code.lower():
                raise HarnessConfigError(
                    f"the video task failed on the pinned model (code {code or 'none'}): {message}",
                    code=code,
                )
            raise ServiceError(
                f"the video task ended as {status} (code {code or 'none'}): {message}", code=code
            )
        url = str(output.get("video_url") or "")
        if not url:
            raise ServiceError("the finished video task carries no video URL")
        raw = self._download(url, wire.max_video_bytes, "video")
        usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
        return GeneratedVideo(
            data=raw,
            task_id=task_id,
            request_id=str(data.get("request_id") or submit.get("request_id") or ""),
            usage=usage,
        )

    # --- transport ----------------------------------------------------------

    def _json(
        self,
        method: str,
        url: str,
        *,
        body: Optional[Dict] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict:
        payload = json.dumps(body).encode("utf-8") if body is not None else None
        request = urllib.request.Request(url, data=payload, method=method)
        request.add_header("Authorization", f"Bearer {self._key}")
        request.add_header("Content-Type", "application/json")
        for name, value in (headers or {}).items():
            request.add_header(name, value)
        raw = self._send(request, self._wire.request_timeout_s, "the generator request")
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ServiceError(f"the generator answer is not JSON: {sanitize(exc)}") from None
        if not isinstance(data, dict):
            raise ServiceError("the generator answer is not a JSON object")
        return data

    def _download(self, url: str, max_bytes: int, what: str) -> bytes:
        """Fetch a result URL without the credential and with a byte ceiling.

        The URL is signed and belongs to the service's storage: the key is not
        sent to it, and neither the URL nor a failure that names it is kept.
        """
        scheme = urllib.parse.urlparse(url).scheme.lower()
        if scheme not in ("http", "https"):
            raise ServiceError(f"the {what} URL is not an http or https URL")
        request = urllib.request.Request(url, method="GET")
        raw = self._send(
            request, self._wire.download_timeout_s, f"the {what} download", max_bytes
        )
        if not raw:
            raise ServiceError(f"the {what} download returned no bytes")
        return raw

    def _send(
        self,
        request: urllib.request.Request,
        timeout_s: int,
        what: str,
        max_bytes: Optional[int] = None,
    ) -> bytes:
        limit = max_bytes if max_bytes is not None else _ERROR_BODY_BYTES
        try:
            with self._open.open(request, timeout=timeout_s) as response:
                chunks = []
                total = 0
                while True:
                    chunk = response.read(min(65_536, limit + 1 - total))
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > limit:
                        raise ServiceError(f"{what} is larger than {limit} bytes")
                    chunks.append(chunk)
                return b"".join(chunks)
        except urllib.error.HTTPError as exc:
            body = b""
            try:
                body = exc.read(_ERROR_BODY_BYTES)
            except Exception:  # the status alone classifies the failure
                pass
            code, message = "", ""
            try:
                data = json.loads(body.decode("utf-8", "replace"))
                if isinstance(data, dict):
                    code = str(data.get("code") or "")
                    message = sanitize(data.get("message") or data.get("error") or "")
            except json.JSONDecodeError:
                message = sanitize(body.decode("utf-8", "replace"))
            # The endpoint may echo the credential, not necessarily an sk-* key.
            code = sanitize(code.replace(self._key, "<key>"))
            message = message.replace(self._key, "<key>")
            raise _classify(int(exc.code), code, message, self._wire) from None
        except (urllib.error.URLError, TimeoutError, socket.timeout, OSError, HTTPException) as exc:
            raise ServiceError(f"{what} failed: {sanitize(type(exc).__name__)}") from None


def _int_or_none(value: object) -> Optional[int]:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
