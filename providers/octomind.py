from __future__ import annotations

import json
import os
import re
import time
from typing import TYPE_CHECKING, Any, Optional, Sequence

from providers.base import Provider, ProviderRunResult, append_process_timing

if TYPE_CHECKING:
    from runners.executor import Executor

ANSI_ESCAPE_RE = re.compile(r"\x1B[@-_][0-?]*[ -/]*[@-~]")

# Octomind has no tool denylist key. For the same isolation as the other clients,
# exclude web search and web fetch (besydr:fetch reads the internet). Besydr's
# memory and board ship with octomind by default, so they stay. Keep this
# allowlist in sync with the capabilities of the tap's agents/developer/default.toml.
DEVELOPER_ALLOWED_TOOLS = [
    "core:*",
    "orchestration:*",
    "octofs:shell",
    "octofs:view",
    "octofs:text_edit",
    "octofs:batch_edit",
    "octofs:symbol",
    "besydr:memory",
    "besydr:board",
]


def _clean(text: str) -> str:
    text = ANSI_ESCAPE_RE.sub("", text)
    return "".join(ch for ch in text if ch in ("\n", "\t", "\r") or ord(ch) >= 32)


def _compact_text(value: Any, limit: int = 220) -> str:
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


def _iter_jsonl_records(text: str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except Exception:
            # Ignore non-JSONL/noisy lines by design.
            continue
        if isinstance(obj, dict):
            records.append(obj)
    return records


# (input, output, cache_read, cache_write, reasoning, aux_input, aux_output,
# aux_cost) — running totals already billed for a session, so a resumed turn
# pays its own.
SessionUsage = tuple[int, int, int, int, int, int, int, float]
NO_USAGE: SessionUsage = (0, 0, 0, 0, 0, 0, 0, 0.0)


def _extract_from_jsonl(
    records: list[dict[str, Any]],
    baseline: SessionUsage = NO_USAGE,
) -> tuple[
    str,
    list[str],
    list[str],
    list[str],
    Optional[int],
    Optional[int],
    Optional[int],
    Optional[int],
    Optional[int],
    Optional[int],
    Optional[int],
    Optional[float],
    SessionUsage,
]:
    assistant_messages: list[str] = []  # compacted, for judge-evidence trace
    full_assistant: list[str] = []       # full text, for the actual verdict
    tool_intents: list[str] = []
    tool_results: list[str] = []

    input_tokens: Optional[int] = None
    cached_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    reasoning_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    aux_input_tokens: Optional[int] = None
    aux_output_tokens: Optional[int] = None
    aux_cost_usd: Optional[float] = None
    last_cost_meta: Optional[dict[str, Any]] = None
    new_baseline: SessionUsage = baseline

    for obj in records:
        typ = str(obj.get("type", "")).strip().lower()
        if typ == "assistant":
            content = obj.get("content")
            # Preserve the FULL message (with newlines) for the verdict — QA/IFEval
            # grade this text. The compacted copy is only for the judge trace.
            full = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
            full = (full or "").strip()
            if full:
                full_assistant.append(full)
                assistant_messages.append(_compact_text(content, limit=360))
        elif typ == "tool_use":
            tool_name = obj.get("tool") or typ
            params = obj.get("params")
            if params is not None:
                tool_intents.append(f"{_compact_text(tool_name, 80)}: {_compact_text(params, 180)}")
            else:
                tool_intents.append(_compact_text(tool_name, 120))
        elif typ == "tool_result":
            tool_name = obj.get("tool") or "unknown"
            server = obj.get("server")
            success = obj.get("success")
            parts = [f"tool={_compact_text(tool_name, 80)}"]
            if server is not None:
                parts.append(f"server={_compact_text(server, 80)}")
            if success is not None:
                parts.append(f"success={success}")
            tool_results.append(", ".join(parts))
        elif typ == "cost":
            last_cost_meta = obj

    if last_cost_meta is not None:
        # Every counter on the cost event is a RUNNING TOTAL for the session,
        # session_tokens included — measured on a 2-turn run: turn 1 reported
        # 718,613 and turn 2 reported 2,699,666, and in both turns the parts sum
        # exactly to session_tokens. `baseline` is what this session had already
        # reported, so a resumed turn is billed for its own work only.
        try:
            raw_in = int(last_cost_meta.get("input_tokens") or 0)
            raw_out = int(last_cost_meta.get("output_tokens") or 0)
            raw_cached = int(
                last_cost_meta.get("cache_read_tokens")
                or last_cost_meta.get("cached_tokens")
                or 0
            )
            raw_cache_write = int(last_cost_meta.get("cache_write_tokens") or 0)
            raw_reasoning = int(last_cost_meta.get("reasoning_tokens") or 0)
            # octomind >= 0.55: compression folds + supervisor calls, which the
            # main counters exclude (measured: duckdb session $4.48 real vs $3.41
            # from main tokens alone). Older binaries omit the fields -> 0.
            raw_aux_in = int(last_cost_meta.get("aux_input_tokens") or 0)
            raw_aux_out = int(last_cost_meta.get("aux_output_tokens") or 0)
            # Provider-reported USD of those calls; binaries that predate it
            # leave the auxiliary cost UNKNOWN rather than repriced.
            aux_cost_reported = "aux_cost" in last_cost_meta
            raw_aux_cost = float(last_cost_meta.get("aux_cost") or 0.0)
        except Exception:
            raw_in = raw_out = raw_cached = raw_cache_write = raw_reasoning = 0
            raw_aux_in = raw_aux_out = 0
            aux_cost_reported = False
            raw_aux_cost = 0.0
        b_in, b_out, b_cached, b_write, b_reason, b_aux_in, b_aux_out, b_aux_cost = baseline
        # Canonical semantics, identical to claude and codex:
        #   input  = fresh input, cache WRITES included (they are billed input)
        #   cached = cache reads
        #   output = visible/non-reasoning completion
        #   reasoning = separate output-rate tokens, billed by compute_cost()
        input_tokens = max(raw_in - b_in, 0) + max(raw_cache_write - b_write, 0)
        cached_tokens = max(raw_cached - b_cached, 0)
        reasoning_tokens = max(raw_reasoning - b_reason, 0)
        output_tokens = max(raw_out - b_out, 0)
        total_tokens = input_tokens + cached_tokens + output_tokens + reasoning_tokens
        aux_input_tokens = max(raw_aux_in - b_aux_in, 0)
        aux_output_tokens = max(raw_aux_out - b_aux_out, 0)
        aux_cost_usd = max(raw_aux_cost - b_aux_cost, 0.0) if aux_cost_reported else None
        new_baseline = (
            raw_in,
            raw_out,
            raw_cached,
            raw_cache_write,
            raw_reasoning,
            raw_aux_in,
            raw_aux_out,
            raw_aux_cost,
        )

    final_text = full_assistant[-1] if full_assistant else ""
    return (
        final_text,
        assistant_messages[-12:],
        tool_intents,
        tool_results,
        input_tokens,
        cached_tokens,
        output_tokens,
        reasoning_tokens,
        total_tokens,
        aux_input_tokens,
        aux_output_tokens,
        aux_cost_usd,
        new_baseline,
    )


class OctomindProvider(Provider):
    name = "octomind"

    def __init__(self) -> None:
        # session name -> cumulative usage already reported by that session, so a
        # resumed turn can be charged for its own work only. The long-run runner
        # keeps one provider instance per sequence, which is what makes this work.
        self._session_usage: dict[str, SessionUsage] = {}

    def run_task(
        self,
        prompt: str,
        workdir: str,
        provider_model: str,
        session_name: str,
        executor: "Executor",
        resume_session_id: Optional[str] = None,
        reasoning_effort: Optional[str] = None,
        # Stock tap role to run instead of the coding agent (e.g. "writer").
        stock_role: Optional[str] = None,
        # Config overrides for this process only (octomind `-c key=value`).
        # A stock role keeps its own prompt and tools, so the only override a
        # creative track passes is the provider of one capability.
        config_overrides: Optional[Sequence[str]] = None,
    ) -> ProviderRunResult:
        # Use the shipped developer agent and its stock prompt for coding runs.
        agent_tag = os.environ.get("OCTOMIND_AGENT", "developer")
        if stock_role:
            # A creative track names the stock tap role it measures. That role
            # keeps its own prompt and its own tools, so neither the developer
            # tool allowlist nor a workflow may replace it.
            if os.environ.get("OCTOMIND_WORKFLOW"):
                raise ValueError(
                    "stock_role cannot run with OCTOMIND_WORKFLOW set: a workflow "
                    "replaces the stock role"
                )
            agent_tag = stock_role
        # OCTOMIND_WORKFLOW switches to octomind's multi-step workflow engine
        # (e.g. `develop`: context -> developer <-> evaluator loop). Workflows
        # take no --model flag; the model binds via a `[taps]` mapping appended
        # to the runtime config (see cli/swebench.py). Same stdin/jsonl contract.
        workflow = os.environ.get("OCTOMIND_WORKFLOW")
        if workflow:
            main_cmd = ["octomind", "workflow", workflow, "--format=jsonl"]
        else:
            main_cmd = [
                "octomind",
                "run",
                agent_tag,
                "--name",
                session_name,
                "--model",
                provider_model,
                "--format=jsonl",
            ]
            if not stock_role:
                main_cmd.extend(
                    ["-c", f"mcp.allowed_tools={json.dumps(DEVELOPER_ALLOWED_TOOLS)}"]
                )
            for override in config_overrides or ():
                main_cmd.extend(["-c", override])
            # Multi-turn: resume the named session. --name with an existing
            # session name auto-resumes in octomind, but -r is explicit.
            if resume_session_id:
                main_cmd.extend(["-r", resume_session_id])
        if reasoning_effort:
            main_cmd.extend(["-c", f"model.reasoning_effort={reasoning_effort}"])

        start = time.time()
        process_started_ms = time.time_ns() // 1_000_000
        main = executor.run(
            main_cmd,
            env_overrides={"OCTOMIND_CONFIG_PATH": executor.octomind_config_path()},
            input_text=prompt,
        )
        process_ended_ms = time.time_ns() // 1_000_000
        elapsed_ms = int((time.time() - start) * 1000)

        combined = (main.stdout or "") + "\n" + (main.stderr or "")
        records = _iter_jsonl_records(combined)
        (
            final_text,
            assistant_messages,
            tool_intents,
            tool_results,
            input_tokens,
            cached_input_tokens,
            output_tokens,
            reasoning_tokens,
            total_tokens,
            aux_input_tokens,
            aux_output_tokens,
            aux_cost_usd,
            new_baseline,
        ) = _extract_from_jsonl(records, self._session_usage.get(session_name, NO_USAGE))
        self._session_usage[session_name] = new_baseline

        if not final_text and not stock_role:
            # Fallback to legacy text extraction for non-jsonl output variants. A
            # stock role whose stream holds no assistant record produced no reply:
            # its stdout is transport, never its answer, so the text stays empty
            # and a file it wrote is the only possible deliverable.
            final_text = _clean(main.stdout or "").strip()

        return ProviderRunResult(
            stdout=final_text,
            stderr=(main.stderr or "").strip(),
            exit_code=main.exit_code,
            elapsed_ms=elapsed_ms,
            input_tokens=input_tokens,
            cached_input_tokens=cached_input_tokens,
            output_tokens=output_tokens,
            reasoning_tokens=reasoning_tokens,
            total_tokens=total_tokens,
            aux_input_tokens=aux_input_tokens,
            aux_output_tokens=aux_output_tokens,
            aux_cost_usd=aux_cost_usd,
            session_id=session_name,
            provider_trace={
                "assistant_messages": assistant_messages,
                "tool_intents": tool_intents,
                "tool_results": tool_results,
            },
            raw_output=append_process_timing(
                main.stdout or "", process_started_ms, process_ended_ms
            ),
        )
