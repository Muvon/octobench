"""CreativeAdapter: the opt-in text pilot for the stock writer and producer roles.

A creative task hands one natural brief to a stock Octomind tap role and scores
what came back. Nothing is wrapped around the brief, no rubric reaches the
agent, and the agent keeps its own prompt and its own tools; the judge sees only
the anonymous brief, the delivered text and the rubric.

Three rules shape the code below:

- Code hard-fails only constraints the brief states, and every check carries the
  phrase it enforces (`stated`), so a check the brief does not state cannot be
  configured. Checks read the deliverable the way a reader would: en dashes,
  `0:03` timestamps, a post typed with single line breaks and a heading with or
  without a trailing hash are all the same thing.
- The craft score is the judge's alone. Efficiency is measured but never blended
  into it.
- A run that cannot be scored honestly (the agent crashed, the workspace could
  not be read, the deliverable is ambiguous, the panel is short) is excluded with
  its reason. It never becomes a
  0 and never becomes a pass. An agent that finishes cleanly and delivers
  nothing is a model failure: it is recorded as one and stays visible.
"""
from __future__ import annotations

import errno
import os
import re
import shutil
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from benchmarks.base import (
    BenchmarkAdapter,
    Instance,
    RunContext,
    apply_provider_result,
    base_record,
    make_executor,
    set_verdict,
)
from cli.main import log, safe_id, write_text
from judges.creative_judge import run_creative_panel
from providers.factory import get_provider

#: Creative tracks run on Octomind only, through its stock tap roles.
CREATIVE_PROVIDER = "octomind"
#: The developer agent is the one with the coding prompt and the tool allowlist;
#: a creative track that named it would not be running a stock writer/producer.
DEVELOPER_ROLE = "developer"

# Saved deliverables are Markdown or plain text; anything else is not read.
TEXT_SUFFIXES = frozenset({".md", ".markdown", ".txt"})
# Bounds on the workspace scan. Exceeding one rejects the run instead of
# guessing which file was meant.
MAX_SCAN_DEPTH = 6
MAX_SCAN_DIRS = 100
MAX_TEXT_FILES = 20
MAX_FILE_BYTES = 200_000
MAX_TOTAL_BYTES = 400_000


class CaptureError(RuntimeError):
    """The workspace could not be read, so what was delivered is unknown."""


class DeliverableError(RuntimeError):
    """The delivered text cannot be identified with certainty."""


class EmptyDeliverableError(DeliverableError):
    """The agent finished cleanly and delivered no text at all."""


def _session_name(instance_id: str) -> str:
    """A session name that no other run can reuse.

    `octomind run --name` resumes a session whose name already exists, so two
    runs sharing a name would continue each other's conversation. A prefix of
    the task id plus a timestamp in seconds is not unique: task ids that agree
    on their first characters collide, and two models running the same task in
    the same second collide. The whole id plus random bytes cannot.
    """
    return f"obc-{safe_id(instance_id)}-{uuid.uuid4().hex[:12]}"


@dataclass(frozen=True)
class Deliverable:
    text: str
    source: str
    considered: Tuple[str, ...]


# ---------------------------------------------------------------------------
# Deliverable capture
# ---------------------------------------------------------------------------


def _read_text_file(path: str) -> Optional[str]:
    """Read one regular file as UTF-8, or return None when it is a symlink.

    O_NOFOLLOW makes the no-symlink rule hold at open time too, so a link
    swapped in after the directory listing still cannot be read.
    """
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.EMLINK):
            return None
        raise CaptureError(f"cannot open {path}: {exc}") from exc
    with os.fdopen(fd, "rb") as handle:
        raw = handle.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise CaptureError(f"{path} is larger than {MAX_FILE_BYTES} bytes")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CaptureError(f"{path} is not UTF-8 text") from exc


def scan_text_files(workspace: Path) -> List[Tuple[str, str]]:
    """Every saved Markdown/text file in the workspace, as (relative path, text).

    Symlinks are skipped, never followed: a link could point outside the
    workspace. The walk is bounded; hitting a bound raises rather than returning
    a partial view of what was delivered.
    """
    root = Path(workspace)
    if os.path.islink(root):
        raise CaptureError(f"workspace path is a symlink: {root}")
    if not root.is_dir():
        return []

    found: List[Tuple[str, str]] = []
    total_bytes = 0
    dirs = 0
    stack: List[Tuple[Path, int]] = [(root, 0)]
    while stack:
        directory, depth = stack.pop()
        dirs += 1
        if dirs > MAX_SCAN_DIRS:
            raise CaptureError(f"workspace holds more than {MAX_SCAN_DIRS} directories")
        with os.scandir(directory) as entries:
            for entry in sorted(entries, key=lambda e: e.name):
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if depth + 1 > MAX_SCAN_DEPTH:
                        raise CaptureError(
                            f"workspace is deeper than {MAX_SCAN_DEPTH} directories"
                        )
                    stack.append((Path(entry.path), depth + 1))
                    continue
                if not entry.is_file(follow_symlinks=False):
                    continue
                if Path(entry.name).suffix.lower() not in TEXT_SUFFIXES:
                    continue
                text = _read_text_file(entry.path)
                if text is None:
                    continue
                if len(found) >= MAX_TEXT_FILES:
                    raise CaptureError(
                        f"workspace holds more than {MAX_TEXT_FILES} Markdown/text files"
                    )
                total_bytes += len(text.encode("utf-8"))
                if total_bytes > MAX_TOTAL_BYTES:
                    raise CaptureError(
                        f"saved text exceeds {MAX_TOTAL_BYTES} bytes in total"
                    )
                found.append((os.path.relpath(entry.path, root).replace(os.sep, "/"), text))
    found.sort()
    return found


def collect_sources(workspace: Path, final_message: str) -> List[Tuple[str, str]]:
    """Delivered text candidates: the final message plus every saved text file."""
    sources: List[Tuple[str, str]] = []
    message = (final_message or "").strip()
    if message:
        sources.append(("final_message", message))
    for rel, text in scan_text_files(workspace):
        if text.strip():
            sources.append((f"file:{rel}", text.strip()))
    return sources


def _normalize(text: str) -> str:
    return " ".join(text.split()).casefold()


# A reference is a whole phrase: the name starts at the beginning of the text or
# after whitespace or an opening mark, and ends at the end of the text or before
# whitespace or a closing mark. So "reply.md" inside "final-reply.md",
# "out/reply.md", "reply.md.txt" or "v2+reply.md" names a different file, while
# the full stop of "Saved to reply.md." is punctuation and the name is reply.md.
_REFERENCE_BEFORE = r"(?:^|(?<=[\s\"'`“‘([{<*]))(?:\./)?"
_REFERENCE_AFTER = r"(?=$|[\s\"'`”’)\]}>*!?;:,…]|\.(?![\w\-/\\]))"


def _reference_spans(message: str, name: str) -> List[Tuple[int, int]]:
    """Every place where the message names `name` as a whole phrase."""
    pattern = re.compile(_REFERENCE_BEFORE + re.escape(name) + _REFERENCE_AFTER, re.IGNORECASE)
    return [match.span() for match in pattern.finditer(message)]


def _named_labels(message: str, labels: Sequence[str]) -> List[str]:
    """The saved files the message names, by path or by file name.

    Where one file's name is a phrase inside another's ("reply.md" in
    "final reply.md"), the longer name takes the phrase and the shorter file is
    not named by it.
    """
    spans: Dict[str, List[Tuple[int, int]]] = {}
    for label in labels:
        rel = label[len("file:") :]
        found = _reference_spans(message, rel)
        name = rel.rsplit("/", 1)[-1]
        if name != rel:
            found += _reference_spans(message, name)
        spans[label] = found
    everything = [span for found in spans.values() for span in found]
    named: List[str] = []
    for label, found in spans.items():
        for start, end in found:
            if not any(
                other[0] <= start and end <= other[1] and other[1] - other[0] > end - start
                for other in everything
            ):
                named.append(label)
                break
    return named


def select_deliverable(sources: Sequence[Tuple[str, str]]) -> Deliverable:
    """Pick the delivered text, or reject the run.

    Three rules, and nothing else:

    - the message and the saved files carry one text: that text is the deliverable;
    - the message points at exactly one saved file ("Saved to reply.md"): that file
      is the deliverable, because the agent said where the work is;
    - anything else is ambiguous, and the run is rejected.

    The brief's checks never take part in the choice. Picking the source that
    happens to satisfy them would hide the case where the agent delivered a text
    that does not, so this function does not receive them.
    """
    if not sources:
        raise EmptyDeliverableError(
            "no delivered text: the final message is empty and the workspace holds "
            "no saved Markdown or text file"
        )
    considered = tuple(label for label, _ in sources)
    distinct: Dict[str, Tuple[str, str]] = {}
    for label, text in sources:
        distinct.setdefault(_normalize(text), (label, text))
    if len(distinct) == 1:
        label, text = next(iter(distinct.values()))
        return Deliverable(text=text, source=label, considered=considered)

    message = next((text for label, text in sources if label == "final_message"), "")
    labels = [label for label, _ in sources if label != "final_message"]
    named_labels = set(_named_labels(message, labels)) if message else set()
    named = [(label, text) for label, text in sources if label in named_labels]
    if len(named) == 1:
        label, text = named[0]
        return Deliverable(text=text, source=label, considered=considered)

    listing = ", ".join(f"{label} ({_word_count(text)} words)" for label, text in sources)
    raise DeliverableError(f"ambiguous deliverable: the sources disagree ({listing})")


# ---------------------------------------------------------------------------
# Deterministic checks
# ---------------------------------------------------------------------------

_WORD_RE = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*", re.UNICODE)
_HASHTAG_RE = re.compile(r"(?:^|\s)#\w")
_HEADING_RE = re.compile(r"^#{2}\s+\S", re.MULTILINE)
_DELIMITER_RE = re.compile(r":?-{1,}:?")
_TIME_TOKEN = r"(?:\d{1,2}:)?\d{1,2}:\d{2}(?:\.\d+)?|\d+(?:\.\d+)?"
_TIME_UNIT = r"\s*(?:s|sec|secs|seconds)?"
_TIME_SEPARATOR = r"\s*(?:-|–|—|−|to|→)\s*"
_TIME_RANGE_RE = re.compile(
    rf"(?<![\w:.])({_TIME_TOKEN}){_TIME_UNIT}{_TIME_SEPARATOR}({_TIME_TOKEN}){_TIME_UNIT}(?![\w.])",
    re.IGNORECASE,
)
_TIME_SINGLE_RE = re.compile(rf"(?<![\w:.])({_TIME_TOKEN}){_TIME_UNIT}(?![\w.])", re.IGNORECASE)
_EPS = 1e-6

# A maker may close a shot table with a recap row ("**Total** | 15 seconds"). The
# label says the row sums the table up, so the row is not a shot. The label is a
# whole cell or the start of one: "Total", "Total time", "Total: 15 s", "Total
# 15 seconds". A cell that goes on in prose ("Total time on screen") is not a
# label, so a shot whose caption starts with the word stays a shot.
_RECAP_QUALIFIER = (
    r"(?:time|duration|running\s+time|run\s+time|runtime|length|seconds|secs|video|shots?|playback)"
)
_RECAP_LABEL_RE = re.compile(
    rf"(?:grand\s+)?(?:total|totals|sum|duration|running\s+time|run\s+time|runtime|length)"
    rf"(?:\s+{_RECAP_QUALIFIER})*(?=$|[^\w\s]|\d|\s+(?:$|[^\w\s]|\d))",
    re.IGNORECASE,
)


def _word_count(text: str) -> int:
    return len(_WORD_RE.findall(text))


def _within(count: int, spec: Dict, unit: str) -> Tuple[bool, str]:
    low = spec.get("min")
    high = spec.get("max")
    ok = (low is None or count >= low) and (high is None or count <= high)
    allowed = f"{low if low is not None else 0}-{high if high is not None else 'any'}"
    return ok, f"{count} {unit} (allowed {allowed})"


def _check_word_count(text: str, spec: Dict) -> Tuple[bool, str]:
    return _within(_word_count(text), spec, "words")


def _paragraphs(text: str) -> List[str]:
    blocks = [b for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    if len(blocks) == 1:
        # A post typed with single line breaks is the same post.
        lines = [line for line in text.strip().splitlines() if line.strip()]
        if len(lines) > 1:
            return lines
    return blocks


def _check_paragraph_count(text: str, spec: Dict) -> Tuple[bool, str]:
    return _within(len(_paragraphs(text)), spec, "paragraphs")


def _check_no_hashtags(text: str, spec: Dict) -> Tuple[bool, str]:
    found = _HASHTAG_RE.findall(text)
    return not found, f"{len(found)} hashtag(s)"


def _check_ends_with_question(text: str, spec: Dict) -> Tuple[bool, str]:
    """The deliverable closes with a question.

    A question earlier in the text is allowed: the brief says the post ends with
    one, not that it asks nothing before that.
    """
    body = text.rstrip().rstrip("\"'\u201d\u2019*_` ")
    ok = body.endswith("?")
    return ok, f"ends with a question: {ok}"


def _check_heading_level2(text: str, spec: Dict) -> Tuple[bool, str]:
    count = len(_HEADING_RE.findall(text))
    low = int(spec.get("min", 1))
    return count >= low, f"{count} '##' heading(s) (need at least {low})"


def _split_row(line: str) -> List[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def _seconds(token: str) -> float:
    if ":" not in token:
        return float(token)
    total = 0.0
    for part in token.split(":"):
        total = total * 60.0 + float(part)
    return total


def _find_table(
    text: str, wanted: Sequence[str]
) -> Optional[Tuple[Dict[str, int], List[List[str]]]]:
    """First Markdown table whose header names every wanted column.

    Header matching is typographic only: case, spacing and punctuation do not
    matter, the column name does. Columns may come in any order and extra
    columns are allowed.
    """
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if "|" not in line or index + 1 >= len(lines):
            continue
        header = _split_row(line)
        delimiter = _split_row(lines[index + 1])
        if len(header) < 2 or len(delimiter) != len(header):
            continue
        if not all(_DELIMITER_RE.fullmatch(cell) for cell in delimiter):
            continue
        normalized = [" ".join(re.sub(r"[^a-z0-9]+", " ", cell.lower()).split()) for cell in header]
        columns: Dict[str, int] = {}
        for name in wanted:
            key = " ".join(re.sub(r"[^a-z0-9]+", " ", name.lower()).split())
            # An exact header wins, so a table with both "time" and "runtime"
            # still resolves; a substring match counts only when it is unique.
            match = [i for i, cell in enumerate(normalized) if cell == key]
            if len(match) != 1:
                match = [i for i, cell in enumerate(normalized) if key in cell]
            if len(match) != 1:
                columns = {}
                break
            columns[name] = match[0]
        if not columns:
            continue
        rows: List[List[str]] = []
        for row_line in lines[index + 2:]:
            if "|" not in row_line or not row_line.strip():
                break
            cells = _split_row(row_line)
            if len(cells) != len(header):
                break
            rows.append(cells)
        return columns, rows
    return None


def _is_recap_row(row: Sequence[str]) -> bool:
    """True when a row is labelled as a total or duration recap of the table."""
    for cell in row:
        label = " ".join(re.sub(r"[*_`]+", " ", cell).split())
        if _RECAP_LABEL_RE.match(label):
            return True
    return False


def _parse_span(cell: str) -> Optional[Tuple[str, float, float]]:
    """("range", start, end) or ("single", value, 0.0) from one time cell.

    A single number is left uninterpreted on purpose: the table decides whether
    its numbers are durations or start times, because either reading is a
    legitimate way to write the same plan.
    """
    match = _TIME_RANGE_RE.search(cell)
    if match:
        return "range", _seconds(match.group(1)), _seconds(match.group(2))
    match = _TIME_SINGLE_RE.search(cell)
    if match:
        return "single", _seconds(match.group(1)), 0.0
    return None


def _ranges_are_contiguous(
    spans: Sequence[Tuple[str, float, float]], total: float
) -> Tuple[bool, str]:
    cursor = 0.0
    for number, (_kind, start, end) in enumerate(spans, start=1):
        if end <= start:
            return False, f"shot {number} has no duration"
        if abs(start - cursor) > _EPS:
            return False, f"shot {number} starts at {start:g}s, not at {cursor:g}s"
        cursor = end
    if abs(cursor - total) > _EPS:
        return False, f"shots end at {cursor:g}s, not at {total:g}s"
    return True, f"{len(spans)} shots, contiguous from 0s to {cursor:g}s"


def _singles_fit(spans: Sequence[Tuple[str, float, float]], total: float) -> Tuple[bool, str]:
    values = [span[1] for span in spans]
    if all(value > 0 for value in values) and abs(sum(values) - total) <= _EPS:
        return True, f"{len(spans)} shots of {', '.join(f'{v:g}s' for v in values)}"
    ordered = all(a < b for a, b in zip(values, values[1:]))
    if values[0] == 0 and ordered and values[-1] < total:
        return True, f"{len(spans)} shots starting at {', '.join(f'{v:g}s' for v in values)}"
    return False, (
        f"shot times {', '.join(f'{v:g}' for v in values)} neither add up to {total:g}s "
        "nor run in order from 0s"
    )


def _mixed_fit(spans: Sequence[Tuple[str, float, float]], total: float) -> Tuple[bool, str]:
    cursor = 0.0
    for number, (kind, start, end) in enumerate(spans, start=1):
        if kind == "range":
            if end <= start:
                return False, f"shot {number} has no duration"
            if abs(start - cursor) > _EPS:
                return False, f"shot {number} starts at {start:g}s, not at {cursor:g}s"
            cursor = end
        else:
            cursor += start
    if abs(cursor - total) > _EPS:
        return False, f"shots end at {cursor:g}s, not at {total:g}s"
    return True, f"{len(spans)} shots, contiguous from 0s to {cursor:g}s"


def _check_shot_table(text: str, spec: Dict) -> Tuple[bool, str]:
    wanted = list(spec.get("columns") or ["time", "visual", "on-screen text"])
    table = _find_table(text, wanted)
    if table is None:
        return False, f"no Markdown table with the columns {', '.join(wanted)}"
    columns, rows = table
    # A labelled recap at the end sums the table up; it is not a shot, so it is
    # dropped before the count and the timing are read. Only a labelled trailing
    # row is dropped: an extra row without a label is still a shot, a row inside
    # the table is still a shot, and a gap in the timing is still a gap.
    end = len(rows)
    while end > 0 and _is_recap_row(rows[end - 1]):
        end -= 1
    rows = rows[:end]
    total = float(spec.get("total_seconds", 15))
    row_min = int(spec.get("min_rows", 1))
    row_max = int(spec.get("max_rows", len(rows)))
    if not row_min <= len(rows) <= row_max:
        return False, f"{len(rows)} shots (allowed {row_min}-{row_max})"

    # A caption may be blank: a shot without on-screen text is a normal shot.
    # The brief states the columns, not that every cell is filled.
    may_be_blank = {str(name).strip().lower() for name in (spec.get("may_be_blank") or [])}
    spans: List[Tuple[str, float, float]] = []
    for number, row in enumerate(rows, start=1):
        for name in wanted:
            if name.strip().lower() not in may_be_blank and not row[columns[name]].strip():
                return False, f"shot {number} has an empty {name} cell"
        span = _parse_span(row[columns["time"]])
        if span is None:
            return False, f"shot {number} time cell {row[columns['time']]!r} has no timing"
        spans.append(span)

    kinds = {span[0] for span in spans}
    if kinds == {"range"}:
        return _ranges_are_contiguous(spans, total)
    if "range" not in kinds:
        return _singles_fit(spans, total)
    return _mixed_fit(spans, total)


CHECKS = {
    "word_count": _check_word_count,
    "paragraph_count": _check_paragraph_count,
    "no_hashtags": _check_no_hashtags,
    "ends_with_question": _check_ends_with_question,
    "heading_level2": _check_heading_level2,
    "shot_table": _check_shot_table,
}


def run_checks(text: str, checks: Sequence[Dict]) -> List[Dict]:
    """Evaluate every configured check; an unknown check type is a config error."""
    results: List[Dict] = []
    for spec in checks:
        kind = spec.get("type")
        handler = CHECKS.get(kind)
        if handler is None:
            raise RuntimeError(f"creative: unknown check type {kind!r}")
        passed, detail = handler(text, spec)
        results.append(
            {
                "type": kind,
                "stated": spec.get("stated", ""),
                "passed": bool(passed),
                "detail": detail,
            }
        )
    return results


# ---------------------------------------------------------------------------
# Adapter
# ---------------------------------------------------------------------------


class CreativeAdapter(BenchmarkAdapter):
    engine = "creative"
    #: The adapter scores its own records: the craft result must not be blended
    #: with an efficiency score, and an unscorable run must stay unscored.
    owns_scoring = True
    #: Statuses that are the model's failure rather than an excluded run.
    model_failure_statuses = ("empty_output",)

    def __init__(self, config: Dict):
        super().__init__(config)
        if self.config.get("source", "inline") != "inline":
            raise RuntimeError("creative: only the inline source is supported")
        self.run_judge_flag: bool = bool(self.config.get("run_judge", True))
        rows = self.config.get("instances") or []
        if not rows:
            raise RuntimeError("creative: the config defines no instances")
        self._tasks = [self._task(index, row) for index, row in enumerate(rows)]
        ids = [task.id for task in self._tasks]
        if len(set(ids)) != len(ids):
            raise RuntimeError("creative: duplicate instance ids")

    @property
    def stock_roles(self) -> List[str]:
        """The stock tap roles this track measures, in task order, without repeats."""
        return list(dict.fromkeys(task.meta["role"] for task in self._tasks))

    # --- loading ------------------------------------------------------------

    def _task(self, index: int, row: Dict) -> Instance:
        task_id = str(row.get("id") or "").strip()
        prompt = row.get("prompt") or ""
        role = str(row.get("role") or "").strip()
        if not task_id or not str(prompt).strip() or not role:
            raise RuntimeError("creative: every instance needs an id, a prompt and a role")
        if role.split(":")[0] == DEVELOPER_ROLE:
            raise RuntimeError(
                f"creative: {task_id} names the developer agent; creative tracks run a "
                "stock writer/producer role"
            )
        checks = [self._check(task_id, str(prompt), spec) for spec in (row.get("checks") or [])]
        dimensions = self._dimensions(task_id, row.get("dimensions") or [])
        return Instance(
            id=task_id,
            prompt=str(prompt),
            rubric="\n".join(f"{d['name']}: {d['cue']}" for d in dimensions),
            meta={
                "domain": self.domain,
                "track": str(row.get("track") or ""),
                "role": role,
                "checks": checks,
                "dimensions": dimensions,
            },
            raw=row,
        )

    @staticmethod
    def _check(task_id: str, prompt: str, spec: Dict) -> Dict:
        if spec.get("type") not in CHECKS:
            raise RuntimeError(f"creative: {task_id} has unknown check type {spec.get('type')!r}")
        stated = str(spec.get("stated") or "").strip()
        if not stated:
            raise RuntimeError(f"creative: {task_id} has a check with no 'stated' brief phrase")
        if " ".join(stated.split()) not in " ".join(prompt.split()):
            raise RuntimeError(
                f"creative: {task_id} checks {stated!r}, which its brief does not state"
            )
        return dict(spec)

    @staticmethod
    def _dimensions(task_id: str, rows: Sequence[Dict]) -> List[Dict]:
        if not rows:
            raise RuntimeError(f"creative: {task_id} has no judge dimensions")
        dimensions: List[Dict] = []
        for row in rows:
            name = str(row.get("name") or "").strip()
            cue = str(row.get("cue") or "").strip()
            if not name or not cue:
                raise RuntimeError(f"creative: {task_id} has a dimension without a name or cue")
            dimensions.append({"name": name, "weight": float(row["weight"]), "cue": cue})
        names = [d["name"] for d in dimensions]
        if len(set(names)) != len(names):
            raise RuntimeError(f"creative: {task_id} has duplicate dimension names")
        total = sum(d["weight"] for d in dimensions)
        if abs(total - 1.0) > 1e-6:
            raise RuntimeError(f"creative: {task_id} dimension weights sum to {total}, not 1")
        return dimensions

    def load_instances(self, limit=None, split=None, instance_id=None) -> List[Instance]:
        instances = list(self._tasks)
        if instance_id:
            instances = [i for i in instances if i.id == instance_id]
        if limit:
            instances = instances[:limit]
        return instances

    # --- running ------------------------------------------------------------

    def run_instance(self, instance, target, ctx: RunContext, out_dir: Path) -> Dict:
        provider = target["provider"]
        record = base_record(instance, target, ctx, self.name)
        # The setup id is the directory the runner scheduled this attempt under:
        # a repeated target gets its own (`...__2`), and its attempts must not
        # merge into one row.
        record["setup"] = Path(out_dir).name
        record["judge"] = {"score": None}
        record["creative"] = {"status": "pending", "reason": ""}
        record["scoring"] = self._scoring(passed=None, craft=None, reason=None)

        executor = None
        try:
            ws = out_dir / "workspace"
            if ws.exists():
                shutil.rmtree(ws)
            ws.mkdir(parents=True, exist_ok=True)
            logs = out_dir / "logs"
            logs.mkdir(parents=True, exist_ok=True)

            if provider != CREATIVE_PROVIDER:
                # Fail closed before any work: these tracks measure the stock
                # Octomind roles, and no other client can uphold that.
                return self._exclude(
                    record,
                    "refused",
                    f"creative tracks run on {CREATIVE_PROVIDER} only, not {provider!r}",
                )

            role = instance.meta["role"]
            checks = instance.meta["checks"]
            executor = make_executor(ctx, ws, ws, instance.id, provider)
            session = _session_name(instance.id)
            pr = get_provider(provider).run_task(
                prompt=instance.prompt,
                workdir=executor.container_workspace(),
                provider_model=target["provider_model"],
                session_name=session,
                executor=executor,
                stock_role=role,
            )

            write_text(logs / "brief.txt", instance.prompt)
            write_text(logs / "provider.stdout.log", pr.stdout or "")
            write_text(logs / "provider.stderr.log", pr.stderr or "")
            write_text(logs / "provider.raw.jsonl", pr.raw_output or "")
            pricing = ctx.models_cfg.get("models", {}).get(target["benchmark_model"], {}).get(
                "pricing"
            )
            apply_provider_result(record, pr, pricing)

            if pr.exit_code != 0:
                return self._exclude(
                    record,
                    "infra_error",
                    f"the agent exited with code {pr.exit_code}; no deliverable can be trusted",
                )

            try:
                deliverable = select_deliverable(
                    collect_sources(executor.workspace_host_path(), pr.stdout)
                )
            except EmptyDeliverableError as exc:
                return self._model_failure(record, str(exc))
            except CaptureError as exc:
                return self._exclude(record, "capture_error", str(exc))
            except DeliverableError as exc:
                return self._exclude(record, "ambiguous", str(exc))

            results = run_checks(deliverable.text, checks)
            passed = all(result["passed"] for result in results)
            record["creative"].update(
                {
                    "deliverable": {
                        "source": deliverable.source,
                        "considered": list(deliverable.considered),
                        "chars": len(deliverable.text),
                    },
                    "checks": results,
                }
            )
            set_verdict(record, passed, "creative_checks", {"checks": results})
            write_text(logs / "deliverable.txt", deliverable.text)
            write_text(
                logs / "checks.txt",
                "\n".join(
                    f"{'PASS' if r['passed'] else 'FAIL'} {r['type']}: {r['detail']} "
                    f"[brief: {r['stated']}]"
                    for r in results
                ),
            )

            if not self.run_judge_flag:
                return self._exclude(record, "unjudged", "judging was disabled for this run")

            judge_meta = dict(ctx.judge_cfg)
            judge_meta["io_dir"] = str(logs.resolve())
            judge_meta["repo_root"] = str(ctx.repo_root)
            panel = run_creative_panel(
                brief=instance.prompt,
                artifact=deliverable.text,
                dimensions=instance.meta["dimensions"],
                judge_cfg=judge_meta,
                workdir=str(ctx.repo_root),
            )
            write_text(logs / "judge.raw.log", str(panel.get("_judge_raw", "")))
            record["judge"] = {
                "score": panel["score"],
                "confidence": panel["confidence"],
                "dimensions": panel["dimensions"],
                "judges": panel["judges"],
                "status": panel["status"],
            }

            if panel["status"] != "scored":
                return self._exclude(record, "unjudged", panel["reason"])

            craft = float(panel["score"])
            record["creative"]["status"] = "scored" if passed else "constraint_failed"
            record["scoring"] = self._scoring(passed=passed, craft=craft, reason=None)
        except Exception as exc:  # isolation point: a scheduled record is never lost
            return self._exclude(record, "infra_error", f"{type(exc).__name__}: {exc}")
        finally:
            if executor is not None:
                try:
                    executor.close()
                except Exception as exc:
                    self._exclude(
                        record,
                        "infra_error",
                        f"executor close failed: {type(exc).__name__}: {exc}",
                    )
        if record["creative"]["status"] in ("scored", "constraint_failed"):
            log(
                f"[bench] {self.name} {instance.id} {provider} passed={passed} "
                f"craft={craft} source={deliverable.source}",
                ctx.verbosity,
                "normal",
            )
        return record

    # --- record helpers -----------------------------------------------------

    @staticmethod
    def _scoring(passed: Optional[bool], craft: Optional[float], reason: Optional[str]) -> Dict:
        excluded = reason is not None
        return {
            "passed": passed,
            "craft_score": craft,
            # A failed stated constraint is a real 0; an excluded run has no score.
            "final_score": None if excluded or craft is None else (craft if passed else 0.0),
            "excluded": excluded,
            "exclusion_reason": reason,
        }

    def _exclude(self, record: Dict, status: str, reason: str) -> Dict:
        record["creative"].update({"status": status, "reason": reason})
        record["scoring"] = self._scoring(passed=None, craft=None, reason=reason)
        return record

    def _model_failure(self, record: Dict, reason: str) -> Dict:
        """The agent delivered nothing: a model failure, not an excluded run.

        There is no artifact to judge, so no craft score exists and none is
        invented. The failed task stays visible in the record and in the ranking.
        """
        record["creative"].update({"status": "empty_output", "reason": reason})
        set_verdict(record, False, "creative_empty_output", {})
        record["scoring"] = self._scoring(passed=False, craft=None, reason=None)
        return record

    # --- ranking ------------------------------------------------------------

    def rank_results(self, records: Sequence[Dict]) -> List[str]:
        """Rank the setups that are comparable, and name the ones that are not.

        A setup is one scheduled attempt, keyed by the setup id the runner gave
        it, so a target that ran twice is two setups and neither borrows the
        other's hits. A setup is comparable only when it holds a judged score for
        every task in the run. A mean over a subset of the tasks is not a mean
        over the same work as the setup next to it, so an incomplete setup is
        listed with what it is missing instead of being ordered against complete
        ones. An excluded run and a model failure are both unscored, and are told
        apart in the list.
        """
        tasks = {record.get("case_id") for record in records if record.get("case_id")}
        setups: Dict[str, Dict] = {}
        for record in records:
            creative = record.get("creative") or {}
            key = record.get("setup") or (
                f"{record.get('provider', '?')}__{record.get('model', '?')}"
            )
            row = setups.setdefault(key, {"judged": {}, "unscored": []})
            status = creative.get("status", "unknown")
            craft = (record.get("scoring") or {}).get("craft_score")
            case_id = record.get("case_id", "?")
            if status in ("scored", "constraint_failed") and craft is not None:
                # One task is one hit: a second record for the same task in one
                # setup cannot raise the count or the mean.
                row["judged"].setdefault(case_id, (status, float(craft)))
            else:
                row["unscored"].append((case_id, status, creative.get("reason", "")))

        def _passed(row: Dict) -> int:
            return sum(1 for status, _craft in row["judged"].values() if status == "scored")

        def _mean(row: Dict) -> float:
            values = [craft for _status, craft in row["judged"].values()]
            return sum(values) / len(values) if values else 0.0

        def _complete(row: Dict) -> bool:
            return row["judged"].keys() >= tasks

        complete = sorted(
            (item for item in setups.items() if _complete(item[1])),
            key=lambda kv: (-_passed(kv[1]), -_mean(kv[1]), kv[0]),
        )
        incomplete = sorted(item for item in setups.items() if not _complete(item[1]))

        # The setup column is as wide as the longest id: cutting it short would
        # hide the `__2` that tells two attempts of one target apart.
        key_w = max([len("setup")] + [len(key) for key in setups])
        header = f"{'setup':{key_w}}{'passed':>8}{'mean craft':>12}"
        lines = [
            "",
            "Creative ranking (comparable setups only: a judged score for every task)",
            header,
            "-" * len(header),
        ]

        def _craft(row: Dict) -> str:
            # No judged run, no mean: a setup that scored nothing has no craft
            # score, and a 0.00 here would read as one.
            return f"{_mean(row):.2f}" if row["judged"] else "-"

        for key, row in complete:
            lines.append(f"{key:{key_w}}{_passed(row):>8}{_craft(row):>12}")
        if incomplete:
            lines += ["", "Not ranked (not comparable: the judged task set is incomplete)"]
            for key, row in incomplete:
                lines.append(
                    f"{key:{key_w}}  {len(row['judged'])}/{len(tasks)} judged, "
                    f"{_passed(row)} passed, mean craft {_craft(row)}"
                )
        for key, row in sorted(setups.items()):
            for case_id, status, reason in row["unscored"]:
                kind = "model failure" if status in self.model_failure_statuses else "excluded"
                lines.append(f"  {kind} {case_id} {key}: {status} — {reason}")
        return lines
