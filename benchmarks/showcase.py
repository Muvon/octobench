"""Showcase: one everyday request, several models, and what each of them made.

A case is a YAML file in configs/showcase/. A run hands the request to the stock tap
agent the case names, keeps the one thing it was asked to make (a page, a video, a
document or the conversation) and takes screenshots of it. Nothing here scores: the
checklist panel does (judges/checklist_judge.py), and no result is a pass or a fail.

The agent sees the request and the input files, and nothing else. The boxes, the answer
key and the case file never enter its container.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

import yaml

from benchmarks.base import apply_provider_result
from cli.main import resolve_provider_model, safe_id, write_text
from providers.factory import get_provider
from providers.octomind import _iter_jsonl_records
from runners.executor import (
    AUTH_ENV_KEYS,
    CASE_TIMEOUT_MARKER,
    CHATGPT_LOGIN,
    OCTOMIND_ASTRA_AUX_KEYS,
    DockerExecutor,
)

CASES_DIR = Path("configs/showcase")
SETTINGS_FILE = Path("configs/showcase.yaml")
CAPTURE_ASSETS = Path(__file__).resolve().parent / "assets" / "showcase"

PROVIDER = "octomind"
KINDS = ("page", "video", "document", "chat")
LANGS = ("en", "ru")
JUDGES_IN_PANEL = 3
PLAY_STEPS = frozenset({"wait", "shot", "press", "hold", "scroll", "slide"})

#: Larger deliverables cannot be shown on the website or sent to a judge.
MAX_FILE_BYTES = {"page": 5_000_000, "video": 64_000_000, "document": 200_000}
CAPTURE_TIMEOUT_S = 600
#: Ends everything in the container except its own `sleep infinity`, which keeps it running.
STOP_AGENT = (
    'for p in /proc/[0-9]*; do p=${p#/proc/}; [ "$p" -gt 1 ] && [ "$p" != "$$" ] '
    '&& [ "$(cat /proc/$p/comm 2>/dev/null)" != sleep ] && kill -9 "$p" 2>/dev/null; done; true'
)
#: A shorter value would match ordinary text when a deliverable is searched for keys.
MIN_SECRET_LENGTH = 12

#: Run states. Only the first two are results; the others are repeated by the next `run`.
DELIVERED = "delivered"
EMPTY = "empty"
INFRA_ERROR = "infra_error"
LEAKED = "leaked"
RESULT_STATES = (DELIVERED, EMPTY)


class CaseError(RuntimeError):
    """A case file or the settings file is wrong."""


@dataclass(frozen=True)
class Case:
    id: str
    agent: str
    kind: str
    file: Optional[str]
    timeout_minutes: int
    title: Dict[str, str]
    summary: Dict[str, str]
    ask: List[str]
    boxes: List[Dict[str, str]]
    inputs: Dict[str, str] = field(default_factory=dict)
    judge_notes: str = ""
    play: List[Dict] = field(default_factory=list)

    @property
    def task_version(self) -> str:
        """Changes when the agent would be given something else."""
        return _digest(
            [self.agent, self.kind, self.file, self.timeout_minutes, self.ask, self.inputs]
        )

    @property
    def checklist_version(self) -> str:
        """Changes when the judges would be asked something else."""
        return _digest([[(b["id"], b["en"]) for b in self.boxes], self.judge_notes])


def _digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------------------
# Settings and cases
# ---------------------------------------------------------------------------


class Variant(NamedTuple):
    """What is compared: one model at one reasoning effort."""

    model: str
    effort: str

    def __str__(self) -> str:
        return f"{self.model}@{self.effort}"


def default_effort(settings: Dict, models_cfg: Dict, model: str) -> str:
    """The effort octomind really uses for this model when nobody picks one."""
    levels = settings["efforts"].get(model)
    if not levels:
        raise CaseError(f"add the efforts of {model} to {SETTINGS_FILE}")
    wanted = models_cfg["models"][model].get("reasoning_effort", OCTOMIND_EFFORT)
    lower = [level for level in levels if EFFORTS.index(level) <= EFFORTS.index(wanted)]
    return lower[-1] if lower else levels[0]


def parse_variants(text: str, settings: Dict, models_cfg: Dict) -> List[Variant]:
    """`glm-5.4` is its default effort, `glm-5.4@high` one effort, `glm-5.4@all` each one."""
    variants: List[Variant] = []
    for name in filter(None, (part.strip() for part in text.split(","))):
        model, _, effort = name.partition("@")
        if model not in models_cfg["models"]:
            raise CaseError(f"unknown model {model!r}: see configs/models.yaml")
        default = default_effort(settings, models_cfg, model)
        levels = settings["efforts"][model]
        if effort == "all":
            # The default first: it is what the website compares between models.
            chosen = [default, *(level for level in levels if level != default)]
        else:
            chosen = [effort or default]
        if not set(chosen) <= set(levels):
            raise CaseError(f"{model} has no effort {effort!r}, only {levels}")
        variants += [Variant(model, level) for level in chosen]
    return list(dict.fromkeys(variants))


def load_settings(repo_root: Path) -> Dict:
    data = yaml.safe_load((repo_root / SETTINGS_FILE).read_text(encoding="utf-8"))
    expected = {"runs", "efforts", "image", "judges", "origin", "bucket"}
    if set(data) != expected:
        raise CaseError(f"{SETTINGS_FILE} must hold exactly {sorted(expected)}")
    for model, levels in data["efforts"].items():
        if not levels or levels != [level for level in EFFORTS if level in levels]:
            raise CaseError(f"{SETTINGS_FILE}: efforts of {model} must be some of {EFFORTS}")
    judges = data["judges"]
    if len(judges) != JUDGES_IN_PANEL or len({judge_vendor(j) for j in judges}) != JUDGES_IN_PANEL:
        raise CaseError(
            f"{SETTINGS_FILE}: judges must be {JUDGES_IN_PANEL} models from different makers"
        )
    if not isinstance(data["runs"], int) or data["runs"] < 1:
        raise CaseError(f"{SETTINGS_FILE}: runs must be a positive number")
    host = re.fullmatch(r"https://([a-z0-9.-]+)", data["origin"])
    if not host or host.group(1) == "octomind.run" or host.group(1).endswith(".octomind.run"):
        raise CaseError(f"{SETTINGS_FILE}: origin must be an https address outside octomind.run")
    return data


def load_cases(repo_root: Path, wanted: Optional[Sequence[str]] = None) -> List[Case]:
    cases = [load_case(path) for path in sorted((repo_root / CASES_DIR).glob("*.yaml"))]
    if not wanted:
        return cases
    by_id = {case.id: case for case in cases}
    unknown = [case_id for case_id in wanted if case_id not in by_id]
    if unknown:
        raise CaseError(f"unknown case(s) {unknown}; known: {sorted(by_id)}")
    return [by_id[case_id] for case_id in wanted]


def load_case(path: Path) -> Case:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    where = path.name
    allowed = set(Case.__dataclass_fields__) - {"id"}
    if not isinstance(data, dict) or set(data) - allowed:
        raise CaseError(f"{where}: unknown keys {sorted(set(data or {}) - allowed)}")
    data.setdefault("file", None)
    missing = [name for name in allowed - {"inputs", "judge_notes", "play"} if name not in data]
    if missing:
        raise CaseError(f"{where}: missing {sorted(missing)}")
    case = Case(id=path.stem, **data)

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", case.id):
        raise CaseError(f"{where}: the file name must be lowercase words joined by dashes")
    if case.kind not in KINDS:
        raise CaseError(f"{where}: kind must be one of {KINDS}")
    if (case.kind == "chat") != (case.file is None):
        raise CaseError(f"{where}: every kind except chat names the file the person asked for")
    if case.file and (
        Path(case.file).name != case.file or not any(case.file in a for a in case.ask)
    ):
        raise CaseError(f"{where}: file must be a plain name that the request asks for")
    for text in (case.title, case.summary):
        if set(text) != set(LANGS) or not all(text.values()):
            raise CaseError(f"{where}: title and summary need {LANGS}")
    if not case.ask or not all(isinstance(a, str) and a.strip() for a in case.ask):
        raise CaseError(f"{where}: ask must hold at least one message")
    if len(case.ask) > 1 and case.kind != "chat":
        raise CaseError(f"{where}: only a chat has more than one message")
    ids = [box.get("id") for box in case.boxes]
    if not ids or len(set(ids)) != len(ids):
        raise CaseError(f"{where}: boxes need unique ids")
    if any(set(box) != {"id", *LANGS} or not all(box.values()) for box in case.boxes):
        raise CaseError(f"{where}: every box needs id, en and ru")
    for name in case.inputs:
        if Path(name).name != name or name == case.file:
            raise CaseError(f"{where}: input {name!r} must be a plain file name")
    if case.play and case.kind != "page":
        raise CaseError(f"{where}: play steps belong to a page")
    if case.kind == "page" and not any("shot" in step for step in case.play):
        raise CaseError(f"{where}: a page needs play steps with at least one shot")
    for step in case.play:
        if set(step) - {"ms"} - PLAY_STEPS or len(set(step) & PLAY_STEPS) != 1:
            raise CaseError(f"{where}: play step {step} must use one of {sorted(PLAY_STEPS)}")
    return case


#: Maker of every model family in configs/models.yaml, spelled as OpenRouter does.
MODEL_VENDORS = {
    "beam": "reflection",
    "claude": "anthropic",
    "deepseek": "deepseek",
    "gemini": "google",
    "glm": "z-ai",
    "gpt": "openai",
    "grok": "x-ai",
    "inkling": "thinkingmachines",
    "kimi": "moonshotai",
    "mimo": "xiaomi",
    "minimax": "minimax",
    "mistral": "mistralai",
    "qwen": "qwen",
}


def model_vendor(model: str) -> str:
    family = re.match(r"[a-z]+", model)
    vendor = MODEL_VENDORS.get(family.group(0)) if family else None
    if vendor is None:
        raise CaseError(f"the maker of {model!r} is unknown: add its family to MODEL_VENDORS")
    return vendor


def judge_vendor(judge: str) -> str:
    vendor, _, name = judge.partition("/")
    if not name:
        raise CaseError(f"judge {judge!r} must be an OpenRouter id: vendor/model")
    _, at, effort = name.partition("@")
    if at and effort not in EFFORTS:
        raise CaseError(f"judge {judge!r}: the effort must be one of {EFFORTS}")
    return vendor


#: octomind's reasoning efforts, from least to most, and the one in its bench config.
EFFORTS = ["none", "low", "medium", "high", "xhigh", "max"]
OCTOMIND_EFFORT = "medium"
#: Environment key of each octomind provider. A `chatgpt:` model uses a login instead.
PROVIDER_KEYS = {
    "alibaba": "ALIBABA_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
    "google": "GEMINI_API_KEY",
    "isoquant": "ISOQUANT_API_KEY",
    "minimax": "MINIMAX_API_KEY",
    "moonshot": "MOONSHOT_API_KEY",
    "octohub": "OCTOHUB_API_KEY",
    "ollama": "OLLAMA_API_KEY",
    "openai": "OPENAI_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "zai": "ZAI_API_KEY",
}
#: Longest answer in tokens. These providers do not take "no limit": octolib puts 16,384 for
#: Isoquant, which cuts a page in half, Alibaba refuses the request, and MiniMax documents no
#: default. 131,072 is qwen4-max's documented maximum; Isoquant allows more.
EXPLICIT_LIMIT_PROVIDERS = ("alibaba", "isoquant", "minimax")
OUTPUT_LIMIT = 131_072
#: Web search of every agent: a provider of `capabilities/websearch` in octomind-tap.
WEB_SEARCH = "deepseek"
WEB_SEARCH_KEY = "DEEPSEEK_API_KEY"
#: What every run needs besides its model: web search, compression and the supervisor.
SHARED_KEYS = (WEB_SEARCH_KEY, *OCTOMIND_ASTRA_AUX_KEYS)


def model_auth(provider_model: str) -> str:
    """The one key, or the ChatGPT login, that this model is called with."""
    provider = provider_model.split(":")[0]
    if provider == "chatgpt":
        return CHATGPT_LOGIN
    if provider not in PROVIDER_KEYS:
        raise CaseError(f"add octomind provider {provider!r} to PROVIDER_KEYS")
    return PROVIDER_KEYS[provider]


def run_auth(provider_model: str) -> List[str]:
    """All a run may read. The agent browses the web and its work is published, so the
    judges' key and the keys of other models stay out of its container."""
    auth = model_auth(provider_model)
    return [auth, auth.replace("_API_KEY", "_API_URL"), *SHARED_KEYS]


# ---------------------------------------------------------------------------
# One run
# ---------------------------------------------------------------------------


def run_dir(out: Path, case_id: str, variant: Variant, number: int) -> Path:
    return out / case_id / safe_id(str(variant)) / f"r{number}"


def read_json(path: Path) -> Optional[Dict]:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def write_json(path: Path, data: Dict) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def write_run_config(source: Path, target: Path, provider_model: str, effort: str) -> None:
    """The bench config with the tested model as octomind's main model, and our web search.

    `--model` reaches only the session it starts. An agent that hands work to another
    agent starts it on the main model of the config, so without this copy a run of one
    model would contain the work of another.
    """
    text = source.read_text(encoding="utf-8")
    start = text.index("\n[model]\n") + 1
    following = re.search(r"^\[", text[start + 1 :], re.MULTILINE)
    end = start + 1 + following.start() if following else len(text)
    section = text[start:end]
    needs_limit = provider_model.split(":")[0] in EXPLICIT_LIMIT_PROVIDERS
    values = {
        "name": provider_model,
        "reasoning_effort": effort,
        # Both off: a page thought through and written in one answer needs more than 32,000
        # tokens or five minutes. The provider's own length limit applies, a stalled answer
        # still ends at stream_timeout_seconds, and a long run at the case's limit.
        "max_tokens": OUTPUT_LIMIT if needs_limit else 0,
        "request_timeout_seconds": 0,
        # Z.ai sends nothing while the model writes a file (its `tool_stream` is off unless
        # asked for). The longest answer, 65,536 tokens, takes about nine minutes.
        "stream_timeout_seconds": 600,
    }
    for key, value in values.items():
        section, count = re.subn(
            rf"^{key} = .*$", lambda _m: f"{key} = {json.dumps(value)}", section, flags=re.MULTILINE
        )
        if count != 1:
            raise RuntimeError(f"{source}: [model] must set {key} once, found {count}")
    text = text[:start] + section + text[end:]
    text, count = re.subn(
        r"^websearch = .*$", f"websearch = {json.dumps(WEB_SEARCH)}", text, flags=re.MULTILINE
    )
    if count != 1:
        raise RuntimeError(f"{source}: must set websearch once, found {count}")
    write_text(target, text)


def ready_config(config: Path, image: str) -> None:
    """Let the octomind of the image upgrade its config, then validate it.

    A newer octomind rewrites an older config when it starts. During a run it cannot:
    the config is a single mounted file, which cannot be replaced from the inside.
    """
    command = [
        "docker", "run", "--rm", "--network", "none",
        "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
        "-e", f"OCTOMIND_CONFIG_PATH=/config/{config.name}",
        "-v", f"{config.parent.resolve()}:/config",
        image, "octomind", "config", "--validate",
    ]  # fmt: skip
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"octomind refuses its config: {(done.stderr + done.stdout)[-500:]}")


def run_case(
    case: Case,
    variant: Variant,
    number: int,
    models_cfg: Dict,
    repo_root: Path,
    out: Path,
    image: str,
    tap: str,
) -> Dict:
    """Run one case once and capture what it made. Returns the saved record.

    `tap` is the octomind-tap commit the agents come from; it is kept with the result.
    """
    target = run_dir(out, case.id, variant, number)
    set_aside(target)
    workspace = target / "workspace"
    workspace.mkdir(parents=True)
    for name, text in case.inputs.items():
        write_text(workspace / name, text)

    model, effort = variant
    provider_model = resolve_provider_model(models_cfg, model, PROVIDER)
    config = target / "config" / "octomind.toml"
    write_run_config(repo_root / "configs/octomind/octomind.toml", config, provider_model, effort)

    record: Dict = {
        "case": case.id,
        "model": model,
        "provider_model": provider_model,
        "reasoning_effort": effort,
        "run": number,
        "agent": case.agent,
        "kind": case.kind,
        "task_version": case.task_version,
        "image": image,
        "tap": tap,
        "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": INFRA_ERROR,
        "reason": "",
        "timed_out": False,
        "turns": [],
    }
    container = f"obs-{safe_id(case.id)[:24]}-{uuid.uuid4().hex[:10]}"
    executor = DockerExecutor(
        image,
        workspace,
        workspace,
        config,
        container,
        mount_case=False,
        only_auth=run_auth(provider_model),
    )
    try:
        ready_config(config, image)
        version = executor.run(["octomind", "--version"])
        if version.exit_code != 0:
            raise RuntimeError(f"octomind does not start in {image}: {version.stderr.strip()}")
        record["octomind"] = version.stdout.split()[-1]
        _converse(case, record, executor, provider_model, effort, target / "logs")
        executor.case_timeout_s = None
        # Out of time ends our side of the call, not the agent: stop it before its files are read.
        executor.run(["sh", "-c", STOP_AGENT])
        # The agent works as root; without this the host user could not read or move its files.
        executor.run(
            ["chown", "-R", f"{os.getuid()}:{os.getgid()}", executor.container_workspace()]
        )
        _collect(case, record, workspace, target)
    except Exception as exc:  # isolation point: one broken run must not stop the campaign
        record["status"] = INFRA_ERROR
        record["reason"] = f"{type(exc).__name__}: {exc}"
    finally:
        executor.close()
    if record["status"] == DELIVERED:
        capture(case, record, target, image)
    write_json(target / "record.json", record)
    return record


def set_aside(target: Path) -> None:
    """Move an earlier attempt out of the way instead of deleting it."""
    if target.exists():
        target.rename(target.with_name(f"{target.name}.old-{int(time.time())}"))


def _converse(
    case: Case,
    record: Dict,
    executor: DockerExecutor,
    provider_model: str,
    effort: str,
    logs: Path,
) -> None:
    provider = get_provider(PROVIDER)
    session = f"obs-{safe_id(case.id)}-{uuid.uuid4().hex[:12]}"
    deadline = time.monotonic() + case.timeout_minutes * 60
    for index, message in enumerate(case.ask):
        executor.case_timeout_s = max(1, int(deadline - time.monotonic()))
        result = provider.run_task(
            prompt=message,
            workdir=executor.container_workspace(),
            provider_model=provider_model,
            session_name=session,
            executor=executor,
            resume_session_id=session if index else None,
            reasoning_effort=effort,
            stock_role=case.agent,
        )
        turn: Dict = {"ask": message}
        # Tokens and time only: they leave out the agents this one started, so no price
        # is worked out from them.
        apply_provider_result(turn, result, None)
        turn["reply"] = whole_reply(result.raw_output or "")
        record["turns"].append(turn)
        record["cost_usd"] = session_cost(result.raw_output or "")
        write_text(logs / f"turn-{index + 1}.jsonl", result.raw_output or "")
        write_text(logs / f"turn-{index + 1}.stderr.log", result.stderr or "")
        if CASE_TIMEOUT_MARKER in (result.stderr or ""):
            # Running out of time is the model's own result: what it saved still counts.
            record["timed_out"] = True
            break
        if result.exit_code != 0:
            raise RuntimeError(
                f"octomind exited with code {result.exit_code} on message {index + 1}: "
                f"{(result.stderr or '').strip()[-300:]}"
            )
    record["seconds"] = round(sum(turn["result"]["elapsed_ms"] for turn in record["turns"]) / 1000)


def whole_reply(stream: str) -> str:
    """Everything the agent said in one turn, as the person would have read it.

    The provider keeps only the last message, and that can be a short note that follows
    the real answer.
    """
    said = [
        event.get("content")
        for event in _iter_jsonl_records(stream)
        if event.get("type") == "assistant"
    ]
    return "\n\n".join(text.strip() for text in said if isinstance(text, str) and text.strip())


def session_cost(stream: str) -> Optional[float]:
    """What octomind says the session has cost so far, in USD, or None when it does not say.

    octomind's own total holds the main model, the agents it started, compression and the
    supervisor, and it keeps growing over the messages of one session. Zero means that
    octomind has no price for the model, not that the run was free.
    """
    events = [event for event in _iter_jsonl_records(stream) if event.get("type") == "cost"]
    total = events[-1].get("session_cost") if events else None
    return round(float(total), 4) if total else None


def session_tokens(stream: str) -> Optional[Dict[str, int]]:
    """Tokens of the session so far, for the same work as `session_cost`: compression and the
    supervisor (`aux`) are included. None when octomind does not say."""
    events = [event for event in _iter_jsonl_records(stream) if event.get("type") == "cost"]
    if not events or not events[-1].get("session_tokens"):
        return None
    count = {name: int(value) for name, value in events[-1].items() if name.endswith("_tokens")}
    return {
        "input": count["input_tokens"]
        + count.get("cache_write_tokens", 0)
        + count.get("aux_input_tokens", 0),
        "cached": count.get("cache_read_tokens", 0),
        "output": count["output_tokens"] + count.get("aux_output_tokens", 0),
        "thinking": count.get("reasoning_tokens", 0),
    }


def find_deliverable(workspace: Path, name: str) -> Tuple[Optional[Path], str]:
    """The file the person asked for, or the reason it is not there.

    It counts when it sits in a subfolder, as long as there is only one: the person
    would find it too. Copies of one file are one file. Two different candidates are a
    guess, and nothing is guessed here.
    """
    exact = workspace / name
    if exact.is_file() and not exact.is_symlink():
        return exact, ""
    found = [
        path
        for path in workspace.rglob(name)
        if path.is_file()
        and not path.is_symlink()
        and not any(
            p.startswith(".") or p == "node_modules" for p in path.relative_to(workspace).parts
        )
    ]
    if len({hashlib.sha256(path.read_bytes()).digest() for path in found}) == 1:
        return found[0], ""
    return (
        None,
        f"{name} was not saved" if not found else f"{len(found)} different {name} files were saved",
    )


def _collect(case: Case, record: Dict, workspace: Path, target: Path) -> None:
    delivered = target / "deliverable"
    delivered.mkdir()
    if case.kind == "chat":
        chat = []
        for turn in record["turns"]:
            chat.append({"from": "user", "text": turn["ask"]})
            chat.append({"from": "agent", "text": turn["reply"]})
        if len(record["turns"]) < len(case.ask) or not all(m["text"].strip() for m in chat):
            record.update(status=EMPTY, reason="a message was left without a reply")
            return
        write_json(delivered / "chat.json", {"chat": chat})
        name = "chat.json"
    else:
        path, reason = find_deliverable(workspace, case.file)
        if path is not None and path.stat().st_size == 0:
            path, reason = None, f"{case.file} is empty"
        if path is not None and path.stat().st_size > MAX_FILE_BYTES[case.kind]:
            path, reason = None, f"{case.file} is larger than {MAX_FILE_BYTES[case.kind]:,} bytes"
        if path is None:
            record.update(status=EMPTY, reason=reason)
            return
        shutil.copyfile(path, delivered / case.file)
        name = case.file
    leaked = leaked_keys((delivered / name).read_bytes())
    if leaked:
        # Neither shown nor sent to a judge.
        record.update(status=LEAKED, reason=f"the result contains the value of {', '.join(leaked)}")
        return
    record.update(status=DELIVERED, deliverable=name)


def leaked_keys(data: bytes) -> List[str]:
    """Names of the provider keys whose values appear in what the agent made."""
    return [
        name
        for name in AUTH_ENV_KEYS
        if name.endswith("_KEY")
        and len(os.environ.get(name, "")) >= MIN_SECRET_LENGTH
        and os.environ[name].encode("utf-8") in data
    ]


# ---------------------------------------------------------------------------
# Screenshots, recordings and measured facts
# ---------------------------------------------------------------------------


def capture(case: Case, record: Dict, target: Path, image: str) -> None:
    """Open the deliverable in a browser that has no network and take pictures of it.

    The files were written by a model, so they are opened in their own container, without
    keys and without network. A failure here is ours, never the model's: the run keeps
    its result and `capture` can be repeated.
    """
    shots = target / "capture"
    if shots.exists():
        shutil.rmtree(shots)
    shots.mkdir()
    write_json(
        target / "capture-job.json",
        {"kind": case.kind, "file": record["deliverable"], "play": case.play},
    )
    name = f"obs-capture-{uuid.uuid4().hex[:10]}"
    command = [
        "docker", "run", "--rm", "--init", "--name", name, "--network", "none",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--memory", "4g", "--shm-size", "1g",
        "--user", f"{os.getuid()}:{os.getgid()}", "-e", "HOME=/tmp",
        "-v", f"{(target / 'deliverable').resolve()}:/in:ro",
        "-v", f"{(target / 'capture-job.json').resolve()}:/job.json:ro",
        "-v", f"{CAPTURE_ASSETS}:/capture:ro",
        "-v", f"{shots.resolve()}:/out",
        image, "node", "/capture/capture.mjs",
    ]  # fmt: skip
    record.pop("capture_error", None)
    try:
        done = subprocess.run(
            command, capture_output=True, text=True, timeout=CAPTURE_TIMEOUT_S, check=False
        )
        error = done.stderr.strip()[-2000:] if done.returncode else ""
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, check=False)
        error = f"the capture did not finish in {CAPTURE_TIMEOUT_S} s"
    facts = read_json(shots / "capture.json")
    if error or facts is None:
        record["capture_error"] = error or "the capture wrote no facts"
    else:
        record["capture"] = facts
