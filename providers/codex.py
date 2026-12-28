from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any, Optional

from providers.base import Provider, ProviderRunResult, append_process_timing

if TYPE_CHECKING:
    from runners.executor import Executor


def _read_responses(sessions_dir: Path, session_id: str) -> dict[str, dict[str, int]]:
    """Token usage of every model response in a session, by response id.

    Codex writes one record per response to its rollout files. They include the
    calls that compact the context, which `turn.completed.usage` leaves out, and
    they exist even when the run is killed before that event. Subagents keep
    rollouts of their own under the same session id.
    """
    responses: dict[str, dict[str, int]] = {}
    for rollout in sessions_dir.rglob("*.jsonl"):
        with rollout.open(encoding="utf-8") as lines:
            for line in lines:
                if '"token_usage_record"' not in line or session_id not in line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    # The last record of a killed process, cut short.
                    continue
                payload = record.get("payload")
                if (
                    record.get("type") == "token_usage_record"
                    and payload["session_id"] == session_id
                ):
                    responses[payload["response_id"]] = payload["usage"]
    return responses


class CodexProvider(Provider):
    name = "codex"

    def __init__(self) -> None:
        # Responses already charged to an earlier turn. A resumed session appends
        # to the same rollout, and the long-run runner keeps one provider
        # instance per sequence, so a turn pays only for its own responses.
        self._charged_responses: set[str] = set()
        self._turn_number = 0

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
        # Paths must be valid inside the executor's environment (host cwd or the
        # container's /workspace); the result file is read back via the host mount.
        ws = executor.container_workspace()
        out_name = f"_provider_output_{session_name}.txt"
        output_file = f"{ws}/{out_name}"
        # `<profile>/<model>` (configs/models.yaml) runs the model under the codex
        # profile configs/codex/<profile>.config.toml, which names its provider and
        # settings; a plain model name keeps codex's default route.
        profile, separator, model = provider_model.partition("/")
        if not separator:
            model = profile
            profile = ""
        # Index at which `-c` overrides are spliced in: they must follow the
        # subcommand (and its session-id positional) to bind to it.
        opts_at = 4 if resume_session_id else 2
        if resume_session_id:
            # `codex exec resume <SESSION_ID>` continues a prior session.
            cmd = [
                "codex",
                "exec",
                "resume",
                resume_session_id,
                "--json",
                "-m",
                model,
                # `resume` takes neither -C nor -s. The executor already runs it
                # with the workspace as cwd; the sandbox mode has to come in as
                # the config key -s would have set (same value as turn 1).
                "-c",
                'sandbox_mode="danger-full-access"',
                "--skip-git-repo-check",
                "--output-last-message",
                output_file,
                "-",
            ]
        else:
            cmd = [
                "codex",
                "exec",
                "--json",
                "-m",
                model,
                "-C",
                ws,
                # danger-full-access (not workspace-write): codex's sandboxed modes wrap
                # every shell command in bubblewrap (bwrap), which isn't present and can't
                # run in the unprivileged container — so commands fail before starting. The
                # container is already the isolation boundary (like claude's IS_SANDBOX=1),
                # so we let codex run commands directly.
                "-s",
                "danger-full-access",
                "--skip-git-repo-check",
                "--output-last-message",
                output_file,
                "-",
            ]

        overrides = [
            "-c",
            f"model_context_window={os.environ['OCTOBENCH_CONTEXT_WINDOW']}",
            # No client may search the web (claude drops WebSearch/WebFetch,
            # opencode denies them). Codex offers its hosted `web_search` tool by
            # default, and the ChatGPT login loads app connectors, one of them an
            # internet search through chatgpt.com, which the network seal allows.
            "-c",
            'web_search="disabled"',
            "-c",
            "features.apps=false",
        ]
        if os.environ.get("OCTOBENCH_NATIVE_CODE_MODE") == "1":
            overrides.extend(["-c", "features.code_mode=true"])
        if reasoning_effort:
            overrides.extend(["-c", f"model_reasoning_effort={json.dumps(reasoning_effort)}"])
        cmd[opts_at:opts_at] = overrides
        # A top-level option: `exec resume` takes no -p of its own.
        if profile:
            cmd[1:1] = ["-p", profile]

        self._turn_number += 1
        start = time.time()
        process_started_ms = time.time_ns() // 1_000_000
        proc = executor.run(cmd, input_text=prompt)
        process_ended_ms = time.time_ns() // 1_000_000
        elapsed_ms = int((time.time() - start) * 1000)

        stdout = ""
        host_output = executor.workspace_host_path() / out_name
        if host_output.exists():
            try:
                stdout = host_output.read_text(encoding="utf-8").strip()
            except Exception:
                stdout = (proc.stdout or "").strip()
        else:
            stdout = (proc.stdout or "").strip()

        input_tokens: Optional[int] = None
        cached_input_tokens: Optional[int] = None
        output_tokens: Optional[int] = None
        reasoning_tokens: Optional[int] = None
        total_tokens: Optional[int] = None
        session_id: Optional[str] = resume_session_id
        assistant_messages: list[str] = []
        tool_intents: list[str] = []
        tool_results: list[str] = []

        def _compact_text(value: Any, limit: int = 180) -> str:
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

        def _tool_summary(item: dict[str, Any]) -> Optional[str]:
            item_type = str(item.get("type", "")).strip()
            if not item_type:
                return None
            type_lower = item_type.lower()
            if (
                "tool" not in type_lower
                and "command" not in type_lower
                and "function" not in type_lower
            ):
                return None

            name = (
                item.get("name")
                or item.get("tool_name")
                or item.get("function_name")
                or item.get("tool")
                or item_type
            )
            args = (
                item.get("arguments")
                or item.get("input")
                or item.get("params")
                or item.get("command")
                or item.get("cmd")
            )
            name_text = _compact_text(name, limit=60)
            args_text = _compact_text(args, limit=180)
            if args_text:
                return f"{name_text}: {args_text}"
            return name_text

        for line in (proc.stdout or "").splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            # Extract session ID for multi-turn resumption. Codex 0.146 names it
            # thread_id on the `thread.started` event; older builds used
            # session_id. Without this the id stays None and every long-run turn
            # silently starts a fresh session.
            raw_session_id = (
                obj.get("thread_id") or obj.get("session_id") or obj.get("session")
            )
            if isinstance(raw_session_id, str):
                session_id = raw_session_id
            item = obj.get("item")
            if isinstance(item, dict) and item.get("type") == "agent_message":
                text = item.get("text")
                if isinstance(text, str) and text.strip():
                    msg = text.strip()
                    stdout = msg
                    assistant_messages.append(_compact_text(msg, limit=360))
            if isinstance(item, dict):
                summary = _tool_summary(item)
                if summary:
                    item_type = str(item.get("type", "")).lower()
                    if "result" in item_type:
                        tool_results.append(summary)
                    else:
                        tool_intents.append(summary)

        # Keep evidence compact and bounded.
        assistant_messages = assistant_messages[-12:]
        tool_intents = tool_intents[-24:]
        tool_results = tool_results[-24:]
        if session_id is not None:
            executor.retain_codex_rollout(session_id, self._turn_number)
            responses = _read_responses(executor.codex_sessions_host_path(), session_id)
            new = [responses[r] for r in responses.keys() - self._charged_responses]
            self._charged_responses.update(responses)
            if new:
                # Codex counts cached input inside `input_tokens` and reasoning
                # inside `output_tokens`; the benchmark keeps all four apart.
                cached_input_tokens = sum(u["cached_input_tokens"] for u in new)
                input_tokens = sum(u["input_tokens"] for u in new) - cached_input_tokens
                reasoning_tokens = sum(u["reasoning_output_tokens"] for u in new)
                output_tokens = sum(u["output_tokens"] for u in new) - reasoning_tokens
                total_tokens = (
                    input_tokens + cached_input_tokens + output_tokens + reasoning_tokens
                )

        return ProviderRunResult(
            stdout=stdout,
            stderr=(proc.stderr or "").strip(),
            exit_code=proc.exit_code,
            elapsed_ms=elapsed_ms,
            input_tokens=input_tokens,
            cached_input_tokens=cached_input_tokens,
            output_tokens=output_tokens,
            reasoning_tokens=reasoning_tokens,
            total_tokens=total_tokens,
            session_id=session_id,
            provider_trace={
                "assistant_messages": assistant_messages,
                "tool_intents": tool_intents,
                "tool_results": tool_results,
            },
            raw_output=append_process_timing(
                proc.stdout or "", process_started_ms, process_ended_ms
            ),
        )
