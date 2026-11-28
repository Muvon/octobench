from __future__ import annotations

import json
import os
import time
from typing import TYPE_CHECKING, Any, Optional

from providers.base import Provider, ProviderRunResult, append_process_timing

if TYPE_CHECKING:
    from runners.executor import Executor


def _compact_text(value: Any, limit: int = 200) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=True)
    else:
        text = str(value)
    text = " ".join(text.split())
    if len(text) > limit:
        return text[: limit - 3] + "..."
    return text


class ClaudeProvider(Provider):
    name = "claude"

    def run_task(
        self,
        prompt: str,
        workdir: str,
        provider_model: str,
        session_name: str,
        executor: "Executor",
        resume_session_id: Optional[str] = None,
        reasoning_effort: Optional[str] = None,
    ) -> ProviderRunResult:
        if reasoning_effort is not None:
            raise ValueError("claude provider has no reasoning_effort wiring")
        # stream-json (+ --verbose, required with -p) emits the full event trace:
        # assistant messages with tool_use blocks, user tool_result blocks, and a
        # final `result` event with usage/cost. `json` would give only the final text.
        cmd = [
            "claude",
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            "--model",
            provider_model,
            "--dangerously-skip-permissions",
        ]
        # Keep the merged upstream fix out of reach. Claude searches from the
        # vendor's servers, beyond the container's network seal.
        cmd.extend(["--disallowed-tools", "WebSearch", "WebFetch"])
        if resume_session_id:
            cmd.extend(["--resume", resume_session_id])
        if os.environ.get("OCTOBENCH_NATIVE_CODE_MODE") == "1":
            # Headless claude takes the Code Mode opt-in only from --settings;
            # the same variable in the process environment is ignored.
            cmd.extend(["--settings", json.dumps(
                {"env": {"CLAUDE_CODE_EXPERIMENTAL_CODE_MODE": "1"}})])

        # Authenticate as a real user via the login credentials (Keychain on macOS,
        # mounted ~/.claude/.credentials.json in containers) — NOT an API key. Blank
        # ANTHROPIC_API_KEY for this call so claude uses the subscription login instead
        # of falling back to key-based API billing.
        start = time.time()
        process_started_ms = time.time_ns() // 1_000_000
        proc = executor.run(
            cmd,
            input_text=prompt,
            env_overrides={
                "ANTHROPIC_API_KEY": "",
                "CLAUDE_CODE_AUTO_COMPACT_WINDOW": os.environ[
                    "OCTOBENCH_CONTEXT_WINDOW"
                ],
            },
        )
        process_ended_ms = time.time_ns() // 1_000_000
        elapsed_ms = int((time.time() - start) * 1000)

        result_text = ""
        input_tokens: Optional[int] = None
        cached_input_tokens: Optional[int] = None
        output_tokens: Optional[int] = None
        total_tokens: Optional[int] = None
        duration_ms: Optional[int] = None
        cost_usd: Optional[float] = None
        session_id: Optional[str] = resume_session_id

        assistant_messages: list[str] = []
        tool_intents: list[str] = []
        tool_results: list[str] = []
        tool_names: dict[str, str] = {}  # tool_use_id -> tool name (to label results)

        for raw in (proc.stdout or "").splitlines():
            line = raw.strip()
            if not line.startswith("{"):
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            typ = obj.get("type")

            if typ == "assistant":
                for block in (obj.get("message") or {}).get("content") or []:
                    if not isinstance(block, dict):
                        continue
                    btype = block.get("type")
                    if btype == "text":
                        text = (block.get("text") or "").strip()
                        if text:
                            assistant_messages.append(_compact_text(text, 360))
                    elif btype == "tool_use":
                        name = block.get("name") or "tool"
                        if block.get("id"):
                            tool_names[block["id"]] = name
                        tool_intents.append(f"{name}: {_compact_text(block.get('input'), 180)}")

            elif typ == "user":
                for block in (obj.get("message") or {}).get("content") or []:
                    if isinstance(block, dict) and block.get("type") == "tool_result":
                        name = tool_names.get(block.get("tool_use_id"), "tool")
                        err = block.get("is_error")
                        tool_results.append(
                            f"tool={name}, success={not err}" if err is not None else f"tool={name}"
                        )

            elif typ == "result":
                result_text = str(obj.get("result", "")).strip()
                duration_ms = obj.get("duration_ms")
                cost_usd = obj.get("total_cost_usd")
                session_id = obj.get("session_id") or session_id
                usage = obj.get("usage")
                if isinstance(usage, dict):
                    try:
                        # Canonical: input excludes cached (cache-read); cache_creation
                        # is fresh input written to cache.
                        fresh = int(usage.get("input_tokens") or 0)
                        cache_create = int(usage.get("cache_creation_input_tokens") or 0)
                        input_tokens = fresh + cache_create
                        raw_cache_read = usage.get("cache_read_input_tokens")
                        cached_input_tokens = (
                            int(raw_cache_read) if raw_cache_read is not None else None
                        )
                        raw_output = usage.get("output_tokens")
                        output_tokens = int(raw_output) if raw_output is not None else None
                        if output_tokens is not None:
                            total_tokens = input_tokens + (cached_input_tokens or 0) + output_tokens
                    except Exception:
                        pass

        if not result_text and assistant_messages:
            result_text = assistant_messages[-1]

        return ProviderRunResult(
            stdout=result_text,
            stderr=(proc.stderr or "").strip(),
            exit_code=proc.exit_code,
            elapsed_ms=elapsed_ms,
            input_tokens=input_tokens,
            cached_input_tokens=cached_input_tokens,
            output_tokens=output_tokens,
            reasoning_tokens=None,
            total_tokens=total_tokens,
            provider_cost_usd=cost_usd,
            session_id=session_id,
            provider_trace={
                "assistant_messages": assistant_messages[-12:],
                "tool_intents": tool_intents[-24:],
                "tool_results": tool_results[-24:],
                "duration_ms": duration_ms,
                "cost_usd": cost_usd,
            },
            raw_output=append_process_timing(
                proc.stdout or "", process_started_ms, process_ended_ms
            ),
        )
