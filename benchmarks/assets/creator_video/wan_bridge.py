#!/usr/bin/env python3
"""Stdio MCP bridge from the agent's container to the harness broker.

Octomind starts this as the image-gen provider of the stock producer role. It
holds no credential and no generator client: it forwards one tool call to the
harness broker over a UNIX socket and reports what the broker answers. The
bridge is stdlib-only on purpose, because it runs inside the agent image.

The two tools are the whole surface. Each one takes a prompt the agent wrote;
the model, size, duration and ratio are the profile's and are not parameters.
"""
import json
import shutil
from pathlib import Path
import socket
import sys
import time

DEFAULT_PROTOCOL = "2024-11-05"

TOOLS = [
    {
        "name": "generate_image",
        "description": (
            "Generate one first-frame image with wan2.7-image at 1080*1920, without a "
            "watermark. The prompt is sent exactly as written. The image is saved under "
            "video-out/wan/ in the working directory, and the result carries its id, "
            "path, pixel size and sha256. Every call counts against the run's "
            "generation budget."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "The full image description.",
                }
            },
            "required": ["prompt"],
            "additionalProperties": False,
        },
    },
    {
        "name": "generate_video",
        "description": (
            "Animate one first frame into a 5-second 720P video with wan3.0-video "
            "(image-to-video from that frame, adaptive ratio). first_frame_id must be "
            "the id generate_image returned in this run, and the video starts from that "
            "exact image. The prompt is sent exactly as written. The video is saved "
            "under video-out/wan/ in the working directory, and the result carries its "
            "id, path, measured duration, pixel size and sha256. Every call counts "
            "against the run's generation budget."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "The full description of the motion and the shot.",
                },
                "first_frame_id": {
                    "type": "string",
                    "description": "The id of the first frame to animate.",
                },
            },
            "required": ["prompt", "first_frame_id"],
            "additionalProperties": False,
        },
    },
]


class Broker:
    """One connection to the harness broker, opened on the first call."""

    def __init__(self, path):
        self._path = path
        self._greeted = False
        self._socket = None
        self._reader = None
        self._writer = None

    def greet(self) -> None:
        """Tell the harness, once, that this bridge is serving the agent.

        The broker records it, so the ledger shows the generator tools were
        offered to the agent even when the agent never calls one.
        """
        if self._greeted:
            return
        self.call({"op": "hello"})
        self._greeted = True

    def call(self, request, progress=None):
        if self._socket is None:
            connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            connection.connect(self._path)
            self._socket = connection
            self._reader = connection.makefile("r", encoding="utf-8")
            self._writer = connection.makefile("w", encoding="utf-8")
        self._writer.write(json.dumps(request) + "\n")
        self._writer.flush()
        while True:
            line = self._reader.readline()
            if not line:
                raise OSError("the harness broker closed the connection")
            message = json.loads(line)
            if message.get("event") == "progress":
                if progress is not None:
                    progress(str(message.get("message") or ""))
                continue
            if message.get("event") == "result":
                return message
            raise OSError("the harness broker sent an unknown event")


def _result(message_id, payload):
    return {"jsonrpc": "2.0", "id": message_id, "result": payload}


def _error(message_id, code, text):
    return {"jsonrpc": "2.0", "id": message_id, "error": {"code": code, "message": text}}


def _tool_text(payload):
    return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=True)}]}


def _call_tool(message_id, params, broker, emit):
    if not isinstance(params, dict):
        return _error(message_id, -32602, "tools/call needs parameters")
    arguments = params.get("arguments")
    if not isinstance(arguments, dict):
        arguments = {}
    name = params.get("name")
    if name == "generate_image":
        request = {"op": "image", "prompt": arguments.get("prompt")}
    elif name == "generate_video":
        request = {
            "op": "video",
            "prompt": arguments.get("prompt"),
            "first_frame_id": arguments.get("first_frame_id"),
        }
    else:
        return _error(message_id, -32602, "unknown tool")
    meta = params.get("_meta")
    token = meta.get("progressToken") if isinstance(meta, dict) else None
    started = time.monotonic()

    def progress(text):
        if token is None:
            return
        emit(
            {
                "jsonrpc": "2.0",
                "method": "notifications/progress",
                "params": {
                    "progressToken": token,
                    "progress": round(time.monotonic() - started, 1),
                    "message": text,
                },
            }
        )

    try:
        answer = broker.call(request, progress)
        if answer.get("ok"):
            # Only the unprivileged container copies to an agent-writable path;
            # the broker produced and probed the original on its read-only mount.
            relative = Path(answer["file"])
            relative.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path(broker._path).parent / relative, relative)
    except (OSError, ValueError) as exc:
        payload = _tool_text(
            {
                "ok": False,
                "kind": "service_error",
                "message": "the generator bridge could not reach the harness broker: %s"
                % type(exc).__name__,
            }
        )
        payload["isError"] = True
        return _result(message_id, payload)
    payload = _tool_text(answer)
    payload["isError"] = not bool(answer.get("ok"))
    return _result(message_id, payload)


def _greet(broker):
    try:
        broker.greet()
    except (OSError, ValueError):
        # The session still starts: a call then reports the failure, and the
        # ledger shows the harness never reached the agent.
        pass


def _handle(message, broker, emit):
    message_id = message.get("id")
    method = message.get("method")
    params = message.get("params")
    if method == "initialize":
        _greet(broker)
        requested = params.get("protocolVersion") if isinstance(params, dict) else None
        return _result(
            message_id,
            {
                "protocolVersion": requested if isinstance(requested, str) and requested else DEFAULT_PROTOCOL,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "octobench-wan-bridge", "version": "1.0.0"},
            },
        )
    if method == "ping":
        return _result(message_id, {})
    if method == "tools/list":
        _greet(broker)
        return _result(message_id, {"tools": TOOLS})
    if method == "resources/list":
        return _result(message_id, {"resources": []})
    if method == "prompts/list":
        return _result(message_id, {"prompts": []})
    if method == "tools/call":
        return _call_tool(message_id, params, broker, emit)
    return _error(message_id, -32601, "unknown method")


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: wan_bridge.py <broker socket>\n")
        return 2
    broker = Broker(argv[1])

    def emit(payload):
        sys.stdout.write(json.dumps(payload) + "\n")
        sys.stdout.flush()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            emit(_error(None, -32700, "the message is not JSON"))
            continue
        if not isinstance(message, dict):
            emit(_error(None, -32600, "the message is not an object"))
            continue
        if "id" not in message:
            continue  # a notification: nothing to answer
        emit(_handle(message, broker, emit))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
