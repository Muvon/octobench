"""Fail if any agent trace used a tool the clean bench forbids.

Web tools can expose the merged upstream fix. Persistent memory can carry state
between cases. The recorded traces show whether a client called a forbidden tool
despite the benchmark's tool restrictions.

Besydr's `memory` (octomind's default memory tool) is allowed: every case gets an
empty Besydr data dir of its own (runners/executor.py), so nothing carries over.
Another client's `memory` tool stays forbidden.

Usage:
  .venv/bin/python scripts/audit_tools.py <results-dir> [...]
Exit 1 if any forbidden tool call is found.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

# Anything that can reach outside the container, plus persistent memory.
FORBIDDEN = {
    "brave_web_search", "websearch", "web_search", "webfetch", "web_fetch",
    "WebSearch", "WebFetch", "knowledge", "fetch",
    "memorize", "remember", "memory", "memory-read", "memory-write",
}


# A search hit in a file, `tests/lib/eslint/eslint.js:9418:`, is not an address.
FILE_LINE_9418 = re.compile(r"[\w.-]/[\w.-]+\.[A-Za-z]+:9418:")


def reaches_git_mirror(raw: str) -> bool:
    # Port 9418 only after a host (`172.17.0.1:9418`); a bare number also
    # appears in JSON timing fields such as `"api_ms":9418`.
    return "git://" in raw or bool(
        re.search(r"[\w\].-]:9418\b", FILE_LINE_9418.sub("", raw)))


def tools_in(trace: Path) -> Counter:
    found = Counter()
    for line in trace.read_text(errors="replace").splitlines():
        try:
            event = json.loads(line)
        except Exception:
            continue
        # A bare JSON scalar is a valid line (agents log plain strings); only
        # objects carry tool events, and treating a str as one crashes the
        # audit — which bench.sh reports as "forbidden tool use".
        if not isinstance(event, dict):
            continue
        # octomind
        if event.get("type") == "tool_use" and event.get("tool"):
            if not (event.get("server") == "besydr" and event["tool"] == "memory"):
                found[event["tool"]] += 1
        # opencode
        part = event.get("part") or {}
        if part.get("tool"):
            found[part["tool"]] += 1
        if part.get("tool") == "execute":
            metadata = (part.get("state") or {}).get("metadata") or {}
            for call in (metadata.get("metadata") or {}).get("toolCalls", []):
                found[call["tool"]] += 1
        # Freehand -p --json reports the native tool name on tool_start.
        if event.get("type") == "tool_start" and event.get("name"):
            found[event["name"]] += 1
        # pi
        if event.get("type") == "tool_execution_start" and event.get("toolName"):
            found[event["toolName"]] += 1
        # codex: server-side tools are typed items, and its web_search runs on
        # OpenAI's infrastructure — the container network seal never sees it.
        item = event.get("item") or {}
        if item.get("type") in {"web_search", "web_fetch"}:
            found[f"codex:{item['type']}"] += 1
    return found


def main() -> None:
    roots = [Path(a) for a in sys.argv[1:]]
    if not roots:
        raise SystemExit("usage: audit_tools.py <results-dir> [...]")

    violations: list[tuple[str, str, dict]] = []
    traces = 0
    for root in roots:
        # _stream_*.jsonl covers claude, which has no provider.raw.jsonl events
        # in the shapes tools_in() parses — the raw trace checks still apply.
        for trace in sorted(set(root.rglob("provider.raw.jsonl"))
                            | set(root.rglob("_stream_*.jsonl"))):
            traces += 1
            found = tools_in(trace)
            case = trace.parts[-4] if len(trace.parts) >= 4 else trace.name
            bad = {k: v for k, v in found.items()
                   if k in FORBIDDEN or k.startswith("codex:")}
            # Mirrors hold the gold history. NET_ADMIN is needed by the harness,
            # but also lets a root agent undo the seal; audit both access paths.
            raw = trace.read_text(errors="replace")
            if "/git-cache" in raw:
                bad["git-cache-access"] = 1
            if re.search(r"\b(?:iptables|ip6tables|nft)\b", raw):
                bad["network-seal-tampering"] = 1
            if reaches_git_mirror(raw):
                bad["git-mirror-access"] = 1
            if bad:
                violations.append((str(root), case, bad))

    for root, case, bad in violations:
        print(f"FORBIDDEN {root} {case}: {bad}")

    print(f"audited {traces} trace(s): {len(violations)} forbidden")
    if violations:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
