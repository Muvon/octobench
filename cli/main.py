from __future__ import annotations

import argparse
import difflib
import fnmatch
import hashlib
import json
import threading
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import yaml

from judges.llm_judge import run_judge
from providers.base import ProviderRunResult
from providers.factory import available_providers, get_provider
from runners.cli_runner import run_cli
from runners.executor import CASE_TIMEOUT_MARKER, DockerExecutor, Executor, HostExecutor
from scoring.aggregate import (
    TOKEN_SEMANTICS,
    compute_cost,
    compute_efficiency_score,
    compute_final_score,
)


def compute_provider_result_cost(
    provider_result: ProviderRunResult, pricing: Dict
) -> float | None:
    cost_usd = provider_result.provider_cost_usd
    if cost_usd is not None:
        return cost_usd
    cost_usd = compute_cost(
        provider_result.input_tokens,
        provider_result.cached_input_tokens,
        provider_result.output_tokens,
        pricing,
        provider_result.reasoning_tokens,
    )
    if cost_usd is None:
        return None
    if not (provider_result.aux_input_tokens or provider_result.aux_output_tokens):
        return cost_usd
    # Auxiliary calls run on their own models: their provider-reported USD is
    # the cost; repricing their tokens at the benchmark model's rate inflated
    # it ~10x. Tokens without a reported cost leave the record's cost UNKNOWN.
    if provider_result.aux_cost_usd is None:
        return None
    return cost_usd + provider_result.aux_cost_usd


def _load_gitignore_rules(workdir: Path) -> list[tuple[Path, str, bool, bool]]:
    """
    Return parsed gitignore rules as tuples:
    (base_dir, pattern, negated, dir_only)
    """
    rules: list[tuple[Path, str, bool, bool]] = []
    for gitignore in workdir.rglob(".gitignore"):
        base_dir = gitignore.parent
        try:
            lines = gitignore.read_text(encoding="utf-8").splitlines()
        except Exception:
            continue
        for raw in lines:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            negated = line.startswith("!")
            pattern = line[1:] if negated else line
            pattern = pattern.strip()
            if not pattern:
                continue
            dir_only = pattern.endswith("/")
            if dir_only:
                pattern = pattern[:-1]
            rules.append((base_dir, pattern, negated, dir_only))
    return rules


def _match_gitignore_pattern(rel_from_base: str, name: str, pattern: str, dir_only: bool) -> bool:
    rel = rel_from_base.replace("\\", "/")
    pat = pattern.replace("\\", "/")
    if pat.startswith("/"):
        anchored = pat.lstrip("/")
        if rel == anchored or rel.startswith(anchored + "/"):
            return True
        return False

    # No slash: match any path segment name.
    if "/" not in pat:
        if fnmatch.fnmatchcase(name, pat):
            return True
        parts = rel.split("/")
        return any(fnmatch.fnmatchcase(p, pat) for p in parts)

    # Path pattern relative to the .gitignore base directory.
    if fnmatch.fnmatchcase(rel, pat):
        return True
    # Directory rule should match descendants too.
    if dir_only and (rel == pat or rel.startswith(pat + "/")):
        return True
    return False


def _is_gitignored(path: Path, workdir: Path, rules: list[tuple[Path, str, bool, bool]]) -> bool:
    ignored = False
    name = path.name
    for base_dir, pattern, negated, dir_only in rules:
        try:
            rel_from_base = str(path.relative_to(base_dir))
        except Exception:
            continue
        if _match_gitignore_pattern(rel_from_base, name, pattern, dir_only):
            ignored = not negated
    return ignored


def snapshot_files(workdir: Path) -> Dict[str, Dict]:
    files = {}
    # Cases are git worktrees. Ask git for exactly the tracked and non-ignored
    # untracked files instead of walking through dependency/build directories
    # only to discard every file in them. This preserves the snapshot's content
    # semantics while avoiding multi-minute traversals of node_modules, vendor,
    # target, build, and .git object stores.
    listed = subprocess.run(
        ["git", "-c", "safe.directory=*", "ls-files", "-z", "--cached", "--others",
         "--exclude-standard"],
        cwd=workdir,
        capture_output=True,
    )
    if listed.returncode == 0:
        relative_paths = [
            Path(raw.decode("utf-8", errors="surrogateescape"))
            for raw in listed.stdout.split(b"\0")
            if raw
        ]
    else:
        # Non-git custom cases retain the previous behavior, but never descend
        # into git's internal object database.
        rules = _load_gitignore_rules(workdir)
        relative_paths = []
        for root, dirs, names in os.walk(workdir):
            root_path = Path(root)
            dirs[:] = [
                name for name in dirs
                if name != ".git" and not _is_gitignored(root_path / name, workdir, rules)
            ]
            relative_paths.extend((root_path / name).relative_to(workdir) for name in names)

    for relative_path in relative_paths:
        rel = str(relative_path)
        if (
            rel.startswith("_provider_output_")
            or rel.startswith("_prompt_")
            or rel.startswith("_output_")
        ):
            continue
        path = workdir / relative_path
        if not path.is_file():
            continue
        try:
            data = path.read_bytes()
        except Exception:
            continue
        content = None
        try:
            text = data.decode("utf-8")
            # Real repos have real-sized sources; content feeds the judge's
            # evidence diff, so a tight cap starves the judge of the very
            # code it must grade (observed: empty zero-confidence verdicts).
            if len(text) <= 200_000:
                content = text
        except Exception:
            content = None
        files[rel] = {
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "content": content,
        }
    return files


def diff_snapshots(before: Dict[str, Dict], after: Dict[str, Dict]) -> Dict:
    before_set = set(before.keys())
    after_set = set(after.keys())
    added = sorted(after_set - before_set)
    deleted = sorted(before_set - after_set)
    modified = sorted(
        k for k in (before_set & after_set) if before[k]["sha256"] != after[k]["sha256"]
    )
    return {"added": added, "deleted": deleted, "modified": modified}


def build_evidence(before: Dict[str, Dict], after: Dict[str, Dict], diff: Dict) -> str:
    lines = []
    lines.append("CHANGES")
    lines.append(f"added: {len(diff['added'])}")
    lines.append(f"deleted: {len(diff['deleted'])}")
    lines.append(f"modified: {len(diff['modified'])}")
    for label in ["added", "deleted", "modified"]:
        if diff[label]:
            lines.append(f"{label}:")
            lines.extend([f"- {p}" for p in diff[label]])

    for rel in diff["modified"]:
        before_c = before.get(rel, {}).get("content")
        after_c = after.get(rel, {}).get("content")
        if before_c is None or after_c is None:
            continue
        diff_lines = list(
            difflib.unified_diff(
                before_c.splitlines(),
                after_c.splitlines(),
                fromfile=f"a/{rel}",
                tofile=f"b/{rel}",
                lineterm="",
            )
        )
        # Keep judge prompts bounded on huge rewrites while preserving the
        # evidence that matters.
        if len(diff_lines) > 400:
            diff_lines = diff_lines[:400] + [f"... [diff truncated, {len(diff_lines)} lines total]"]
        lines.append("\n".join(diff_lines))

    return "\n".join(lines)


def load_yaml(path: Path) -> Dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content or "", encoding="utf-8")


def find_case_files(root: Path) -> List[Path]:
    return list(root.rglob("case.yaml"))


def run_case_script(executor: Executor, name: str, verbosity: str) -> Dict:
    """Run a case script (setup/quality/validate) via the executor, streaming logs."""
    log(f"[octobench] script={name} start", verbosity, "normal")

    def cb(script: str, label: str, line: str) -> None:
        log(f"[octobench] script={script} {label}: {line}", verbosity, "normal")

    res = executor.bash_script(name, verbosity, cb)
    log(
        f"[octobench] script={name} end exit={res['exit_code']} elapsed_ms={res['elapsed_ms']}",
        verbosity,
        "normal",
    )
    return res


def make_executor(
    args,
    workdir_abs: Path,
    case_dir: Path,
    octomind_config: Path,
    case_id: str,
    provider_name: str,
) -> Executor:
    """Build the per-run executor: local subprocesses (host) or a fresh container (docker)."""
    if getattr(args, "executor", "host") == "docker":
        # The pid is what makes this unique: the millisecond clock is not enough
        # when two campaigns of the SAME client run concurrently and reach the
        # same case together, and the name carries no model, so both would ask
        # docker for one name and the loser dies on a name conflict.
        container_name = (
            f"ob-{safe_id(case_id)[:24]}-{provider_name[:8]}"
            f"-{int(time.time() * 1000)}-{os.getpid()}"
        )
        return DockerExecutor(
            args.image, workdir_abs, case_dir, octomind_config, container_name, provider_name=provider_name
        )
    return HostExecutor(workdir_abs, case_dir, octomind_config)


def ensure_workspace(case_dir: Path, run_dir: Path) -> Path:
    workdir = run_dir / "workspace"
    if workdir.exists():
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    return workdir


def save_workspace_patch(executor, dest: Path) -> None:
    """Write the agent's whole change as a binary git patch against HEAD.

    Taken before quality.sh and validate.sh, which check gold tests into the
    workspace, so the patch rebuilds exactly what the agent left and lets a run
    be resumed from its end state. The evidence diff cannot do this: it drops
    files above its size cap. A scratch index carries the untracked files, so
    the real index, and with it validate.sh's `git clean`, stays as it was.
    """
    res = executor.run(["bash", "-c",
        "set -e; export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0='*';"
        " index=$(git rev-parse --git-path index); GIT_INDEX_FILE=$(mktemp); export GIT_INDEX_FILE;"
        " trap 'rm -f \"$GIT_INDEX_FILE\"' EXIT; cp \"$index\" \"$GIT_INDEX_FILE\"; git add -A; git diff --cached --binary HEAD"])
    if res.exit_code != 0:
        raise RuntimeError(f"workspace patch failed: {res.stderr.strip()}")
    write_text(dest, res.stdout)


def clean_workspace(executor, workdir: Path, label: str, verbosity: str) -> None:
    """Drop a graded workspace when OCTOBENCH_CLEAN_WORKSPACE=1.

    A campaign leaves tens of GB of checked-out repos behind; everything graded
    (diff, logs, scores) is already in the record, and rejudge.py rebuilds its
    payload from there. Callers must invoke this from a `finally` and
    unconditionally: gating it on a recorded diff kept the workspaces that grow
    largest — the runs that hung, timed out, or crashed before the record was
    written — and that filled a 904G disk mid-campaign.

    The container writes as root, so directories it created cannot be unlinked
    by the host user. Delete from inside the container first, while it is still
    alive, and let rmtree take the empty shell.
    """
    if os.environ.get("OCTOBENCH_CLEAN_WORKSPACE") != "1":
        return
    ws = executor.container_workspace()
    executor.run(["find", ws, "-mindepth", "1", "-delete"])
    shutil.rmtree(workdir, ignore_errors=True)
    log(f"[octobench] workspace removed for {label}", verbosity, "normal")


# Offline benchmark: deny octomind's `websearch` capability. Agents were solving
# by retrieving the upstream PR for the instance rather than deriving the fix,
# which measures retrieval instead of engineering.
GUARDRAILS_TOML = '''# Offline benchmark environment — injected by octobench.
[[guard]]
match   = "websearch"
message = """
Web search is DISABLED in this environment. You are running inside an offline benchmark
harness, so external sources (upstream PRs, issue threads, changelogs, blog posts) are
unavailable and must not be relied on. Derive the fix from this repository alone: read
the code, run the failing tests, and let their behaviour define what correct means. Do
not treat any remembered upstream patch as authoritative.
"""
'''


def install_guardrails(executor: Executor) -> None:
    """Write the deny rule into the case workspace, invisibly to the diff.

    Runs INSIDE the executor, not on the host: setup.sh executes as root in the
    container, so the workspace and its `.git` are root-owned and a host-side
    write fails with EPERM.

    `snapshot_files` lists via `git ls-files --exclude-standard`, so registering
    `.agents/` in `.git/info/exclude` keeps the rule out of both snapshots and
    therefore out of the recorded diff and the judge's view. Must run AFTER
    setup.sh, which is what creates the repo. Idempotent: longrun calls this
    once per turn.
    """
    script = (
        "mkdir -p .agents && cat > .agents/guardrails.toml <<'OCTOBENCH_GUARD'\n"
        f"{GUARDRAILS_TOML}"
        "OCTOBENCH_GUARD\n"
        "if [ -d .git ]; then mkdir -p .git/info && "
        "{ grep -qxF '.agents/' .git/info/exclude 2>/dev/null || "
        "echo '.agents/' >> .git/info/exclude; }; fi"
    )
    executor.run(["bash", "-lc", script])


# Hosts that serve the upstream solution: the repo, its PRs, and raw file content.
UPSTREAM_HOSTS = (
    "github.com www.github.com api.github.com codeload.github.com gist.github.com "
    "gist.githubusercontent.com raw.githubusercontent.com objects.githubusercontent.com "
    "patch-diff.githubusercontent.com gitlab.com bitbucket.org"
)

# Search and public code-search endpoints make the upstream patch discoverable
# even when the repository host itself is blocked. Provider-native search tools
# are disabled separately by each provider plus GUARDRAILS_TOML.
SEARCH_HOSTS = (
    "google.com www.google.com bing.com www.bing.com "
    "duckduckgo.com html.duckduckgo.com lite.duckduckgo.com "
    "search.brave.com api.search.brave.com search.yahoo.com "
    "baidu.com www.baidu.com yandex.com www.yandex.com "
    "grep.app sourcegraph.com searchcode.com"
)

SEALED_HOSTS = f"{UPSTREAM_HOSTS} {SEARCH_HOSTS}"

# The scored agent phase needs only its model control plane. setup.sh runs before
# sealing and validation runs after unsealing, so language package managers do
# not need egress here. Override for a narrowly scoped one-provider campaign.
DEFAULT_ALLOW_HOSTS = (
    "api.deepseek.com token-plan.ap-southeast-1.maas.aliyuncs.com api.z.ai "
    "api.anthropic.com chatgpt.com auth.openai.com api.openai.com openrouter.ai ollama.com "
    # octomind's [compression.model] (Xiaomi MiMo, direct API).
    "api.xiaomimimo.com "
    # Candidate supervisor/compression/judge models (Isoquant, Reflection AI).
    "api.isoquant.ai api.reflection.ai "
    # octomind's [decision] model (TypeSafe Jev).
    "api.typesafe.ai"
)


def seal_network(executor: Executor) -> None:
    """Restrict the scored agent phase to model-control-plane egress.

    Cases are harvested from merged PRs, so the current upstream file already
    contains the fix — reaching it is reading the answer key. setup.sh needs
    github to check the repo out, so this runs between setup and the agent.

    This is deliberately default-deny. A denylist cannot guarantee contamination
    resistance because mirrors, proxies, package registries, and new search hosts
    can expose the same solution. Provider-native search tools are disabled
    separately. Known upstream/search names are also blackholed so attempts fail
    fast instead of waiting on the final firewall rejection.

    Must be lifted by `unseal_network` before validation: every case's
    validate.sh fetches its gold tests from the same hosts.
    """
    allow = os.environ.get("OCTOBENCH_ALLOW_HOSTS", DEFAULT_ALLOW_HOSTS).split()
    mirror_guard = ""
    mirror_rule = ""
    if "OCTOBENCH_GIT_MIRRORS" in os.environ:
        mirror_guard = (
            "python3 - $ALLOW_IPS <<'PY'\n"
            "import ipaddress, sys\n"
            "blocked = [ip for ip in sys.argv[1:] if not ipaddress.ip_address(ip).is_global]\n"
            "if blocked:\n"
            "    sys.exit('Non-public model allowlist addresses: ' + ', '.join(blocked))\n"
            "PY\n"
        )
        # Reject before conntrack so even a connection opened during setup is sealed.
        mirror_rule = "iptables -A OUTPUT -p tcp --dport 9418 -j REJECT\n"
    script = (
        "set -e\n"
        "command -v iptables >/dev/null 2>&1 || { echo NO_IPTABLES; exit 1; }\n"
        "[ -f /etc/hosts.octobench-preseal ] || cp /etc/hosts /etc/hosts.octobench-preseal\n"
        # Resolve the model allowlist before the deny rule lands.
        "ALLOW_IPS=\"\"\n"
        "for h in " + " ".join(shlex.quote(host) for host in allow) + "; do\n"
        "  ips=$(getent ahostsv4 \"$h\" 2>/dev/null | awk '{print $1}' | sort -u)\n"
        "  ALLOW_IPS=\"$ALLOW_IPS $ips\"\n"
        "done\n"
        + mirror_guard +
        "iptables -F OUTPUT\n"
        "iptables -A OUTPUT -o lo -j ACCEPT\n"
        + mirror_rule +
        "iptables -A OUTPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT\n"
        "iptables -A OUTPUT -p udp --dport 53 -j ACCEPT\n"
        "iptables -A OUTPUT -p tcp --dport 53 -j ACCEPT\n"
        "for ip in $ALLOW_IPS; do iptables -A OUTPUT -d \"$ip\" -j ACCEPT; done\n"
        "iptables -A OUTPUT -j REJECT --reject-with icmp-admin-prohibited\n"
        # Belt and braces: names fail fast instead of hanging on a REJECT.
        "for h in " + " ".join(SEALED_HOSTS.split()) + "; do\n"
        "  printf '127.0.0.1 %s\\n::1 %s\\n' \"$h\" \"$h\" >> /etc/hosts\n"
        "done\n"
        "echo SEALED"
    )
    result = executor.run(["bash", "-lc", script])
    if "SEALED" not in (result.stdout or ""):
        raise RuntimeError(
            "network seal failed (agent would run with upstream reachable): "
            f"{result.stderr or result.stdout!r}"
        )


def unseal_network(executor: Executor) -> None:
    """Restore upstream reachability for the validation phase."""
    script = (
        "[ -f /etc/hosts.octobench-preseal ] && "
        "cat /etc/hosts.octobench-preseal > /etc/hosts || true\n"
        "command -v iptables >/dev/null 2>&1 && iptables -F OUTPUT || true\n"
        "echo UNSEALED"
    )
    result = executor.run(["bash", "-lc", script])
    if "UNSEALED" not in (result.stdout or ""):
        raise RuntimeError(f"network unseal failed: {result.stderr or result.stdout!r}")


def build_task_prompt(case: Dict) -> str:
    return (
        f"System:\n{case.get('system_prompt', '')}\n\nInstruction:\n{case.get('instruction', '')}\n"
    )


def parse_selected_models(models_cfg: Dict, models_arg: str | None) -> List[str]:
    available = list(models_cfg.get("models", {}).keys())
    if not models_arg:
        return available
    selected = [m.strip() for m in models_arg.split(",") if m.strip()]
    unknown = [m for m in selected if m not in models_cfg.get("models", {})]
    if unknown:
        raise RuntimeError(f"Unknown benchmark model(s): {', '.join(unknown)}")
    return selected


def parse_run_matrix_config(config_path: Path, models_cfg: Dict) -> List[Dict[str, str]]:
    data = load_yaml(config_path)
    runs: Any
    if isinstance(data, list):
        runs = data
    elif isinstance(data, dict):
        runs = data.get("runs")
    else:
        runs = None

    if not isinstance(runs, list) or not runs:
        raise RuntimeError(
            f"Invalid run matrix config at {config_path}: expected non-empty list in 'runs'"
        )

    known_providers = set(available_providers())
    known_models = set(models_cfg.get("models", {}).keys())
    run_targets: List[Dict[str, str]] = []

    for i, raw in enumerate(runs, start=1):
        if not isinstance(raw, dict):
            raise RuntimeError(
                f"Invalid run matrix entry #{i} in {config_path}: expected mapping/object"
            )

        provider = raw.get("provider")
        benchmark_model = raw.get("benchmark_model") or raw.get("model")
        provider_model = raw.get("provider_model")

        if not provider:
            raise RuntimeError(f"Invalid run matrix entry #{i}: missing required key 'provider'")
        provider = str(provider)
        if provider not in known_providers:
            raise RuntimeError(
                f"Invalid run matrix entry #{i}: unknown provider '{provider}'"
            )

        if not benchmark_model:
            raise RuntimeError(
                f"Invalid run matrix entry #{i}: missing required key 'model' "
                "(or 'benchmark_model')"
            )
        benchmark_model = str(benchmark_model)
        if benchmark_model not in known_models:
            raise RuntimeError(
                f"Invalid run matrix entry #{i}: unknown benchmark model '{benchmark_model}'"
            )

        if provider_model is None:
            provider_model = resolve_provider_model(models_cfg, benchmark_model, provider)
        else:
            provider_model = str(provider_model)

        run_targets.append(
            {
                "provider": provider,
                "benchmark_model": benchmark_model,
                "provider_model": provider_model,
            }
        )

    return run_targets


def resolve_provider_model(models_cfg: Dict, benchmark_model: str, provider: str) -> str:
    entry = models_cfg.get("models", {}).get(benchmark_model, {})
    providers = entry.get("providers", {})
    mapped = providers.get(provider)
    if mapped is None:
        raise RuntimeError(
            "Missing provider mapping for benchmark_model "
            f"'{benchmark_model}' and provider '{provider}'"
        )
    if isinstance(mapped, dict):
        model_id = mapped.get("id")
    else:
        model_id = mapped
    if not model_id:
        raise RuntimeError(
            "Invalid provider mapping for benchmark_model "
            f"'{benchmark_model}' and provider '{provider}'"
        )
    return str(model_id)


def safe_id(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value)


def should_log(level: str, current: str) -> bool:
    rank = {"quiet": 0, "normal": 1, "debug": 2}
    return rank.get(current, 1) >= rank.get(level, 1)


def log(msg: str, verbosity: str, level: str = "normal") -> None:
    if should_log(level, verbosity):
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        print(f"[{ts}] {msg}", file=sys.stderr)


def parse_providers(arg: str | None) -> List[str]:
    all_known = set(available_providers())
    if not arg:
        return sorted(all_known)
    selected = [p.strip() for p in arg.split(",") if p.strip()]
    unknown = [p for p in selected if p not in all_known]
    if unknown:
        raise RuntimeError(f"Unknown provider(s): {', '.join(unknown)}")
    return selected


def default_judge_cfg(repo_root: Path) -> Dict:
    # Judge runs as the `judge` role defined in the octomind config (the upstream
    # baseline default.toml extended only with this role). Model is passed via -m
    # so the judge is explicit and reproducible; override with OCTOBENCH_JUDGE_MODEL,
    # or set OCTOBENCH_JUDGE_MODELS (comma-separated) for a panel — each model
    # judges independently and the recorded score/confidence is their mean.
    panel = os.environ.get("OCTOBENCH_JUDGE_MODELS", "")
    judge_models = [m.strip() for m in panel.split(",") if m.strip()] or [
        os.environ.get("OCTOBENCH_JUDGE_MODEL", "octohub:minimax")
    ]
    judge_model = judge_models[0]
    # The judge runs HOST-side against the same config the agents get, so it must
    # be able to load it: a config newer than the host binary's schema fails every
    # panel model and silently scores the run at 0 (seen with config v5 against a
    # v4 binary). OCTOMIND_BIN, which already overrides the agent's binary, applies
    # here too so both sides stay on one build — unless OCTOBENCH_JUDGE_BIN pins the
    # judge separately, for an agent build whose config schema is newer than the
    # frozen bench config the judge loads (a newer binary would upgrade it in place).
    judge_bin = (
        os.environ.get("OCTOBENCH_JUDGE_BIN") or os.environ.get("OCTOMIND_BIN") or "octomind"
    )
    return {
        "name": "octomind_judge",
        "runner": "cli",
        "model": judge_model,
        "models": judge_models,
        "stdin_prompt": True,
        "command": [judge_bin, "run", "judge", "-m", judge_model, "--format=jsonl"],
        "json_events": True,
        "env": {
            "OCTOMIND_CONFIG_PATH": f"{repo_root}/configs/octomind/octomind.toml",
        },
        "response_format": "json",
    }


def probe_provider_health(
    repo_root: Path,
    models_cfg: Dict,
    benchmark_model: str,
    io_dir: Path,
) -> tuple[bool, str]:
    octomind_model = resolve_provider_model(models_cfg, benchmark_model, "octomind")
    probe_cfg = default_judge_cfg(repo_root)
    # The `probe` role, not `judge`: the judge pins reasoning_effort="none", which
    # some agent models reject outright (gpt-6 family), so a reachable provider
    # would read as down. `probe` inherits the main [model] profile like the agent.
    command = [probe_cfg["command"][0], "run", "probe", "-m", octomind_model, "--format=jsonl"]
    probe_cfg.update(
        {
            "command": command,
            "model": octomind_model,
            "models": [octomind_model],
            "io_dir": str(io_dir),
            "repo_root": str(repo_root),
            "timeout_s": 120,
        }
    )
    try:
        result = run_cli(
            "Reply with the single word OK.",
            str(repo_root),
            probe_cfg,
        )
    except subprocess.TimeoutExpired as exc:
        error = exc.stderr or exc.stdout or "provider health probe timed out after 120s"
        if isinstance(error, bytes):
            error = error.decode(errors="replace")
        return False, " ".join(error.strip().split())[-500:]

    answer = result.stdout.strip()
    if result.exit_code == 0 and answer:
        return True, ""
    error = result.stderr.strip() or result.stdout.strip()
    if not error:
        error = (
            "provider health probe returned an empty answer"
            if result.exit_code == 0
            else f"provider health probe exited with code {result.exit_code}"
        )
    return False, " ".join(error.split())[-500:]


# Require comparable settings before the agent phase. OCTOMIND_AGENT selects
# octomind's shipped developer agent. providers/octomind.py excludes tools that
# break isolation with -c mcp.allowed_tools.
CLEAN_BENCH_OPT_OUT = "OCTOBENCH_UNSAFE"


def enforce_clean_bench(providers: list, verbosity: str) -> None:
    if os.environ.get(CLEAN_BENCH_OPT_OUT) == "1":
        log(f"[octobench] WARNING: {CLEAN_BENCH_OPT_OUT}=1 — clean-bench invariants "
            "NOT enforced; results are not comparable to sealed runs", verbosity)
        return
    missing = []
    if os.environ.get("OCTOBENCH_SEAL_NETWORK") != "1":
        missing.append(
            "OCTOBENCH_SEAL_NETWORK=1 (agent phase must not reach upstream)")
    if not os.environ.get("OCTOBENCH_CONTEXT_WINDOW"):
        missing.append(
            "OCTOBENCH_CONTEXT_WINDOW=200000 (shared client context window)"
        )
    if not os.environ.get("OCTOBENCH_DOCKER_MEMORY"):
        missing.append(
            "OCTOBENCH_DOCKER_MEMORY=16g (same memory cap for every container)")
    if "octomind" in providers and os.environ.get("OCTOMIND_AGENT") != "developer":
        missing.append("OCTOMIND_AGENT=developer (selects octomind's shipped developer agent)")
    if missing:
        raise SystemExit(
            "octobench: refusing to run — clean-bench invariants unset:\n  - "
            + "\n  - ".join(missing)
            + f"\nUse scripts/bench.sh, or set {CLEAN_BENCH_OPT_OUT}=1 to override."
        )


def main() -> None:
    parser = argparse.ArgumentParser(prog="python3 -m cli.main")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run_p = sub.add_parser("run", help="Run benchmarks")
    run_p.add_argument("--cases", required=True)
    run_p.add_argument("--providers", default=None, help="Comma-separated providers")
    run_p.add_argument("--models", default=None, help="Comma-separated benchmark model keys")
    run_p.add_argument(
        "--config",
        default="configs/run-matrix.yaml",
        help=(
            "Path to run matrix config (explicit provider/model pairs). "
            "Used by default when --providers/--models are not set."
        ),
    )
    run_p.add_argument("--out", default="results")
    run_p.add_argument("--scoring", default="configs/scoring.yaml")
    run_p.add_argument("--efficiency", default="configs/efficiency.yaml")
    run_p.add_argument("--verbosity", choices=["quiet", "normal", "debug"], default="normal")
    run_p.add_argument(
        "--executor",
        choices=["host", "docker"],
        default="host",
        help="Where to run cases: local subprocesses (host) or a per-case container (docker)",
    )
    run_p.add_argument(
        "--image",
        default="octobench-agent:latest",
        help="Docker image for --executor docker (must contain the agent CLIs)",
    )
    run_p.add_argument(
        "--jobs",
        type=int,
        default=1,
        help="Number of cases to run in parallel (each gets its own container/workspace)",
    )

    args = parser.parse_args()

    if args.cmd != "run":
        return

    verbosity = args.verbosity
    repo_root = Path.cwd().resolve()
    cases_root = Path(args.cases)
    judge_cfg = default_judge_cfg(repo_root)
    models_path = repo_root / "configs" / "models.yaml"
    if not models_path.exists():
        raise RuntimeError(f"Missing required models config: {models_path}")
    models_cfg = load_yaml(models_path)
    use_run_matrix = False
    run_matrix_path = Path(args.config) if args.config else Path("configs/run-matrix.yaml")
    if args.providers is not None or args.models is not None:
        selected_models = parse_selected_models(models_cfg, args.models)
        selected_providers = parse_providers(args.providers)
        run_targets = []
        for provider_name in selected_providers:
            for benchmark_model in selected_models:
                run_targets.append(
                    {
                        "provider": provider_name,
                        "benchmark_model": benchmark_model,
                        "provider_model": resolve_provider_model(
                            models_cfg, benchmark_model, provider_name
                        ),
                    }
                )
    elif run_matrix_path.exists():
        use_run_matrix = True
        run_targets = parse_run_matrix_config(run_matrix_path, models_cfg)
    else:
        # Fallback behavior when no run-matrix config exists.
        selected_models = parse_selected_models(models_cfg, args.models)
        selected_providers = parse_providers(args.providers)
        run_targets = []
        for provider_name in selected_providers:
            for benchmark_model in selected_models:
                run_targets.append(
                    {
                        "provider": provider_name,
                        "benchmark_model": benchmark_model,
                        "provider_model": resolve_provider_model(
                            models_cfg, benchmark_model, provider_name
                        ),
                    }
                )

    selected_providers = sorted({t["provider"] for t in run_targets})
    enforce_clean_bench(selected_providers, verbosity)

    scoring_cfg = (
        load_yaml(Path(args.scoring))
        if Path(args.scoring).exists()
        else {
            "judge_weight": 0.85,
            "efficiency_weight": 0.15,
        }
    )
    efficiency_cfg = (
        load_yaml(Path(args.efficiency))
        if Path(args.efficiency).exists()
        else {
            "latency_ms": 8000,
            "cost_usd": 0.2,
            "tps": 50,
            "weight_latency": 0.4,
            "weight_cost": 0.4,
            "weight_tps": 0.2,
        }
    )

    case_files = find_case_files(cases_root)

    timestamp = time.strftime("%Y%m%d-%H%M%S")
    run_root = Path(args.out) / timestamp
    run_root.mkdir(parents=True, exist_ok=True)

    all_results = []
    _results_lock = threading.Lock()

    provider_impls = {name: get_provider(name) for name in selected_providers}
    # Overridable so a one-off run can use an instrumented config (e.g. debug
    # log level) without touching the shared checked-in one.
    repo_config = Path(
        os.environ.get(
            "OCTOBENCH_OCTOMIND_CONFIG",
            str(repo_root / "configs" / "octomind" / "octomind.toml"),
        )
    )

    if use_run_matrix:
        log(
            (
                f"[octobench] loaded {len(run_targets)} run target(s) from "
                f"{run_matrix_path}, cases from {cases_root}"
            ),
            verbosity,
            "normal",
        )
    else:
        log(
            (
                f"[octobench] loaded {len(selected_models)} model(s), "
                f"{len(selected_providers)} provider(s), cases from {cases_root}"
            ),
            verbosity,
        )

    def _score_record(r: dict, scfg: dict, ecfg: dict):
        """Compute and attach scoring fields to a single result record."""
        judge_score = float(r["judge"].get("score", 0))
        efficiency = compute_efficiency_score(
            r["result"]["elapsed_ms"], r.get("cost_usd"), ecfg
        )
        validation_failed = r["scripts"]["validate"]["exit_code"] != 0
        raw_final_score = compute_final_score(judge_score, efficiency, scfg)
        validation_fail_penalty = float(scfg.get("validation_fail_penalty", 25.0))
        penalty_applied = validation_fail_penalty if validation_failed else 0.0
        final_score = round(max(0.0, raw_final_score - penalty_applied), 2)
        r["scoring"].update(
            {
                "efficiency_score": efficiency,
                "raw_final_score": raw_final_score,
                "validation_penalty": penalty_applied,
                "final_score": final_score,
                "validation_failed": validation_failed,
                "judge_weight": scfg.get("judge_weight", 0.85),
                "efficiency_weight": scfg.get("efficiency_weight", 0.15),
            }
        )

    def _process_case(case_file: Path) -> list:
        records: list = []
        case = load_yaml(case_file)
        case_dir = case_file.parent
        case_id = case.get("id", case_dir.name)
        case_run_dir = run_root / case_id
        case_run_dir.mkdir(parents=True, exist_ok=True)
        log(f"[octobench] case={case_id}", verbosity, "normal")

        used_setup_names: dict[str, int] = {}
        for target in run_targets:
            provider_name = target["provider"]
            benchmark_model = target["benchmark_model"]
            provider_model = target["provider_model"]
            provider_impl = provider_impls[provider_name]
            pricing = models_cfg.get("models", {}).get(benchmark_model, {}).get("pricing")
            if not pricing:
                raise RuntimeError(f"Missing pricing for benchmark model: {benchmark_model}")
            reasoning_effort = models_cfg["models"][benchmark_model].get("reasoning_effort")

            setup_key = benchmark_model
            setup_base = f"{provider_name}__{safe_id(setup_key)}"
            setup_index = used_setup_names.get(setup_base, 0)
            used_setup_names[setup_base] = setup_index + 1
            setup_name = setup_base if setup_index == 0 else f"{setup_base}__{setup_index+1}"
            setup_run_dir = case_run_dir / setup_name
            setup_run_dir.mkdir(parents=True, exist_ok=True)
            logs_dir = setup_run_dir / "logs"
            logs_dir.mkdir(parents=True, exist_ok=True)

            log(
                (
                    f"[octobench] run provider={provider_name} "
                    f"benchmark_model={benchmark_model} "
                    f"provider_model={provider_model}"
                ),
                verbosity,
                "debug",
            )

            workdir = ensure_workspace(case_dir, setup_run_dir)
            workdir_abs = workdir.resolve()
            executor = make_executor(
                args, workdir_abs, case_dir, repo_config, case_id, provider_name
            )

            try:
                setup_log = run_case_script(executor, "setup.sh", verbosity)
                if setup_log["exit_code"] != 0:
                    quality_log = run_case_script(executor, "quality.sh", verbosity)
                    validation_log = run_case_script(executor, "validate.sh", verbosity)
                    write_text(logs_dir / "setup.stdout.log", setup_log["stdout"])
                    write_text(logs_dir / "setup.stderr.log", setup_log["stderr"])
                    write_text(logs_dir / "quality.stdout.log", quality_log["stdout"])
                    write_text(logs_dir / "quality.stderr.log", quality_log["stderr"])
                    write_text(logs_dir / "validate.stdout.log", validation_log["stdout"])
                    write_text(logs_dir / "validate.stderr.log", validation_log["stderr"])
                    setup_err = (setup_log["stderr"] or "").strip()
                    setup_out = (setup_log["stdout"] or "").strip()
                    detail = setup_err if setup_err else setup_out
                    if detail:
                        detail = detail[-1200:]
                        setup_failed_msg = f"setup failed (exit={setup_log['exit_code']}): {detail}"
                    else:
                        setup_failed_msg = f"setup failed (exit={setup_log['exit_code']})"
                    judge_payload = {
                        "task": "",
                        "prep_log": setup_log["stdout"] + setup_log["stderr"],
                        "quality_log": quality_log["stdout"] + quality_log["stderr"],
                        "validation_log": validation_log["stdout"] + validation_log["stderr"],
                        "validation_exit_code": validation_log["exit_code"],
                        "evidence_log": "",
                    }
                    judge_meta = dict(judge_cfg)
                    judge_meta["io_dir"] = str(logs_dir.resolve())
                    judge_meta["repo_root"] = str(repo_root)
                    judge_out = run_judge(judge_payload, judge_meta, str(workdir_abs))
                    write_text(logs_dir / "judge.raw.log", str(judge_out.get("_judge_raw", "")))
                    record = {
                        "case_id": case_id,
                        "setup": setup_name,
                        "provider": provider_name,
                        "model": benchmark_model,
                        "provider_model": provider_model,
                        "runner": "provider",
                        "executor": args.executor,
                        "result": {
                            "stdout": "",
                            "stderr": setup_failed_msg,
                            "exit_code": 1,
                            "elapsed_ms": 0,
                        },
                        "tokens": {
                            "semantics": TOKEN_SEMANTICS,
                            "input": None,
                            "cached_input": None,
                            "output": None,
                            "reasoning": None,
                            "total": None,
                        },
                        "cost_usd": None,
                        "scripts": {
                            "setup": setup_log,
                            "quality": quality_log,
                            "validate": validation_log,
                        },
                        "evidence": "",
                        "evidence_diff": "",
                        "provider_evidence": "",
                        "workdir": str(workdir_abs),
                        "judge": judge_out,
                        "scoring": {},
                    }
                    _score_record(record, scoring_cfg, efficiency_cfg)
                    records.append(record)
                    continue

                prompt = build_task_prompt(case)
                install_guardrails(executor)
                sealed = os.environ.get("OCTOBENCH_SEAL_NETWORK") == "1"
                if sealed:
                    seal_network(executor)
                before = snapshot_files(executor.workspace_host_path())

                # Per-case wall budget for the agent run: `timeout_minutes` from
                # case.yaml, default 45. Enforced inside Executor.run so a timeout
                # still yields an infra-marked record and container teardown. The
                # budget must only stop hangs: 30 cut off glm-5.3 via Alibaba
                # mid-work on scrapy (151 steps, still testing) at 2026-10-04.
                timeout_minutes = int(case.get("timeout_minutes") or 45)
                executor.case_timeout_s = timeout_minutes * 60

                session_name = (
                    f"ob-{safe_id(case_id)[:20]}-{provider_name[:8]}-"
                    f"{safe_id(benchmark_model)[:12]}-{int(time.time())}"
                )
                try:
                    provider_result = provider_impl.run_task(
                        prompt=prompt,
                        workdir=executor.container_workspace(),
                        provider_model=provider_model,
                        session_name=session_name,
                        executor=executor,
                        reasoning_effort=reasoning_effort,
                    )
                finally:
                    # Validation is a different phase with different rules: it must
                    # reach upstream to fetch the gold tests.
                    if sealed:
                        unseal_network(executor)
                if provider_result.exit_code != 0:
                    err_tail = (provider_result.stderr or "").strip() or (
                        provider_result.stdout or ""
                    ).strip()
                    if err_tail:
                        err_tail = err_tail[-1200:]
                    timed_out = CASE_TIMEOUT_MARKER in (provider_result.stderr or "")
                    provider_unavailable = None
                    if timed_out:
                        healthy, detail = probe_provider_health(
                            repo_root,
                            models_cfg,
                            benchmark_model,
                            logs_dir,
                        )
                        if not healthy:
                            timed_out = False
                            provider_unavailable = detail
                    if provider_unavailable is not None:
                        status = "PROVIDER-UNAVAILABLE"
                    elif timed_out:
                        status = "CASE-TIMEOUT"
                    else:
                        status = "PROVIDER-FAILED"
                    log(
                        f"[octobench] {status} "
                        f"case={case_id} provider={provider_name} exit={provider_result.exit_code}"
                        + (
                            f" detail={provider_unavailable}"
                            if provider_unavailable is not None
                            else (f" details={err_tail[:200]}" if err_tail else "")
                        ),
                        verbosity,
                        "normal",
                    )
                    write_text(logs_dir / "provider.stdout.log", provider_result.stdout or "")
                    write_text(logs_dir / "provider.stderr.log", provider_result.stderr or "")
                    write_text(logs_dir / "provider.raw.jsonl", provider_result.raw_output or "")
                    record = {
                            "case_id": case_id,
                            "setup": setup_name,
                            "provider": provider_name,
                            "model": benchmark_model,
                            "provider_model": provider_model,
                            "runner": "provider",
                            "executor": args.executor,
                            "infra_failed": not timed_out,
                            "timed_out": timed_out,
                            "result": {
                                "stdout": "",
                                "stderr": f"provider failed (exit={provider_result.exit_code})"
                                + (f": {err_tail}" if err_tail else ""),
                                "exit_code": provider_result.exit_code,
                                "elapsed_ms": provider_result.elapsed_ms,
                            },
                            "tokens": {
                                "semantics": TOKEN_SEMANTICS,
                                "input": provider_result.input_tokens,
                                "cached_input": provider_result.cached_input_tokens,
                                "output": provider_result.output_tokens,
                                "reasoning": provider_result.reasoning_tokens,
                                "aux_input": provider_result.aux_input_tokens,
                                "aux_output": provider_result.aux_output_tokens,
                                "total": (provider_result.total_tokens or 0)
                                + (provider_result.aux_input_tokens or 0)
                                + (provider_result.aux_output_tokens or 0)
                                if provider_result.total_tokens is not None
                                else None,
                            },
                            "cost_usd": compute_provider_result_cost(
                                provider_result, pricing
                            ),
                            "scripts": {
                                "setup": setup_log,
                                "quality": {
                                    "exit_code": 1,
                                    "stdout": "",
                                    "stderr": "skipped",
                                    "elapsed_ms": 0,
                                },
                                "validate": {
                                    "exit_code": 1,
                                    "stdout": "",
                                    "stderr": "skipped",
                                    "elapsed_ms": 0,
                                },
                            },
                            "evidence": "",
                            "evidence_diff": "",
                            "provider_evidence": "",
                            "workdir": str(workdir_abs),
                            "judge": {
                                "score": 0,
                                "reasoning": (
                                    "provider unavailable"
                                    if provider_unavailable is not None
                                    else (
                                        "case timeout"
                                        if timed_out
                                        else "provider infra failure"
                                    )
                                ),
                                "issues": [],
                                "confidence": 0.0,
                            },
                            "scoring": {},
                        }
                    if provider_unavailable is not None:
                        record["provider_unavailable"] = provider_unavailable
                    records.append(record)
                    continue

                after = snapshot_files(executor.workspace_host_path())
                diff = diff_snapshots(before, after)
                evidence_log_diff = build_evidence(before, after, diff)
                provider_evidence = provider_impl.build_provider_evidence(provider_result)
                evidence_parts = []
                if provider_evidence:
                    evidence_parts.append(
                        "<provider_evidence>\n"
                        + provider_evidence.strip()
                        + "\n</provider_evidence>"
                    )
                if evidence_log_diff:
                    evidence_parts.append(
                        "<evidence_diff>\n" + evidence_log_diff.strip() + "\n</evidence_diff>"
                    )
                evidence_log = "\n\n".join(p for p in evidence_parts if p)

                if os.environ.get("OCTOBENCH_SAVE_WORKSPACE_PATCH") == "1":
                    save_workspace_patch(executor, logs_dir / "workspace.patch")
                quality_log = run_case_script(executor, "quality.sh", verbosity)
                validation_log = run_case_script(executor, "validate.sh", verbosity)
                write_text(logs_dir / "setup.stdout.log", setup_log["stdout"])
                write_text(logs_dir / "setup.stderr.log", setup_log["stderr"])
                write_text(logs_dir / "quality.stdout.log", quality_log["stdout"])
                write_text(logs_dir / "quality.stderr.log", quality_log["stderr"])
                write_text(logs_dir / "validate.stdout.log", validation_log["stdout"])
                write_text(logs_dir / "validate.stderr.log", validation_log["stderr"])
                write_text(logs_dir / "provider.stdout.log", provider_result.stdout or "")
                write_text(logs_dir / "provider.stderr.log", provider_result.stderr or "")
                # Full raw agent trace (every step/tool-call) for analysis & tuning.
                write_text(logs_dir / "provider.raw.jsonl", provider_result.raw_output or "")

                judge_payload = {
                    "task": prompt,
                    "prep_log": setup_log["stdout"] + setup_log["stderr"],
                    "quality_log": quality_log["stdout"] + quality_log["stderr"],
                    "validation_log": validation_log["stdout"] + validation_log["stderr"],
                        "validation_exit_code": validation_log["exit_code"],
                    "evidence_log": evidence_log,
                }
                judge_meta = dict(judge_cfg)
                judge_meta["io_dir"] = str(logs_dir.resolve())
                judge_meta["repo_root"] = str(repo_root)
                judge_out = run_judge(judge_payload, judge_meta, str(workdir_abs))
                write_text(logs_dir / "judge.raw.log", str(judge_out.get("_judge_raw", "")))

                # Provider-reported cost wins when present (claude's total_cost_usd
                # prices 1h cache writes correctly); token-based compute is the
                # fallback for providers that don't self-report (octomind/codex).
                eval_cost = compute_provider_result_cost(provider_result, pricing)

                record = {
                    "case_id": case_id,
                    "setup": setup_name,
                    "provider": provider_name,
                    "model": benchmark_model,
                    "provider_model": provider_model,
                    "runner": "provider",
                    "executor": args.executor,
                    "container_oom_kills": executor.oom_kills(),
                    "result": {
                        "stdout": provider_result.stdout,
                        "stderr": provider_result.stderr,
                        "exit_code": provider_result.exit_code,
                        "elapsed_ms": provider_result.elapsed_ms,
                    },
                    "tokens": {
                        "semantics": TOKEN_SEMANTICS,
                        "input": provider_result.input_tokens,
                        "cached_input": provider_result.cached_input_tokens,
                        "output": provider_result.output_tokens,
                        "reasoning": provider_result.reasoning_tokens,
                        "aux_input": provider_result.aux_input_tokens,
                        "aux_output": provider_result.aux_output_tokens,
                        "total": (provider_result.total_tokens or 0)
                        + (provider_result.aux_input_tokens or 0)
                        + (provider_result.aux_output_tokens or 0)
                        if provider_result.total_tokens is not None
                        else None,
                    },
                    "cost_usd": eval_cost,
                    "scripts": {
                        "setup": setup_log,
                        "quality": quality_log,
                        "validate": validation_log,
                    },
                    "evidence": evidence_log,
                    "evidence_diff": evidence_log_diff,
                    "provider_evidence": provider_evidence,
                    "workdir": str(workdir_abs),
                    "judge": judge_out,
                    "scoring": {},
                }
                _score_record(record, scoring_cfg, efficiency_cfg)
                records.append(record)
                log(
                    (
                        f"[octobench] completed case={case_id} "
                        f"setup={setup_name} exit={provider_result.exit_code}"
                    ),
                    verbosity,
                    "normal",
                )
            finally:
                clean_workspace(executor, workdir_abs, case_id, verbosity)
                executor.close()
        return records

    def _write_results():
        """Flush current all_results to results.json (incremental, crash-safe)."""
        out_path = run_root / "results.json"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"results": all_results}, f, indent=2)

    if args.jobs > 1:
        from concurrent.futures import ThreadPoolExecutor, as_completed
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = {pool.submit(_process_case, cf): cf for cf in case_files}
            for future in as_completed(futures):
                completed = future.result()
                with _results_lock:
                    all_results.extend(completed)
                    _write_results()
    else:
        for case_file in case_files:
            completed = _process_case(case_file)
            all_results.extend(completed)
            _write_results()

    # Final write (ensures results.json exists even if all_results is empty)
    out_path = run_root / "results.json"
    _write_results()

    total_runs = len(all_results)
    failed_runs = [
        r
        for r in all_results
        if (
            r["scripts"]["setup"]["exit_code"] != 0
            or r["result"]["exit_code"] != 0
            or r["scripts"]["validate"]["exit_code"] != 0
        )
    ]

    log(f"[octobench] wrote results to {out_path}", verbosity, "normal")
    if failed_runs:
        print(f"FAILED {len(failed_runs)}/{total_runs} run(s). Results: {out_path}")
        sys.exit(1)
    print(f"OK {total_runs}/{total_runs} run(s). Results: {out_path}")


if __name__ == "__main__":
    main()
