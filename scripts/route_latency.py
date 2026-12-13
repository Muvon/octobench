#!/usr/bin/env python3
"""Per-request latency of octomind's ChatGPT route against codex's route, for one model.

Each sample is one cold request: a fresh bench container (the bench's own image, mounts,
login and config), a fresh client process, and a prompt asking for the single word OK,
preceded by 0, ~20K, ~40K or ~80K tokens of padding text. Every round runs each
(client, size) pair once, in a new random order, so both routes see the same load.

Octomind's time is its main API time (octolib's whole chat_completion call, from the
session's turn accounting); codex's is its rollout's task start to its first token count;
freehand's (opt-in via --with-freehand) is its trace's first request to its first response,
read from the container's trace tmpfs before it is torn down. --with-freehand compares
octomind's route against freehand's (for models without a codex mapping); the default run
compares octomind against codex. Runs that made more or fewer
than one model request stay in the samples but are left out of the ratios. The summary
gives, per size, the median of the per-round ratios (octomind / codex by default,
octomind / freehand with --with-freehand) with a bootstrap 95% CI; a gap counts only when
the CI excludes 1.0.

Run on the bench box from the repo root:
  .venv/bin/python scripts/route_latency.py run --image octobench-agent:gold33 \
      --model gpt-6.2-sol --pad-file <text file> --rounds 15 --out /tmp/route-latency
  .venv/bin/python scripts/route_latency.py summary /tmp/route-latency/samples.tsv
"""
import argparse
import csv
import json
import math
import os
import random
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from providers.factory import get_provider  # noqa: E402
from providers.freehand import SID  # noqa: E402
from runners.executor import DockerExecutor  # noqa: E402

CLIENTS = ("octomind", "codex")
SIZES = (0, 20_000, 40_000, 80_000)
CHARS_PER_TOKEN = 4
PROMPT = "Reply with the single word OK and nothing else."
OCTOMIND_CONFIG = REPO / "configs" / "octomind" / "octomind.toml"
# The values scripts/bench.sh exports for every bench run; the providers read them.
BENCH_ENV = {
    "OCTOBENCH_CONTEXT_WINDOW": "300000",
    "OCTOBENCH_DOCKER_MEMORY": "24g",
    "OCTOMIND_AGENT": "developer",
    "CODEX_PROFILES_DIR": str(REPO / "configs" / "codex"),
}
BOOTSTRAP_RESAMPLES = 5000
BOOTSTRAP_SEED = 7
FIELDS = ("round", "client", "size", "ms", "input_tokens", "requests", "status")


def json_lines(text):
    for line in text.splitlines():
        if line.startswith("{"):
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def iso_seconds(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()


def octomind_sample(run_dir, result):
    cost = [r for r in json_lines(result.raw_output) if r.get("type") == "cost"][-1]
    ms = cost["supervisor_accounting"]["turn_time"]["main_api_time_ms"]
    activity = (run_dir / "state" / "besydr" / "activity.jsonl").read_text()
    requests = sum(1 for e in json_lines(activity) if e.get("event") == "request.before")
    return ms, (result.input_tokens or 0) + (result.cached_input_tokens or 0), requests


def codex_sample(run_dir, _result):
    (rollout,) = (run_dir / "state" / "codex").glob("**/rollout-*.jsonl")
    records = list(json_lines(rollout.read_text()))
    kind = lambda r: r.get("payload", {}).get("type")  # noqa: E731
    started = next(iso_seconds(r["timestamp"]) for r in records if kind(r) == "task_started")
    counts = [r for r in records if kind(r) == "token_count" and r["payload"].get("info")]
    ms = round((iso_seconds(counts[0]["timestamp"]) - started) * 1000)
    return ms, counts[0]["payload"]["info"]["last_token_usage"]["input_tokens"], len(counts)


SAMPLERS = {"octomind": octomind_sample, "codex": codex_sample}

# Freehand's per-request trace lives on a container tmpfs ($FREEHAND_HOME/trace/<sid>),
# so the timing metadata must be read inside the executor before it closes. Only the
# kind/ts/ok/n fields leave the container; no prompt or response content.
FREEHAND_TRACE_SCRIPT = """import json,sys
from pathlib import Path
trace = Path(sys.argv[1])
out = []
for line in trace.read_text().splitlines():
    if line.strip():
        e = json.loads(line)
        out.append({k: e[k] for k in ("kind", "ts", "ok", "n") if k in e})
print(json.dumps(out))
"""


def freehand_sample(executor, result):
    sid = result.session_id
    if not sid or not SID.fullmatch(sid):
        raise ValueError("Freehand session id missing or invalid")
    r = executor.run(["python3", "-c", FREEHAND_TRACE_SCRIPT,
                      f"/root/.freehand/trace/{sid}/requests.jsonl"])
    if r.exit_code:
        raise ValueError("Freehand trace unavailable")
    events = json.loads(r.stdout)
    requests = [e for e in events if e.get("kind") == "request"]
    if not requests:
        raise ValueError("empty Freehand trace")
    by_n = {}
    for e in requests:
        n = e.get("n")
        if n in by_n:
            raise ValueError("duplicate Freehand trace request")
        by_n[n] = e
    responses = 0
    for e in events:
        if e.get("kind") != "response":
            continue
        req = by_n.pop(e.get("n"), None)
        if req is None:
            raise ValueError("Freehand trace response without request")
        if e["ts"] <= req["ts"] or not e.get("ok"):
            raise ValueError("Freehand trace response failed or out of order")
        responses += 1
    if by_n or responses != len(requests):
        raise ValueError("unpaired Freehand trace events")
    # Codex-style span: task start to the first response. Rows with more than one
    # request are recorded but excluded from the ratios by the summary filter.
    first = requests[0]
    ms = round((events[[e.get("kind") for e in events].index("response")]["ts"] - first["ts"]) * 1000)
    tokens = (result.input_tokens or 0) + (result.cached_input_tokens or 0)
    return ms, tokens, len(requests)


def run(args):
    os.environ.update(BENCH_ENV)
    model = yaml.safe_load((REPO / "configs" / "models.yaml").read_text())["models"][args.model]
    effort = model.get("reasoning_effort")
    pad = Path(args.pad_file).read_text()
    prompts = {}
    for size in SIZES:
        chars = size * CHARS_PER_TOKEN
        padding = (pad * (chars // len(pad) + 1))[:chars]
        prompts[size] = f"{padding}\n\n{PROMPT}" if size else PROMPT
    clients = ("octomind", "freehand") if args.with_freehand else CLIENTS
    out = Path(args.out)
    out.mkdir(parents=True)
    case_dir = out / "case"
    case_dir.mkdir()
    samples = out / "samples.tsv"
    with samples.open("w", newline="") as f:
        csv.writer(f, delimiter="\t").writerow(FIELDS)
    for rnd in range(1, args.rounds + 1):
        order = [(client, size) for client in clients for size in SIZES]
        random.shuffle(order)
        for client, size in order:
            run_dir = out / "runs" / f"r{rnd}-{client}-s{size}"
            workspace = run_dir / "workspace"
            workspace.mkdir(parents=True)
            name = f"route-latency-{client}-r{rnd}-s{size}-{int(time.time() * 1000)}-{os.getpid()}"
            executor = DockerExecutor(args.image, workspace, case_dir, OCTOMIND_CONFIG, name,
                                      provider_name=client)
            sample = None
            try:
                result = get_provider(client).run_task(
                    prompt=prompts[size],
                    workdir=executor.container_workspace(),
                    provider_model=model["providers"][client],
                    session_name=f"route-latency-r{rnd}-s{size}",
                    executor=executor,
                    reasoning_effort=effort,
                )
                if client == "freehand" and result.exit_code == 0:
                    sample = freehand_sample(executor, result)
            finally:
                executor.close()
            if result.exit_code == 0:
                if sample is None:
                    sample = SAMPLERS[client](run_dir, result)
                row = (rnd, client, size, *sample, "ok")
            else:
                row = (rnd, client, size, "", "", "", f"exit={result.exit_code}")
            with samples.open("a", newline="") as f:
                csv.writer(f, delimiter="\t").writerow(row)
            print("\t".join(map(str, row)), flush=True)


def bootstrap_ci(ratios):
    rng = random.Random(BOOTSTRAP_SEED)
    medians = sorted(
        statistics.median(rng.choices(ratios, k=len(ratios))) for _ in range(BOOTSTRAP_RESAMPLES)
    )
    return medians[int(0.025 * BOOTSTRAP_RESAMPLES)], medians[int(0.975 * BOOTSTRAP_RESAMPLES) - 1]


def ratio_cells(ratios):
    low, high = bootstrap_ci(ratios)
    geomean = math.exp(statistics.mean(math.log(r) for r in ratios))
    return f"{statistics.median(ratios):.2f} (geomean {geomean:.2f})", f"{low:.2f}–{high:.2f}"


def route_table(by, rounds, probe, base, pooled):
    print(f"| added prompt | n | {probe} median | {base} median | {probe} input | {base} input "
          f"| {probe} ÷ {base} | 95% CI |")
    print("|---|---|---|---|---|---|---|---|")
    for size in SIZES:
        pairs = [(by[(rnd, probe, size)], by[(rnd, base, size)])
                 for rnd in sorted(rounds, key=int)
                 if (rnd, probe, size) in by and (rnd, base, size) in by]
        if not pairs:
            continue
        ratios = [int(om["ms"]) / int(bx["ms"]) for om, bx in pairs]
        pooled[size] = ratios
        side = {probe: 0, base: 1}
        med = lambda s, key: statistics.median(int(p[side[s]][key]) for p in pairs)  # noqa: E731
        print(f"| ~{size // 1000}K | {len(pairs)} "
              f"| {med(probe, 'ms'):,.0f} ms | {med(base, 'ms'):,.0f} ms | "
              f"{med(probe, 'input_tokens') / 1000:.1f}K | {med(base, 'input_tokens') / 1000:.1f}K | "
              + " | ".join(ratio_cells(ratios)) + " |")
    for label, sizes in (("all sizes", SIZES), ("20K–90K", SIZES[1:])):
        ratios = [r for size in sizes for r in pooled.get(size, [])]
        if ratios:
            print(f"| {label} | {len(ratios)} | | | | | " + " | ".join(ratio_cells(ratios)) + " |")


def summary(args):
    with open(args.samples, newline="") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t")
                if r["status"] == "ok" and r["requests"] == "1"]
    by = {(r["round"], r["client"], int(r["size"])): r for r in rows}
    rounds = {r["round"] for r in rows}
    clients = {r["client"] for r in rows}
    if "codex" in clients:
        route_table(by, rounds, "octomind", "codex", {})
    if "freehand" in clients:
        print()
        route_table(by, rounds, "octomind", "freehand", {})


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run", help="collect samples")
    run_parser.add_argument("--image", required=True)
    run_parser.add_argument("--model", required=True,
                            help="benchmark model key in configs/models.yaml")
    run_parser.add_argument("--pad-file", required=True, help="text repeated as the prompt padding")
    run_parser.add_argument("--rounds", type=int, default=15)
    run_parser.add_argument("--with-freehand", action="store_true",
                            help="compare octomind's route against Freehand's instead of Codex's")
    run_parser.add_argument("--out", required=True,
                            help="new directory for samples.tsv and per-run state")
    summary_parser = sub.add_parser("summary", help="tabulate a samples.tsv")
    summary_parser.add_argument("samples")
    args = parser.parse_args()
    run(args) if args.command == "run" else summary(args)


if __name__ == "__main__":
    main()
