"""Showcase runner: python3 -m cli.showcase <command>. How it works: docs/SHOWCASE.md."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Sequence

from benchmarks import showcase, showcase_publish
from benchmarks.showcase import Variant
from cli.main import load_yaml, resolve_provider_model
from judges import checklist_judge
from runners.executor import CHATGPT_LOGIN

CHATGPT_LOGIN_FILE = Path.home() / ".config" / "octolib" / "chatgpt" / "auth.json"
TAP_ENV = "OCTOMIND_TAP_CACHE"
SEARCH_TIMEOUT_S = 20


def _tap() -> Path:
    """The showcase's own copy of the agents. Unset, the executor would fall back to GOLD's."""
    value = os.environ.get(TAP_ENV)
    if not value or not Path(value).is_dir():
        raise showcase.CaseError(
            f"{TAP_ENV} must name the showcase tap: see Setup in docs/SHOWCASE.md"
        )
    return Path(value)


def _tap_revision(tap: Path) -> str:
    """The commit the agents of a run come from. Edited files belong to none, so not allowed."""

    def git(*command: str) -> str:
        return subprocess.run(
            ["git", "-C", str(tap), *command], capture_output=True, text=True, check=True
        ).stdout.strip()

    if git("status", "--porcelain"):
        raise showcase.CaseError(f"{tap} has local changes: results must belong to a tap commit")
    return git("rev-parse", "HEAD")


def _search_error() -> str:
    """Search once: with a dead key agents still answer, only without sources."""
    request = urllib.request.Request(
        "https://api.deepseek.com/v1/tools/search",
        data=json.dumps({"query": "weather"}).encode(),
        headers={
            "Authorization": f"Bearer {os.environ.get(showcase.WEB_SEARCH_KEY, '')}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=SEARCH_TIMEOUT_S):
            return ""
    except urllib.error.HTTPError as exc:
        return f"DeepSeek search refuses {showcase.WEB_SEARCH_KEY}: HTTP {exc.code}"
    except OSError as exc:
        return f"DeepSeek search is not reachable: {exc}"


def _report(checks: Sequence[tuple]) -> int:
    for name, error in checks:
        print(f"{'MISSING' if error else 'ok     '} {name}{f': {error}' if error else ''}")
    failed = sum(1 for _, error in checks if error)
    print(f"\n{'ready' if not failed else f'{failed} thing(s) missing'}")
    return 1 if failed else 0


def check(
    args, root: Path, settings: Dict, cases: List, variants: List[Variant], models_cfg: Dict
) -> int:
    """Everything a run needs, tested without calling a model."""
    checks = [(f"{len(cases)} case file(s)", "")]
    image = subprocess.run(
        ["docker", "run", "--rm", "--network", "none", settings["image"], "sh", "-c",
         'node -e "require(process.env.OCTOMIND_PLAYWRIGHT_DIR + \'/node_modules/playwright\')"'
         " && ffmpeg -version >/dev/null && octomind --version"],
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    checks.append(
        (f"image {settings['image']}", image.stderr.strip()[-300:] if image.returncode else "")
    )
    with tempfile.TemporaryDirectory() as folder:
        config = Path(shutil.copy(root / "configs/octomind/octomind.toml", folder))
        try:
            showcase.ready_config(config, settings["image"])
            checks.append(("octomind accepts its config", ""))
        except RuntimeError as exc:  # shown to the operator, who decides what to do
            checks.append(("octomind accepts its config", str(exc)))
    tap = _tap()
    checks.append((f"agents from octomind-tap {_tap_revision(tap)[:12]}", ""))
    for agent in sorted({case.agent for case in cases}):
        found = (tap / "agents" / agent / "default.toml").is_file()
        checks.append(
            (f"agent {agent}", "" if found else f"not in {tap}; see Setup in docs/SHOWCASE.md")
        )
    for key in (*showcase.SHARED_KEYS, checklist_judge.DEFAULT_API_KEY_ENV):
        checks.append((key, "" if os.environ.get(key) else "not set"))
    checks.append(("web search answers", _search_error()))
    try:
        checklist_judge.check_panel(settings["judges"])
        checks.append(("judges accept pictures", ""))
    except Exception as exc:  # shown to the operator, who decides what to do
        checks.append(("judges accept pictures", str(exc)))
    judge_vendors = {showcase.judge_vendor(judge) for judge in settings["judges"]}
    for model in dict.fromkeys(variant.model for variant in variants):
        auth = showcase.model_auth(resolve_provider_model(models_cfg, model, showcase.PROVIDER))
        if showcase.model_vendor(model) in judge_vendors:
            error = "its maker has a judge on the panel"
        elif auth == CHATGPT_LOGIN:
            error = "" if CHATGPT_LOGIN_FILE.is_file() else f"no login at {CHATGPT_LOGIN_FILE}"
        else:
            error = "" if os.environ.get(auth) else f"{auth} is not set"
        checks.append((f"model {model}", error))
    return _report(checks)


def run(
    args, root: Path, settings: Dict, cases: List, variants: List[Variant], models_cfg: Dict
) -> int:
    """Run what is missing. A finished run is never repeated, an infrastructure failure is."""
    tap = _tap_revision(_tap())
    failed = 0
    for number in range(1, args.runs + 1):
        for case in cases:
            for variant in variants:
                target = showcase.run_dir(args.out, case.id, variant, number)
                label = f"{case.id} {variant} r{number}"
                saved = showcase.read_json(target / "record.json")
                if saved and saved["status"] in showcase.RESULT_STATES:
                    if saved["task_version"] != case.task_version:
                        raise showcase.CaseError(
                            f"{label} was made from an older version of the request; "
                            "use another --out"
                        )
                    print(f"[showcase] have {label}: {saved['status']}", flush=True)
                    continue
                print(f"[showcase] run  {label}", flush=True)
                record = showcase.run_case(
                    case, variant, number, models_cfg, root, args.out, settings["image"], tap
                )
                problem = record.get("capture_error") or record["reason"]
                failed += (
                    record["status"] not in showcase.RESULT_STATES or "capture_error" in record
                )
                print(f"[showcase] done {label}: {record['status']} {problem}", flush=True)
    if failed:
        print(
            f"[showcase] {failed} run(s) failed on our side: run the same command again, "
            "and `capture` where only the pictures failed",
            file=sys.stderr,
        )
    return 1 if failed else 0


def _saved(args, case, variants: List[Variant]) -> Dict:
    """Saved runs of a case, by model and effort. Without --models, everything saved."""
    found = showcase_publish.collect(args.out, case)
    return {name: runs for name, runs in found.items() if name in variants or not args.models}


def _saved_runs(args, cases: List, variants: List[Variant]):
    for case in cases:
        for variant, runs in _saved(args, case, variants).items():
            for item in runs:
                yield case, variant, item


def capture(
    args, root: Path, settings: Dict, cases: List, variants: List[Variant], models_cfg: Dict
) -> int:
    """Take the pictures again, for runs where that failed (or all with --force)."""
    failed = 0
    for case, variant, item in _saved_runs(args, cases, variants):
        done = "capture" in item.record and "capture_error" not in item.record
        if item.record["status"] != showcase.DELIVERED or (done and not args.force):
            continue
        # A verdict describes the pictures it was given.
        (item.path / "verdict.json").unlink(missing_ok=True)
        item.record.pop("capture", None)
        showcase.capture(case, item.record, item.path, settings["image"])
        showcase.write_json(item.path / "record.json", item.record)
        error = item.record.get("capture_error", "")
        failed += bool(error)
        print(f"[showcase] captured {case.id} {variant} r{item.number} {error}", flush=True)
    return 1 if failed else 0


def judge(
    args, root: Path, settings: Dict, cases: List, variants: List[Variant], models_cfg: Dict
) -> int:
    """Tick the boxes of every captured run that has no up-to-date verdict."""
    judges = settings["judges"]
    vendors = {showcase.judge_vendor(name) for name in judges}
    checklist_judge.check_panel(judges)
    failed = 0
    for case, variant, item in _saved_runs(args, cases, variants):
        if item.record["status"] != showcase.DELIVERED:
            continue
        label = f"{case.id} {variant} r{item.number}"
        if showcase.model_vendor(variant.model) in vendors:
            raise showcase.CaseError(
                f"{variant.model}: its maker has a judge on the panel ({', '.join(judges)})"
            )
        if item.record["task_version"] != case.task_version:
            raise showcase.CaseError(f"{label} was made from an older version of the request")
        if "capture" not in item.record:
            print(f"[showcase] skip {label}: no pictures yet, run capture", flush=True)
            failed += 1
            continue
        current = (
            item.verdict
            and item.verdict["checklist_version"] == case.checklist_version
            and item.verdict["judges"] == judges
        )
        if current and not args.force:
            continue
        work, measured, pictures = checklist_judge.material(
            case.kind,
            item.path / "deliverable" / item.record["deliverable"],
            item.path / "capture",
            item.record["capture"],
        )
        measured["ran_out_of_time"] = item.record["timed_out"]
        prompt = checklist_judge.build_prompt(
            case.ask, case.inputs, case.boxes, case.judge_notes, work, measured
        )
        try:
            verdict = checklist_judge.judge_work(
                judges, prompt, pictures, [box["id"] for box in case.boxes]
            )
        except checklist_judge.PanelError as exc:
            print(f"[showcase] no verdict for {label}: {exc}", file=sys.stderr, flush=True)
            failed += 1
            continue
        verdict["checklist_version"] = case.checklist_version
        showcase.write_json(item.path / "verdict.json", verdict)
        print(f"[showcase] judged {label}: {verdict['ticked']}/{len(case.boxes)}", flush=True)
    return 1 if failed else 0


def report(
    args, root: Path, settings: Dict, cases: List, variants: List[Variant], models_cfg: Dict
) -> int:
    print(showcase_publish.write_report(args.out, cases, settings["judges"], args.runs))
    return 0


def _parse_picks(values: Sequence[str]) -> Dict:
    picks = {}
    for value in values:
        name, _, number = value.partition("=")
        case_id, _, variant = name.partition("/")
        if "@" not in variant or not number.isdigit():
            raise showcase.CaseError(f"--pick {value!r} must look like case/model@effort=3")
        picks[(case_id, variant)] = int(number)
    return picks


def export(
    args, root: Path, settings: Dict, cases: List, variants: List[Variant], models_cfg: Dict
) -> int:
    """Write the public files and the website data. Refuses anything unfinished."""
    picks = _parse_picks(args.pick)
    ready, waiting = [], []
    for case in cases:
        runs = _saved(args, case, variants)
        for variant, items in runs.items():
            found = showcase_publish.problems(
                case, items, settings["judges"], args.runs, allow_unscored=args.unscored
            )
            waiting += [f"{case.id} {variant}: {problem}" for problem in found]
        if runs:
            ready.append((case, runs))
    if waiting:
        raise showcase_publish.PublishError("not ready:\n  " + "\n  ".join(waiting))
    if not ready:
        raise showcase_publish.PublishError(f"no runs in {args.out}")
    bundle = args.out / "bundle"
    if bundle.exists():
        shutil.rmtree(bundle)
    defaults = {
        variant.model: showcase.default_effort(settings, models_cfg, variant.model)
        for _, runs in ready
        for variant in runs
    }
    data = [
        showcase_publish.export_case(case, runs, defaults, settings, bundle, picks)
        for case, runs in ready
    ]
    for item in data:
        print(showcase_publish.write_web_case(args.web, item))
    print(f"{bundle}: look at it, then run upload")
    return 0


def upload(
    args, root: Path, settings: Dict, cases: List, variants: List[Variant], models_cfg: Dict
) -> int:
    count = showcase_publish.upload(args.out / "bundle", settings["bucket"], args.dry_run)
    print(f"{count} file(s) {'to upload' if args.dry_run else 'uploaded'} to {settings['bucket']}")
    return 0


COMMANDS = {
    "check": check,
    "run": run,
    "capture": capture,
    "judge": judge,
    "report": report,
    "export": export,
    "upload": upload,
}
#: These spend money, so the models are always named.
NEEDS_MODELS = ("check", "run")


def main(argv: Sequence[str] | None = None) -> int:
    root = Path.cwd().resolve()
    settings = showcase.load_settings(root)
    parser = argparse.ArgumentParser(prog="python3 -m cli.showcase")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, function in COMMANDS.items():
        sub = commands.add_parser(name, help=(function.__doc__ or name).splitlines()[0])
        sub.add_argument("--cases", default="", help="comma-separated case ids (default: all)")
        sub.add_argument(
            "--models",
            required=name in NEEDS_MODELS,
            help="comma-separated keys of configs/models.yaml, each with an optional "
            "@effort or @all (without it: the default effort)",
        )
        sub.add_argument("--out", type=Path, default=Path("results-showcase"))
        if name in ("run", "report", "export"):
            sub.add_argument(
                "--runs", type=int, default=settings["runs"], help="runs per model and case"
            )
        if name in ("capture", "judge"):
            sub.add_argument(
                "--force", action="store_true", help="do it again for finished runs too"
            )
        if name == "export":
            sub.add_argument("--web", type=Path, default=Path("../octomind-web"))
            sub.add_argument("--pick", action="append", default=[], metavar="CASE/MODEL@EFFORT=RUN",
                             help="show this run instead of the best one")  # fmt: skip
            sub.add_argument(
                "--unscored", action="store_true", help="also show results no judge has seen"
            )
        if name == "upload":
            sub.add_argument("--dry-run", action="store_true", help="only list what would be sent")
    args = parser.parse_args(argv)
    args.out = args.out.resolve()

    models_cfg = load_yaml(root / "configs" / "models.yaml")
    wanted = [name.strip() for name in args.cases.split(",") if name.strip()]
    cases = showcase.load_cases(root, wanted)
    try:
        variants = showcase.parse_variants(args.models or "", settings, models_cfg)
        return COMMANDS[args.command](args, root, settings, cases, variants, models_cfg)
    except (showcase.CaseError, showcase_publish.PublishError, checklist_judge.PanelError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
