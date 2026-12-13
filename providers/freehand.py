"""Freehand's headless release CLI. Session counters are cumulative across resumes."""
from __future__ import annotations

import json
import re
import time

from providers.base import Provider, ProviderRunResult, append_process_timing
from runners.executor import Executor

SID = re.compile(r"[0-9]{8}-[0-9]{6}-[0-9a-f]{6}")
COUNTERS = ("input_tokens", "cached_tokens", "output_tokens", "reasoning_tokens")
# Read only the numeric fields, not the transcript, account or task contents.
META = """import json,os,sys
from pathlib import Path
root=Path(os.environ.get('FREEHAND_HOME') or Path.home()/'.freehand')
m=json.loads((root/'sessions'/sys.argv[1]/'.state'/'meta.json').read_text())
print(json.dumps([m[k] for k in sys.argv[2:]]))"""


def counters(executor: Executor, sid: str) -> list[int]:
    if not SID.fullmatch(sid):
        raise ValueError("invalid Freehand session id")
    r = executor.run(["python3", "-c", META, sid, *COUNTERS])
    if r.exit_code:
        raise ValueError("Freehand session counters unavailable")
    v = json.loads(r.stdout)
    if not isinstance(v, list) or len(v) != len(COUNTERS) or any(type(n) is not int or n < 0 for n in v):
        raise ValueError("invalid Freehand session counters")
    return v


class FreehandProvider(Provider):
    name = "freehand"

    def run_task(self, prompt: str, workdir: str, provider_model: str, session_name: str,
                 executor: Executor, resume_session_id: str | None = None,
                 reasoning_effort: str | None = None) -> ProviderRunResult:
        start = time.monotonic()
        raw = stderr = final = ""
        rc = 1
        sid = None
        metrics = {}
        tools = []
        start_ms = time.time_ns() // 1_000_000
        end_ms = start_ms
        try:
            before = counters(executor, resume_session_id) if resume_session_id else [0] * len(COUNTERS)
            cmd = ["freehand", "-p", "-", "--json", "--model", provider_model]
            if reasoning_effort:
                cmd += ["--effort", reasoning_effort]
            if resume_session_id:
                cmd += ["--resume", resume_session_id]
            start_ms = time.time_ns() // 1_000_000
            p = executor.run(cmd, input_text=prompt)
            end_ms = time.time_ns() // 1_000_000
            raw, stderr, rc = p.stdout or "", p.stderr or "", p.exit_code
            result = None
            for line in raw.split("\n"):
                if not line:
                    continue
                e = json.loads(line)
                if not isinstance(e, dict):
                    raise ValueError("invalid Freehand event")
                kind = e.get("type")
                if kind == "session":
                    ident = e.get("id")
                    if (sid is not None or not isinstance(ident, str) or not SID.fullmatch(ident)
                            or e.get("resumed") is not bool(resume_session_id)
                            or (resume_session_id and ident != resume_session_id)):
                        raise ValueError("Freehand session did not match invocation")
                    sid = ident
                elif kind == "tool_start":
                    tools.append(e["name"])
                elif kind == "result":
                    if result is not None:
                        raise ValueError("duplicate Freehand result")
                    result = e
            if result is None:
                raise ValueError("Freehand produced no final result")
            if result.get("status") in {"error", "stopped_usage_limit", "interrupted"}:
                raise ValueError(str(result.get("summary") or result.get("status")))
            if result.get("status") not in {"done", "replied", "stopped_max_turns", "stopped_max_cost", "stopped_refusal"}:
                raise ValueError("unknown Freehand result status")
            if not sid or result.get("model") != provider_model:
                raise ValueError("Freehand session or model missing/mismatched")
            final = str(result.get("summary") or "")
            after = counters(executor, sid)
            inp, cached, out, reasoning = [n - prev for n, prev in zip(after, before)]
            if min(inp - cached, cached, out - reasoning, reasoning) < 0:
                raise ValueError("invalid Freehand per-turn token delta")
            metrics = dict(input_tokens=inp-cached, cached_input_tokens=cached,
                           output_tokens=out-reasoning, reasoning_tokens=reasoning, total_tokens=inp+out)
        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as exc:
            rc = rc or 1
            stderr = f"{stderr}\nfreehand: {exc}".strip()
        return ProviderRunResult(stdout=final, stderr=stderr, exit_code=rc,
                                 elapsed_ms=int((time.monotonic()-start)*1000), session_id=sid,
                                 provider_trace={"tool_calls": tools}, **metrics,
                                 raw_output=append_process_timing(raw, start_ms, end_ms))
