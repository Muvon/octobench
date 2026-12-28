"""Turn judged showcase runs into what the website shows.

`collect` reads the runs back, `export` writes the public files and one JSON per case for
octomind-web, `write_report` makes a local page to look through everything before that, and
`upload` puts the public files into the R2 bucket. Only `upload` leaves the machine.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import html
import json
import os
import re
import shutil
import statistics
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from benchmarks.showcase import (
    DELIVERED,
    EFFORTS,
    RESULT_STATES,
    Case,
    Variant,
    leaked_keys,
    read_json,
    session_tokens,
    write_json,
)

WEB_DATA_DIR = Path("src/lib/data/showcase")
UPLOAD_TIMEOUT_S = 300

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".jpg": "image/jpeg",
    ".md": "text/markdown; charset=utf-8",
    ".mp4": "video/mp4",
}

#: Shapes of common credentials, for keys that did not come from this machine's environment.
SECRET_SHAPES = re.compile(
    rb"\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16}"
    rb"|xox[abpr]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{30,}"
    rb"|eyJ[A-Za-z0-9_-]{20,}\.eyJ[A-Za-z0-9_-]{20,})|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)


class PublishError(RuntimeError):
    """The runs are not ready to be shown."""


class Run(NamedTuple):
    path: Path
    record: Dict
    verdict: Optional[Dict]

    @property
    def number(self) -> int:
        return self.record["run"]

    @property
    def status(self) -> str:
        """What the website says about it. A result without a score is never shown as 0."""
        if self.verdict:
            return "judged"
        return "unscored" if self.record["status"] == DELIVERED else "empty"

    @property
    def tokens(self) -> Optional[Dict[str, int]]:
        # Totals of the session, so the log of the last message holds all of them.
        log = self.path / "logs" / f"turn-{len(self.record['turns'])}.jsonl"
        return session_tokens(log.read_text(encoding="utf-8")) if log.is_file() else None

    @property
    def ticked(self) -> int:
        return self.verdict["ticked"] if self.verdict else 0

    @property
    def yes_votes(self) -> int:
        # An empty run has no votes at all, so a judged run with none still comes first.
        return self.verdict["yes_votes"] if self.verdict else -1


def collect(out: Path, case: Case) -> Dict[Variant, List[Run]]:
    """Every saved run of a case, by model and effort. Earlier attempts (`r1.old-...`) are
    left out."""
    models: Dict[Variant, List[Run]] = {}
    for path in sorted((out / case.id).glob("*/r*/record.json")):
        if not re.fullmatch(r"r\d+", path.parent.name):
            continue
        record = read_json(path)
        models.setdefault(Variant(record["model"], record["reasoning_effort"]), []).append(
            Run(path.parent, record, read_json(path.parent / "verdict.json"))
        )
    for runs in models.values():
        runs.sort(key=lambda run: run.number)
    return models


def problems(
    case: Case,
    runs: Sequence[Run],
    judges: Sequence[str],
    wanted_runs: int,
    allow_unscored: bool = False,
) -> List[str]:
    """Why these runs of one model cannot be shown yet. Unscored runs can be allowed, but not
    beside scored ones: the best and the typical run would then leave some out."""
    found = []
    allow_unscored = allow_unscored and all(run.verdict is None for run in runs)
    if len(runs) < wanted_runs:
        found.append(f"{len(runs)} of {wanted_runs} runs")
    for run in runs:
        where = f"r{run.number}"
        if run.record["task_version"] != case.task_version:
            found.append(f"{where} was made from an older version of the request")
        elif run.record["status"] not in RESULT_STATES:
            found.append(f"{where} is {run.record['status']}: {run.record['reason']}")
        elif run.record["status"] == DELIVERED:
            if run.verdict is None:
                if not allow_unscored:
                    found.append(f"{where} is not judged")
            elif run.verdict["checklist_version"] != case.checklist_version:
                found.append(f"{where} was judged with an older checklist")
            elif run.verdict["judges"] != list(judges):
                found.append(f"{where} was judged by another panel")
    return found


def best_run(runs: Sequence[Run]) -> Run:
    """Most boxes, then most single yes votes, then the earlier run.

    A model that never delivered anything is shown too, with an empty run and no boxes.
    """
    return max(
        runs,
        key=lambda run: (run.ticked, run.yes_votes, run.status != "empty", -run.number),
    )


def public_files(run: Run) -> Dict[str, Path]:
    """What a visitor may open, by the name the website uses for it."""
    if run.record["status"] != DELIVERED:
        return {}
    capture = run.path / "capture"
    kind = run.record["kind"]
    files = {"card": capture / run.record["capture"].get("card", "")}
    if kind == "page":
        files.update(
            page=run.path / "deliverable" / run.record["deliverable"],
            desktop=capture / "desktop.jpg",
            mobile=capture / "mobile.jpg",
            play=capture / "play.mp4",
        )
    elif kind == "video":
        files.update(video=capture / "video.mp4", poster=files["card"])
    elif kind == "document":
        files["document"] = run.path / "deliverable" / run.record["deliverable"]
    return {name: path for name, path in files.items() if path.is_file()}


def refuse_secrets(name: str, data: bytes) -> None:
    keys = leaked_keys(data)
    if keys or SECRET_SHAPES.search(data):
        raise PublishError(f"{name} contains what looks like a key{f' ({keys})' if keys else ''}")


def _export_run(case: Case, model_dir: str, run: Run, bundle: Path) -> Dict:
    files = public_files(run)
    digest = hashlib.sha256()
    for name, path in sorted(files.items()):
        data = path.read_bytes()
        if path.suffix in (".html", ".md"):
            refuse_secrets(str(path), data)
        digest.update(name.encode() + data)
    # The address changes with the content, so the files can be cached forever.
    prefix = f"{case.id}/{model_dir}/r{run.number}-{digest.hexdigest()[:8]}"
    published = {}
    for name, path in files.items():
        key = f"{prefix}/{path.name}"
        (bundle / key).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, bundle / key)
        published[name] = f"/{key}"
    return {
        "run": run.number,
        "status": run.status,
        "ticked": None if run.status == "unscored" else run.ticked,
        "cost": run.record["cost_usd"],
        "tokens": run.tokens,
        "seconds": run.record["seconds"],
        "files": published,
    }


def worst_mistakes(verdict: Optional[Dict]) -> List[Dict]:
    """The worst mistake each judge named. A judge that found none answers "none"."""
    named = ((verdict or {}).get("worst") or {}).items()
    return [
        {"judge": judge, "text": text.strip()}
        for judge, text in named
        if text.strip().rstrip(".").lower() not in ("", "none")
    ]


def export_result(
    case: Case, variant: Variant, is_default: bool, runs: Sequence[Run], chosen: Run, bundle: Path
) -> Dict:
    unscored = any(run.status == "unscored" for run in runs)
    result: Dict = {
        "model": variant.model,
        "effort": variant.effort,
        "isDefault": is_default,
        "ran": max(run.record["started"] for run in runs)[:10],
        "octomind": chosen.record["octomind"],
        "tap": chosen.record["tap"],
        "best": chosen.number,
        "typical": None if unscored else statistics.median_low([run.ticked for run in runs]),
        "runs": [_export_run(case, chosen.path.parent.name, run, bundle) for run in runs],
        "votes": chosen.verdict["votes"] if chosen.verdict else [],
        "mistakes": worst_mistakes(chosen.verdict),
    }
    if case.kind == "chat":
        result["chat"] = []
    if chosen.status != "empty":
        deliverable = chosen.path / "deliverable" / chosen.record["deliverable"]
        if case.kind == "document":
            result["content"] = deliverable.read_text(encoding="utf-8")
        elif case.kind == "chat":
            result["chat"] = read_json(deliverable)["chat"]
    refuse_secrets(f"{case.id} {variant}", json.dumps(result, ensure_ascii=False).encode("utf-8"))
    return result


def export_case(
    case: Case,
    variants: Dict[Variant, List[Run]],
    defaults: Dict[str, str],
    settings: Dict,
    bundle: Path,
    picks: Dict[Tuple[str, str], int],
) -> Dict:
    """The website's data of one case. `defaults` is the default effort of each model."""
    results = []
    for variant, runs in variants.items():
        chosen = best_run(runs)
        picked = picks.get((case.id, str(variant)))
        if picked is not None:
            chosen = next((run for run in runs if run.number == picked and run.verdict), None)
            if chosen is None:
                raise PublishError(
                    f"{case.id} {variant}: run {picked} does not exist or is not judged"
                )
        is_default = variant.effort == defaults[variant.model]
        result = export_result(case, variant, is_default, runs, chosen, bundle)
        results.append((chosen.status == "unscored", chosen.ticked, chosen.yes_votes, result))
    # Unscored ones last: nobody knows yet where they belong.
    results.sort(
        key=lambda item: (
            item[0], -item[1], -item[2], item[3]["model"], EFFORTS.index(item[3]["effort"])
        )
    )  # fmt: skip
    return {
        "id": case.id,
        "agent": case.agent,
        "kind": case.kind,
        "title": case.title,
        "summary": case.summary,
        "ask": case.ask,
        "inputs": [{"name": name, "text": text} for name, text in case.inputs.items()],
        "boxes": case.boxes,
        "judges": settings["judges"],
        "origin": settings["origin"],
        "results": [item[3] for item in results],
    }


def write_web_case(web: Path, data: Dict) -> Path:
    """Write the website's copy. Refuses to drop a model or a score the website already shows."""
    folder = web / WEB_DATA_DIR
    if not folder.is_dir():
        raise PublishError(f"{folder} does not exist: is {web} octomind-web?")
    path = folder / f"{data['id']}.json"

    def shown(case: Dict) -> set:
        names = set()
        for result in case["results"]:
            name = str(Variant(result["model"], result["effort"]))
            names.add(name)
            # An empty result has a typical of 0, but nobody scored it.
            if any(run["status"] == "judged" for run in result["runs"]):
                names.add(f"the score of {name}")
        return names

    lost = shown(read_json(path) or {"results": []}) - shown(data)
    if lost:
        raise PublishError(f"{path} already shows {sorted(lost)}, which this export would remove")
    write_json(path, data)
    return path


# ---------------------------------------------------------------------------
# Local report
# ---------------------------------------------------------------------------

REPORT_STYLE = """body{font:15px/1.5 system-ui;margin:2rem;max-width:1500px}section{margin:3rem 0}
.runs{display:flex;gap:1rem;overflow-x:auto}
.run{border:2px solid #ccc;padding:.7rem;min-width:300px;max-width:300px}
.best{border-color:#a855f7}img{width:100%;height:190px;object-fit:cover;object-position:top}
pre{white-space:pre-wrap;background:#f4f4f7;padding:1rem}.no{color:#b00}small{color:#555}"""


def write_report(out: Path, cases: Sequence[Case], judges: Sequence[str], wanted_runs: int) -> Path:
    """One local page with every run, to look at the results before anything is published."""
    e = html.escape
    parts = [
        f"<!doctype html><meta charset=utf-8><title>showcase</title><style>{REPORT_STYLE}</style>"
    ]
    for case in cases:
        models = collect(out, case)
        if not models:
            continue
        parts.append(
            f"<section><h2>{e(case.title['en'])} <small>{case.id} · {case.agent}</small></h2>"
        )
        parts.append(
            f"<details><summary>request</summary><pre>{e(chr(10).join(case.ask))}</pre></details>"
        )
        for variant, runs in models.items():
            chosen = best_run(runs).number
            waiting = problems(case, runs, judges, wanted_runs)
            parts.append(f"<h3>{e(str(variant))}</h3>")
            if waiting:
                parts.append(f"<p class=no>not ready: {e('; '.join(waiting))}</p>")
            parts.append("<div class=runs>")
            parts += [_report_run(out, case, run, run.number == chosen) for run in runs]
            parts.append("</div>")
        parts.append("</section>")
    path = out / "report.html"
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def _report_run(out: Path, case: Case, run: Run, best: bool) -> str:
    e = html.escape
    record = run.record
    cost = record.get("cost_usd")
    price = "cost not known" if cost is None else f"${cost:.2f}"
    mark = " best" if best else ""
    lines = [
        f"<div class='run{mark}'><b>r{run.number}{mark}</b> {run.ticked}/{len(case.boxes)} · "
        f"{price} · {record.get('seconds', '?')} s"
        f"<br><small>{e(record['status'])} {e(record['reason'])}</small>"
        f"<br><small>octomind {e(record.get('octomind', '?'))}, tap {e(record['tap'][:12])}</small>"
    ]
    files = public_files(run) if "capture" in record else {}
    if "card" in files:
        lines.append(f"<img src='{files['card'].relative_to(out)}' loading=lazy>")
    links = {**files, "folder": run.path}
    lines.append(
        " · ".join(
            f"<a href='{p.relative_to(out)}'>{n}</a>" for n, p in links.items() if n != "card"
        )
    )
    if "capture_error" in record:
        lines.append(f"<p class=no>{e(record['capture_error'])}</p>")
    for judge, mistake in (run.verdict or {}).get("worst", {}).items():
        lines.append(f"<p><small>worst, {e(judge)}: {e(mistake)}</small></p>")
    text = {box["id"]: box["en"] for box in case.boxes}
    for vote in (run.verdict or {"votes": []})["votes"]:
        reasons = "".join(
            f"<li>{'yes' if r['yes'] else 'no'}, {e(r['judge'])}: {e(r['reason'])}</li>"
            for r in vote["reasons"]
        )
        mark = "✓" if vote["ticked"] else "<span class=no>✗</span>"
        label = e(text.get(vote["box"], vote["box"]))
        lines.append(f"<details><summary>{mark} {label}</summary><ul>{reasons}</ul></details>")
    return "\n".join(lines) + "</div>"


# ---------------------------------------------------------------------------
# R2
# ---------------------------------------------------------------------------

R2_ENV = (
    "OCTOMIND_SHOWCASE_ACCOUNT_ID",
    "OCTOMIND_SHOWCASE_KEY_ID",
    "OCTOMIND_SHOWCASE_ACCESS_KEY",
)


def signed_request(
    method: str, bucket: str, key: str, body: bytes, headers: Dict[str, str], now: dt.datetime
) -> urllib.request.Request:
    """An S3 request for R2, signed with AWS Signature Version 4 (region `auto`)."""
    account, access_key, secret = (os.environ[name] for name in R2_ENV)
    host = f"{account}.r2.cloudflarestorage.com"
    path = "/" + urllib.parse.quote(f"{bucket}/{key}")
    stamp, day = now.strftime("%Y%m%dT%H%M%SZ"), now.strftime("%Y%m%d")
    payload_hash = hashlib.sha256(body).hexdigest()
    signed = {
        **{name.lower(): value for name, value in headers.items()},
        "host": host,
        "x-amz-content-sha256": payload_hash,
        "x-amz-date": stamp,
    }
    names = ";".join(sorted(signed))
    canonical_headers = "".join(f"{name}:{signed[name]}\n" for name in sorted(signed))
    canonical = "\n".join([method, path, "", canonical_headers, names, payload_hash])
    scope = f"{day}/auto/s3/aws4_request"
    to_sign = "\n".join(
        ["AWS4-HMAC-SHA256", stamp, scope, hashlib.sha256(canonical.encode()).hexdigest()]
    )
    signing_key = f"AWS4{secret}".encode()
    for part in (day, "auto", "s3", "aws4_request"):
        signing_key = hmac.new(signing_key, part.encode(), hashlib.sha256).digest()
    signature = hmac.new(signing_key, to_sign.encode(), hashlib.sha256).hexdigest()
    signed["authorization"] = (
        f"AWS4-HMAC-SHA256 Credential={access_key}/{scope}, "
        f"SignedHeaders={names}, Signature={signature}"
    )
    del signed["host"]  # urllib sets it
    return urllib.request.Request(
        f"https://{host}{path}",
        data=body if method == "PUT" else None,
        headers=signed,
        method=method,
    )


def _exists(bucket: str, key: str) -> bool:
    request = signed_request("HEAD", bucket, key, b"", {}, dt.datetime.now(dt.timezone.utc))
    try:
        with urllib.request.urlopen(request, timeout=UPLOAD_TIMEOUT_S):
            return True
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return False
        raise PublishError(f"R2 answered HTTP {exc.code} for {key}") from None


def upload(bundle: Path, bucket: str, dry_run: bool) -> int:
    """Send the public files that are not in the bucket yet. Returns how many."""
    files = sorted(path for path in bundle.rglob("*") if path.is_file())
    if not files:
        raise PublishError(f"{bundle} is empty: run export first")
    missing = [name for name in R2_ENV if not os.environ.get(name)]
    if missing and not dry_run:
        raise PublishError(f"not set: {', '.join(missing)}")
    sent = 0
    for path in files:
        key = path.relative_to(bundle).as_posix()
        if dry_run:
            print(f"would upload {key} ({path.stat().st_size:,} bytes)")
            sent += 1
            continue
        if _exists(bucket, key):
            continue
        headers = {
            "Content-Type": CONTENT_TYPES[path.suffix],
            "Cache-Control": "public, max-age=31536000, immutable",
        }
        body = path.read_bytes()
        request = signed_request(
            "PUT", bucket, key, body, headers, dt.datetime.now(dt.timezone.utc)
        )
        try:
            with urllib.request.urlopen(request, timeout=UPLOAD_TIMEOUT_S):
                pass
        except urllib.error.HTTPError as exc:
            raise PublishError(f"R2 answered HTTP {exc.code} for {key}") from None
        print(f"uploaded {key}")
        sent += 1
    return sent
