from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional

import yaml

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


# (input + cache writes, cache reads, output, thinking, cost in USD)
SessionUsage = tuple[int, int, int, int, float]
NO_USAGE: SessionUsage = (0, 0, 0, 0, 0.0)

MODELS_YAML = Path(__file__).resolve().parents[1] / "configs" / "models.yaml"
# Exit code the executor gives a run it stopped at the time limit.
STOPPED_BY_HARNESS = 124
# Anthropic prices a cache write as a multiple of the model's input rate.
WRITE_1H_RATE = 2.0
WRITE_5M_RATE = 1.25


def _session_usage(result: dict[str, Any]) -> SessionUsage:
    """Everything the session has billed so far, from its `result` event.

    `modelUsage` covers every model call. `usage` leaves out the calls that
    compact the context, although `total_cost_usd` charges for them.
    """
    models = result["modelUsage"].values()
    return (
        sum(m["inputTokens"] + m["cacheCreationInputTokens"] for m in models),
        sum(m["cacheReadInputTokens"] for m in models),
        sum(m["outputTokens"] for m in models),
        sum(m["thinkingTokens"] for m in models),
        result["total_cost_usd"],
    )


def _transcript_usage(lines: list[str]) -> Optional[SessionUsage]:
    """The same totals from the session's transcript, for a run killed too early
    to print them. None when no model call was recorded."""
    calls: dict[str, tuple[str, dict[str, Any]]] = {}
    compaction_model = ""
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue  # cut short by the kill
        if entry.get("type") == "assistant":
            # One call spans several entries; the last one has its full usage.
            message = entry["message"]
            if message["model"] != "<synthetic>":
                calls[message["id"]] = (message["model"], message["usage"])
        elif (attachment := entry.get("attachment") or {}).get("type") == "model_call":
            # Calls that compact the context are kept apart from the messages.
            if "sent" in attachment:
                compaction_model = attachment["sent"]["model"]
            elif usage := attachment["came"].get("usage"):
                calls[attachment["came"]["requestId"]] = (compaction_model, usage)
    if not calls:
        return None

    specs = yaml.safe_load(MODELS_YAML.read_text(encoding="utf-8"))["models"].values()
    pricing = {
        spec["providers"]["claude"]: spec["pricing"]
        for spec in specs
        if "claude" in spec.get("providers", {}) and "pricing" in spec
    }
    fresh = cached = output = thinking = 0
    cost = 0.0
    for model, usage in calls.values():
        rate = pricing[model]
        writes = usage["cache_creation"]
        write_1h = writes["ephemeral_1h_input_tokens"]
        write_5m = writes["ephemeral_5m_input_tokens"]
        fresh += usage["input_tokens"] + write_1h + write_5m
        cached += usage["cache_read_input_tokens"]
        output += usage["output_tokens"]
        thinking += usage["output_tokens_details"]["thinking_tokens"]
        cost += (
            (usage["input_tokens"] + write_1h * WRITE_1H_RATE + write_5m * WRITE_5M_RATE)
            * rate["input"]
            + usage["cache_read_input_tokens"] * rate["cached_input"]
            + usage["output_tokens"] * rate["output"]
        ) / 1_000_000
    return fresh, cached, output, thinking, cost


class ClaudeProvider(Provider):
    name = "claude"

    def __init__(self) -> None:
        # session id -> usage already reported by that session. `modelUsage` and
        # `total_cost_usd` continue across --resume, so a resumed turn is charged
        # only for the difference. The long-run runner keeps one provider
        # instance per sequence, which is what makes this work.
        self._reported_usage: dict[str, SessionUsage] = {}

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
        if reasoning_effort:
            cmd.extend(["--effort", reasoning_effort])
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
        reasoning_tokens: Optional[int] = None
        total_tokens: Optional[int] = None
        duration_ms: Optional[int] = None
        cost_usd: Optional[float] = None
        session_id: Optional[str] = resume_session_id
        session_usage: Optional[SessionUsage] = None
        running_session = resume_session_id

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
            running_session = obj.get("session_id") or running_session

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
                session_id = obj.get("session_id") or session_id
                session_usage = _session_usage(obj)

        # A killed run prints no `result`, or only one from before its last calls.
        if running_session and (session_usage is None or proc.exit_code == STOPPED_BY_HARNESS):
            session_usage = _transcript_usage(executor.claude_session_lines(running_session))

        if session_usage is not None:
            reported = self._reported_usage.get(resume_session_id or "", NO_USAGE)
            self._reported_usage[running_session or ""] = session_usage
            input_tokens, cached_input_tokens, output_with_thinking, reasoning_tokens = (
                now - before for now, before in zip(session_usage[:4], reported[:4])
            )
            output_tokens = output_with_thinking - reasoning_tokens
            total_tokens = input_tokens + cached_input_tokens + output_with_thinking
            cost_usd = session_usage[4] - reported[4]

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
            reasoning_tokens=reasoning_tokens,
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
