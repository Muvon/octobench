from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Iterator, Optional

from providers.base import Provider, ProviderRunResult, append_process_timing

if TYPE_CHECKING:
    from runners.executor import Executor


@dataclass(frozen=True)
class OpencodeUsage:
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    reasoning_tokens: int

    def __sub__(self, previous: OpencodeUsage) -> OpencodeUsage:
        return OpencodeUsage(
            input_tokens=self.input_tokens - previous.input_tokens,
            cached_input_tokens=self.cached_input_tokens - previous.cached_input_tokens,
            output_tokens=self.output_tokens - previous.output_tokens,
            reasoning_tokens=self.reasoning_tokens - previous.reasoning_tokens,
        )

    @property
    def total_tokens(self) -> int:
        return (
            self.input_tokens
            + self.cached_input_tokens
            + self.output_tokens
            + self.reasoning_tokens
        )


@dataclass(frozen=True)
class OpencodeOutput:
    final_text: str
    session_id: Optional[str]
    tool_titles: list[str]


@contextmanager
def open_opencode_db(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Open the live OpenCode store read-only, including its WAL contents."""
    if not db_path.is_file():
        raise FileNotFoundError(f"OpenCode usage database not found: {db_path}")
    uri = f"{db_path.resolve().as_uri()}?mode=ro"
    db = sqlite3.connect(uri, uri=True)
    try:
        yield db
    finally:
        db.close()


def read_opencode_usage(
    db_path: Path,
    root_session_id: str,
    start_ms: int,
    end_ms: int,
) -> OpencodeUsage:
    """Sum request usage for a root session tree inside an inclusive window."""
    if end_ms < start_ms:
        raise ValueError(f"OpenCode usage window ends before it starts: {start_ms}..{end_ms}")

    with open_opencode_db(db_path) as db:
        if db.execute("SELECT 1 FROM session WHERE id = ?", (root_session_id,)).fetchone() is None:
            raise ValueError(f"OpenCode session not found: {root_session_id}")
        rows = db.execute(
            """
            WITH RECURSIVE session_tree(id) AS (
                SELECT id FROM session WHERE id = ?
                UNION ALL
                SELECT session.id
                FROM session
                JOIN session_tree ON session.parent_id = session_tree.id
            )
            SELECT part.data
            FROM part
            JOIN session_tree ON part.session_id = session_tree.id
            WHERE part.time_created >= ?
              AND part.time_created <= ?
              AND json_extract(part.data, '$.type') = 'step-finish'
            ORDER BY part.time_created, part.id
            """,
            (root_session_id, start_ms, end_ms),
        ).fetchall()

    input_tokens = 0
    cached_input_tokens = 0
    output_tokens = 0
    reasoning_tokens = 0
    for (raw_data,) in rows:
        data = json.loads(raw_data)
        tokens = data["tokens"]
        cache = tokens["cache"]
        values = {
            "input": tokens["input"],
            "output": tokens["output"],
            "reasoning": tokens["reasoning"],
            "cache.read": cache["read"],
            "cache.write": cache["write"],
        }
        for name, value in values.items():
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"OpenCode step-finish tokens.{name} is not an integer")
        input_tokens += values["input"] + values["cache.write"]
        cached_input_tokens += values["cache.read"]
        output_tokens += values["output"]
        reasoning_tokens += values["reasoning"]

    return OpencodeUsage(
        input_tokens=input_tokens,
        cached_input_tokens=cached_input_tokens,
        output_tokens=output_tokens,
        reasoning_tokens=reasoning_tokens,
    )


def parse_opencode_output(stdout: str, resume_session_id: Optional[str]) -> OpencodeOutput:
    last_text: Optional[str] = None
    tool_titles: list[str] = []
    session_id = resume_session_id

    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        part = obj.get("part") or {}
        typ = obj.get("type")
        if session_id is None:
            sid = part.get("sessionID") or obj.get("sessionID")
            if isinstance(sid, str) and sid:
                session_id = sid
        if typ == "text":
            text = part.get("text")
            if isinstance(text, str) and text.strip():
                last_text = text
        elif typ == "tool_use":
            title = part.get("part", part).get("title") if isinstance(part, dict) else None
            tool = part.get("tool")
            if tool:
                tool_titles.append(f"{tool}: {title or ''}".strip())

    return OpencodeOutput(
        final_text=(last_text or "").strip(),
        session_id=session_id,
        tool_titles=tool_titles,
    )


def read_opencode_v2_usage(executor: Executor, session_id: str) -> OpencodeUsage:
    # OpenCode 2 creates its database with mode 0600 as the container's user.
    command = """
import json
import sqlite3
import sys

with sqlite3.connect("file:/root/.local/share/opencode/opencode.db?mode=ro", uri=True) as db:
    row = db.execute(
        '''
        WITH RECURSIVE tree AS (
            SELECT * FROM session_v2 WHERE id = ?
            UNION ALL
            SELECT session_v2.* FROM session_v2 JOIN tree ON session_v2.parent_id = tree.id
        )
        SELECT SUM(tokens_input + tokens_cache_write), SUM(tokens_cache_read),
               SUM(tokens_output), SUM(tokens_reasoning)
        FROM tree
        ''',
        (sys.argv[1],),
    ).fetchone()
if row[0] is None:
    raise SystemExit(f"OpenCode session not found: {sys.argv[1]}")
print(json.dumps(row))
"""
    result = executor.run(["python3", "-c", command, session_id])
    if result.exit_code != 0:
        raise RuntimeError(f"OpenCode 2 usage query failed: {result.stderr.strip()}")
    return OpencodeUsage(*json.loads(result.stdout))


class OpencodeProvider(Provider):
    """Run OpenCode headlessly with its model selected by -m provider/model.

    V1 uses --pure to skip external plugins. V2 uses a standalone server for
    native Code Mode. Both read usage from the session store to include child
    sessions.
    """

    name = "opencode"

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
            raise ValueError("opencode provider has no reasoning_effort wiring")
        code_mode = os.environ.get("OCTOBENCH_NATIVE_CODE_MODE") == "1"
        if code_mode:
            previous_usage = (
                read_opencode_v2_usage(executor, resume_session_id)
                if resume_session_id else OpencodeUsage(0, 0, 0, 0)
            )
        cmd = [
            "opencode",
            "--standalone" if code_mode else "--pure",
            "run",
            "--auto",
            "--format",
            "json",
            "-m",
            provider_model,
        ]
        # Multi-turn sequences resume the SAME session, exactly like the other
        # clients: `opencode run -s <id>` continues a prior session. Without it
        # every turn starts from an empty context, which is not a cheaper agent
        # but a different benchmark — measured on rust/tokio, a memoryless
        # opencode held a flat ~15k prefix while resuming clients grew to 70k,
        # and it failed the one turn that depended on earlier work.
        if resume_session_id:
            cmd += ["--session", resume_session_id]
        cmd.append(prompt)

        # DockerExecutor uses `docker exec -i` because other providers receive
        # their prompt on stdin. OpenCode receives its prompt as argv; explicitly
        # close stdin or a tmux-backed campaign leaves the pipe open and
        # `opencode run` waits in its event loop before creating a session.
        call_start_ms = time.time_ns() // 1_000_000
        started_at = time.monotonic()
        if code_mode:
            proc = executor.run(cmd, env_overrides={
                "OPENCODE_FLAGS": "full_codemode",
                "OPENCODE_DISABLE_PROJECT_CONFIG": "1",
            }, input_text="")
        else:
            proc = executor.run(cmd, input_text="")
        call_end_ms = time.time_ns() // 1_000_000
        elapsed_ms = int((time.monotonic() - started_at) * 1000)

        parsed = parse_opencode_output(proc.stdout or "", resume_session_id)
        usage: Optional[OpencodeUsage] = None
        if parsed.session_id is not None:
            if code_mode:
                if proc.exit_code != 124:
                    usage = read_opencode_v2_usage(executor, parsed.session_id) - previous_usage
            else:
                usage = read_opencode_usage(
                    executor.opencode_state_host_path() / "opencode.db",
                    parsed.session_id,
                    call_start_ms,
                    call_end_ms,
                )
        elif proc.exit_code == 0:
            raise RuntimeError("OpenCode run did not report a session id")
        # A run that failed before opening a session has no usage to read; the
        # caller records it as a provider failure with unknown cost.
        return ProviderRunResult(
            stdout=parsed.final_text,
            stderr=(proc.stderr or "").strip(),
            exit_code=proc.exit_code,
            elapsed_ms=elapsed_ms,
            input_tokens=usage.input_tokens if usage else None,
            cached_input_tokens=usage.cached_input_tokens if usage else None,
            output_tokens=usage.output_tokens if usage else None,
            reasoning_tokens=usage.reasoning_tokens if usage else None,
            total_tokens=usage.total_tokens if usage else None,
            session_id=parsed.session_id,
            provider_trace={"tool_calls": parsed.tool_titles},
            raw_output=append_process_timing(
                proc.stdout or "", call_start_ms, call_end_ms
            ),
        )
