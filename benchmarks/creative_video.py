"""CreativeVideoAdapter: the opt-in rendered-short track for the stock producer role.

One natural brief goes to the stock Octomind producer, which keeps its own
prompt and its own tools. The only thing the harness changes is which provider
serves one capability: image-gen is served by a per-run bridge to a harness
broker, so the agent can generate a first frame and up to three takes without
ever holding the generator credential or being able to reach the service itself.

What the harness guarantees, in order:

- The generator key stays in this process. The container gets a UNIX socket and
  a stdio MCP bridge; the broker accepts only a prompt and the id of a first
  frame this run generated.
- The broker counts every accepted call before it makes it, so the profile's
  budget is enforced by the harness and not by the agent's good intentions.
- A deliverable is a take this run generated, byte for byte. Candidate takes
  are not deliverables; a file the agent edited, replaced or linked is not one
  either. The selected take is sealed into a directory the container cannot
  reach, and the judge reads that copy.
- A run whose generator path was never offered to the agent, or whose pinned
  route was refused, is a harness error and is never scored. A compared run
  also refuses to start without a smoke receipt for the same pins and image.

The craft score is the video panel's alone, on independent dimensions. A file
that misses what the brief states (one playable file, about five seconds,
portrait) is a model failure with its measured numbers; nothing is excluded
for being inconvenient.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import yaml

from benchmarks.base import (
    BenchmarkAdapter,
    Instance,
    RunContext,
    apply_provider_result,
    base_record,
    make_executor,
    set_verdict,
)
from benchmarks.creative import CreativeAdapter, _named_labels, _session_name
from benchmarks.wan_broker import IMAGE, VIDEO, Budget, GenerationBroker
from benchmarks.wan_generator import WanClient, WanWire
from cli.main import log, write_text
from providers.factory import get_provider
from runners.executor import DEFAULT_CACHE_ROOT, DockerExecutor

#: Creative tracks run on Octomind only, through its stock tap roles.
CREATIVE_PROVIDER = "octomind"
#: The developer agent is the one with the coding prompt and the tool allowlist.
DEVELOPER_ROLE = "developer"

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS = Path(__file__).resolve().parent / "assets" / "creator_video"

#: The generator credential, read from the harness environment only.
KEY_ENV = "OCTOBENCH_WAN_API_KEY"
FFPROBE_ENV = "OCTOBENCH_FFPROBE"

#: The per-run bridge: one directory, mounted read-only, holding the stdio MCP
#: bridge and the broker's socket.
BRIDGE_MOUNT = "/ob-wan"
BRIDGE_SCRIPT = "wan_bridge.py"
BRIDGE_SOCKET = "broker.sock"
#: The capability the stock producer already requires, and the provider file
#: that serves it for one run.
CAPABILITY = "image-gen"
CAPABILITY_PROVIDER = "octobench-wan"
CAPABILITY_FILE = "image-gen-octobench-wan.toml"
#: The config overlay that names the provider. octomind's `-c` override can
#: only replace a key the merged config already has (config/loading.rs), and
#: the bench config does not name image-gen, so the per-run overlay declares
#: it and the command line states the selection.
CONFIG_OVERLAY = "octobench-wan.toml"
CONFIG_OVERLAY_MOUNT = "/cfg/octobench-wan.toml"
CONFIG_OVERLAY_TEXT = f'[capabilities]\n{CAPABILITY} = "{CAPABILITY_PROVIDER}"\n'

VIDEO_SUFFIXES = frozenset({".mp4", ".mov", ".m4v", ".webm", ".mkv"})
#: Bounds on the workspace scan. Exceeding one rejects the run instead of
#: guessing which file was meant.
MAX_SCAN_DEPTH = 8
MAX_SCAN_DIRS = 200
MAX_SCAN_FILES = 2000
MAX_TAKE_BYTES = 64 * 1024 * 1024

CHECK_SINGLE_TAKE = "single_delivered_take"


class CaptureError(RuntimeError):
    """The workspace or the delivered file could not be read."""


class SelectionError(RuntimeError):
    """The delivered take cannot be identified with certainty."""


class NoDelivery(SelectionError):
    """The agent finished and no take of this run is in the workspace."""


class AmbiguousDelivery(SelectionError):
    """More than one take could be the deliverable, or none is named."""


class NotAGeneratorTake(SelectionError):
    """The agent points at a video this run did not generate unchanged."""


class HarnessError(RuntimeError):
    """A precondition of the track is unmet: stop before any compared round."""


@dataclass(frozen=True)
class SelectedTake:
    take: Dict
    path: str
    considered: Tuple[str, ...]


# --------------------------------------------------------------------------- #
# Deliverable capture
# --------------------------------------------------------------------------- #


def _digest_file(path: str) -> Tuple[str, int]:
    """(sha256, size) of one regular file, read without following a symlink.

    A file larger than a take can be gets no digest: it cannot be one, and
    reading it would only cost time.
    """
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        handle = os.open(path, flags)
    except OSError as exc:
        raise CaptureError(
            f"a workspace file could not be opened: {exc.strerror or type(exc).__name__}"
        ) from None
    digest = hashlib.sha256()
    size = 0
    with os.fdopen(handle, "rb") as stream:
        while True:
            chunk = stream.read(1 << 20)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_TAKE_BYTES:
                return "", size
            digest.update(chunk)
    return digest.hexdigest(), size


def scan_workspace(workspace: Path) -> List[Tuple[str, str, int]]:
    """(relative path, sha256, size) of every regular file; symlinks are skipped.

    Only video files are hashed, because only a video can be the deliverable.
    """
    root = str(workspace)
    found: List[Tuple[str, str, int]] = []
    stack = [(Path(root), 0)]
    directories = 0
    while stack:
        current, depth = stack.pop()
        try:
            entries = list(os.scandir(current))
        except OSError as exc:
            raise CaptureError(
                f"the workspace could not be read: {exc.strerror or type(exc).__name__}"
            ) from None
        for entry in entries:
            if entry.is_symlink():
                continue
            if entry.is_dir(follow_symlinks=False):
                directories += 1
                if directories > MAX_SCAN_DIRS:
                    raise CaptureError(f"workspace holds more than {MAX_SCAN_DIRS} directories")
                if depth + 1 > MAX_SCAN_DEPTH:
                    raise CaptureError(f"workspace is deeper than {MAX_SCAN_DEPTH} directories")
                stack.append((Path(entry.path), depth + 1))
                continue
            if not entry.is_file(follow_symlinks=False):
                continue
            if len(found) >= MAX_SCAN_FILES:
                raise CaptureError(f"workspace holds more than {MAX_SCAN_FILES} files")
            relative = os.path.relpath(entry.path, root).replace(os.sep, "/")
            if Path(entry.name).suffix.lower() in VIDEO_SUFFIXES:
                digest, size = _digest_file(entry.path)
            else:
                digest, size = "", entry.stat(follow_symlinks=False).st_size
            found.append((relative, digest, size))
    found.sort()
    return found


def select_take(
    files: Sequence[Tuple[str, str, int]], final_message: str, takes: Sequence[Dict]
) -> SelectedTake:
    """Pick the take the agent delivered, or reject the run.

    A take is identified by the digest the broker recorded, never by its name:
    an agent that copies, renames or re-encodes a take has not delivered it.
    Four rules, and nothing else:

    - the final message names exactly one take: that take is the deliverable,
      because the agent said which one it picked;
    - the final message names a video that is not a take of this run: the
      deliverable is not a generated take, which is a model failure;
    - the message names no video and the workspace holds exactly one take: that
      take is the deliverable;
    - anything else is ambiguous or absent, and the run is rejected.
    """
    by_digest = {take["sha256"]: take for take in takes}
    digests = {relative: digest for relative, digest, _size in files}
    labels = [f"file:{relative}" for relative, _digest, _size in files]
    named = set(_named_labels(final_message or "", labels)) if final_message else set()
    named_files = [relative for relative, _digest, _size in files if f"file:{relative}" in named]
    named_takes = [relative for relative in named_files if digests[relative] in by_digest]
    named_other = [
        relative
        for relative in named_files
        if digests[relative] not in by_digest
        and Path(relative).suffix.lower() in VIDEO_SUFFIXES
    ]
    present = [relative for relative, digest, _size in files if digest in by_digest]
    considered = tuple(
        f"file:{relative}"
        for relative in named_files
        if digests[relative] in by_digest or Path(relative).suffix.lower() in VIDEO_SUFFIXES
    ) or tuple(f"file:{relative}" for relative in present)

    distinct_named = {digests[relative] for relative in named_takes}
    if len(distinct_named) > 1 or (distinct_named and named_other):
        raise AmbiguousDelivery(
            "the final message names more than one video: "
            + ", ".join(named_takes + named_other)
        )
    if distinct_named:
        relative = named_takes[0]
        return SelectedTake(by_digest[digests[relative]], relative, considered)
    if named_other:
        raise NotAGeneratorTake(
            "the final message names a video this run did not generate unchanged: "
            + ", ".join(named_other)
        )
    # Auto-saved generator candidates aren't a submission. A named candidate
    # or an unchanged copy the agent placed elsewhere is a submission.
    present = [relative for relative in present if relative not in {t.get("file") for t in takes}]
    distinct_present = {digests[relative] for relative in present}
    if not distinct_present:
        raise NoDelivery(
            "no take of this run is in the workspace"
            + (f" (the final message names {', '.join(named_files)})" if named_files else "")
        )
    if len(distinct_present) > 1:
        raise AmbiguousDelivery(
            f"the workspace holds {len(distinct_present)} takes and the final message names none"
        )
    relative = present[0]
    return SelectedTake(by_digest[digests[relative]], relative, considered)


def seal_take(workspace: Path, relative: str, expected_sha256: str, evidence_dir: Path) -> Path:
    """Copy the delivered take into the evidence directory, digest checked.

    The copy is read without following a symlink and is verified against the
    digest the selection saw, so a file swapped between the two reads is caught
    instead of sealed. The judge reads the sealed copy, never the workspace.
    """
    source = workspace / relative
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        handle = os.open(str(source), flags)
    except OSError as exc:
        raise CaptureError(
            f"the delivered file could not be opened: {exc.strerror or type(exc).__name__}"
        ) from None
    digest = hashlib.sha256()
    chunks: List[bytes] = []
    size = 0
    with os.fdopen(handle, "rb") as stream:
        while True:
            chunk = stream.read(1 << 20)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_TAKE_BYTES:
                raise CaptureError(f"the delivered file is larger than {MAX_TAKE_BYTES} bytes")
            digest.update(chunk)
            chunks.append(chunk)
    if digest.hexdigest() != expected_sha256:
        raise CaptureError("the delivered file changed while the run was being read")
    sealed = evidence_dir / "deliverable.mp4"
    sealed.write_bytes(b"".join(chunks))
    os.chmod(sealed, 0o600)
    return sealed


def pins_digest(pins: Dict) -> str:
    return hashlib.sha256(
        json.dumps(pins, sort_keys=True, ensure_ascii=True).encode("utf-8")
    ).hexdigest()


def _attempt_summary(records: Sequence[Dict]) -> List[Dict]:
    """The ledger's attempts without the prompts, which stay in the ledger."""
    kept = (
        "kind",
        "id",
        "model",
        "status",
        "elapsed_s",
        "file",
        "sha256",
        "bytes",
        "duration_s",
        "width",
        "height",
        "first_frame_id",
        "error",
        "code",
    )
    return [
        {key: record[key] for key in kept if key in record}
        for record in records
        if record.get("event") == "attempt"
    ]


# --------------------------------------------------------------------------- #
# Adapter
# --------------------------------------------------------------------------- #


class CreativeVideoAdapter(BenchmarkAdapter):
    engine = "creative_video"
    #: The adapter scores its own records: the craft result must not be blended
    #: with an efficiency score, and an unscorable run must stay unscored.
    owns_scoring = True
    #: Statuses that are the model's failure rather than an excluded run.
    model_failure_statuses = ("empty_output", "not_a_take", "brief_missed")

    def __init__(self, config: Dict):
        super().__init__(config)
        if self.config.get("source", "inline") != "inline":
            raise RuntimeError("creative_video: only the inline source is supported")
        self.run_judge_flag: bool = bool(self.config.get("run_judge", True))
        judge_section = self.config.get("judge") or {}
        self.judge_video_cfg: Dict = dict(judge_section.get("video") or {})
        rows = self.config.get("instances") or []
        if not rows:
            raise RuntimeError("creative_video: the config defines no instances")
        self._tasks = [self._task(index, row) for index, row in enumerate(rows)]
        ids = [task.id for task in self._tasks]
        if len(set(ids)) != len(ids):
            raise RuntimeError("creative_video: duplicate instance ids")

    @property
    def stock_roles(self) -> List[str]:
        """The stock tap roles this track measures, in task order, without repeats."""
        return list(dict.fromkeys(task.meta["role"] for task in self._tasks))

    # --- loading ------------------------------------------------------------

    def _task(self, index: int, row: Dict) -> Instance:
        task_id = str(row.get("id") or "").strip()
        role = str(row.get("role") or "").strip()
        profile_path = str(row.get("profile") or "").strip()
        if not task_id or not role or not profile_path:
            raise RuntimeError(
                "creative_video: every instance needs an id, a role and a profile"
            )
        if role.split(":")[0] == DEVELOPER_ROLE:
            raise RuntimeError(
                f"creative_video: {task_id} names the developer agent; creative tracks run a "
                "stock writer/producer role"
            )
        profile = self._profile(task_id, profile_path)
        prompt = str(profile.get("user_ask") or "").strip()
        if not prompt:
            raise RuntimeError(f"creative_video: {task_id} has a profile without a user_ask")
        wire = self._wire(task_id, profile)
        checks = [self._check(task_id, prompt, spec) for spec in (row.get("checks") or [])]
        if not checks:
            raise RuntimeError(f"creative_video: {task_id} has no checks")
        dimensions = CreativeAdapter._dimensions(task_id, row.get("dimensions") or [])
        self._check_dimensions(task_id, profile, dimensions)
        budget = self._budget(task_id, profile)
        smoke = profile.get("smoke") or {}
        receipt = str(smoke.get("receipt") or "").strip()
        if not receipt:
            raise RuntimeError(f"creative_video: {task_id} has a profile without a smoke receipt path")
        pins = profile["pins"]
        return Instance(
            id=task_id,
            prompt=prompt,
            rubric="\n".join(f"{d['name']}: {d['cue']}" for d in dimensions),
            meta={
                "domain": self.domain,
                "track": str(row.get("track") or ""),
                "role": role,
                "checks": checks,
                "dimensions": dimensions,
                "wire": wire,
                "budget": budget,
                "pins_sha256": pins_digest(pins),
                "smoke_receipt": receipt,
            },
            raw=row,
        )

    @staticmethod
    def _profile(task_id: str, profile_path: str) -> Dict:
        path = REPO_ROOT / profile_path
        try:
            with open(path, encoding="utf-8") as handle:
                profile = yaml.safe_load(handle)
        except OSError as exc:
            raise RuntimeError(
                f"creative_video: {task_id} profile {profile_path} cannot be read: {exc.strerror}"
            ) from None
        except yaml.YAMLError as exc:
            raise RuntimeError(f"creative_video: {task_id} profile {profile_path} is not YAML: {exc}") from None
        if not isinstance(profile, dict):
            raise RuntimeError(f"creative_video: {task_id} profile {profile_path} is not a mapping")
        if str(profile.get("profile") or "") != task_id:
            raise RuntimeError(
                f"creative_video: {task_id} profile {profile_path} names itself "
                f"{profile.get('profile')!r}"
            )
        return profile

    @staticmethod
    def _wire(task_id: str, profile: Dict) -> WanWire:
        pins = profile.get("pins")
        if not isinstance(pins, dict):
            raise RuntimeError(f"creative_video: {task_id} has a profile without pins")
        try:
            wire = WanWire.from_pins(pins)
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError(f"creative_video: {task_id} has incomplete pins: {exc}") from None
        # The prose half of the profile must say what the machine half sends.
        desired = profile.get("desired_common_settings") or {}
        first = desired.get("first_frame") or {}
        video = desired.get("video") or {}
        mismatches = [
            name
            for name, stated, sent in (
                ("first_frame.model", first.get("model"), wire.image_model),
                ("first_frame.size", str(first.get("size")), wire.image_size),
                ("first_frame.n", first.get("n"), wire.image_n),
                ("first_frame.watermark", first.get("watermark"), wire.image_watermark),
                ("video.model", video.get("model"), wire.video_model),
                ("video.duration_s", video.get("duration_s"), wire.video_duration_s),
                ("video.resolution", video.get("resolution"), wire.video_resolution),
                ("video.ratio", video.get("ratio"), wire.video_ratio),
            )
            if stated != sent
        ]
        if mismatches:
            raise RuntimeError(
                f"creative_video: {task_id} pins disagree with desired_common_settings on "
                + ", ".join(mismatches)
            )
        return wire

    @staticmethod
    def _budget(task_id: str, profile: Dict) -> Dict[str, int]:
        budget = profile.get("budget") or {}
        try:
            limits = {
                "first_frame_calls_max": int(budget["first_frame_calls_max"]),
                "video_takes_max": int(budget["video_takes_max"]),
                "generation_calls_max": int(budget["generation_calls_max"]),
            }
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError(f"creative_video: {task_id} has an incomplete budget: {exc}") from None
        if any(value < 1 for value in limits.values()):
            raise RuntimeError(f"creative_video: {task_id} has a budget below one call")
        return limits

    @staticmethod
    def _check(task_id: str, prompt: str, spec: Dict) -> Dict:
        if spec.get("type") != CHECK_SINGLE_TAKE:
            raise RuntimeError(
                f"creative_video: {task_id} has unknown check type {spec.get('type')!r}"
            )
        stated = str(spec.get("stated") or "").strip()
        if not stated:
            raise RuntimeError(f"creative_video: {task_id} has a check with no 'stated' brief phrase")
        if " ".join(stated.split()) not in " ".join(prompt.split()):
            raise RuntimeError(
                f"creative_video: {task_id} checks {stated!r}, which its brief does not state"
            )
        return dict(spec)

    @staticmethod
    def _check_dimensions(task_id: str, profile: Dict, dimensions: Sequence[Dict]) -> None:
        """The rubric in the config must be the one the frozen profile names."""
        judging = profile.get("judging") or {}
        # A profile writes each dimension as "name: cue", which YAML reads as a
        # one-key mapping; a quoted entry is read as the string itself.
        named = [
            str(next(iter(entry)) if isinstance(entry, dict) else entry).split(":", 1)[0].strip()
            for entry in (judging.get("creative_dimensions") or [])
        ]
        configured = [dimension["name"] for dimension in dimensions]
        if sorted(named) != sorted(configured):
            raise RuntimeError(
                f"creative_video: {task_id} rubric {configured} is not the profile's {named}"
            )

    def load_instances(self, limit=None, split=None, instance_id=None) -> List[Instance]:
        instances = list(self._tasks)
        if instance_id:
            instances = [i for i in instances if i.id == instance_id]
        if limit:
            instances = instances[:limit]
        return instances

    # --- preflight ----------------------------------------------------------

    def _judge_cfg(self, ctx: RunContext) -> Dict:
        judge_meta = dict(ctx.judge_cfg)
        judge_meta["video"] = dict(self.judge_video_cfg)
        return judge_meta

    def _preflight(self, instance: Instance, ctx: RunContext) -> Dict:
        """Everything a round needs, checked before the agent is started."""
        api_key = os.environ.get(KEY_ENV, "").strip()
        if not api_key:
            raise HarnessError(
                f"{KEY_ENV} is not set: the generator credential is read by the harness "
                "process and is never forwarded to the container"
            )
        ffprobe = shutil.which(os.environ.get(FFPROBE_ENV, "").strip() or "ffprobe")
        if not ffprobe:
            raise HarnessError(
                f"ffprobe is not available: put it on PATH or set {FFPROBE_ENV} to its path"
            )
        tap = Path(os.environ.get("OCTOMIND_TAP_CACHE") or (DEFAULT_CACHE_ROOT / "tap")).expanduser()
        if not (tap / "capabilities" / CAPABILITY).is_dir():
            raise HarnessError(
                f"the staged tap at {tap} has no capabilities/{CAPABILITY} directory, so the "
                "per-run provider file cannot be mounted into it (run scripts/prepare_caches.sh)"
            )
        for asset in (CAPABILITY_FILE, BRIDGE_SCRIPT):
            if not (ASSETS / asset).is_file():
                raise HarnessError(f"the per-run asset {asset} is missing from {ASSETS}")
        judge_settings = None
        if self.run_judge_flag:
            from judges.video_judge import VideoJudgeError, preflight_video

            try:
                judge_settings = preflight_video(self._judge_cfg(ctx))
            except VideoJudgeError as exc:
                raise HarnessError(f"the video judge is not ready: {exc}") from None
        if not ctx.smoke:
            self._require_receipt(instance, ctx)
        return {"api_key": api_key, "ffprobe": ffprobe, "judge": judge_settings}

    def _require_receipt(self, instance: Instance, ctx: RunContext) -> None:
        path = ctx.repo_root / instance.meta["smoke_receipt"]
        if not path.is_file():
            raise HarnessError(
                f"no smoke receipt at {path}: run the smoke command in docs/CREATOR_BASELINE.md "
                "for this profile before a compared round"
            )
        try:
            receipt = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise HarnessError(f"the smoke receipt at {path} cannot be read: {exc}") from None
        if (
            receipt.get("judge_status") != "scored"
            or receipt.get("profile") != instance.id
            or receipt.get("pins_sha256") != instance.meta["pins_sha256"]
            or receipt.get("image") != ctx.image
        ):
            raise HarnessError(
                f"the smoke receipt at {path} is for another profile, pins or agent image; "
                "run the smoke again for this configuration"
            )

    # --- running ------------------------------------------------------------

    def run_instance(self, instance: Instance, target: Dict[str, str], ctx: RunContext, out_dir: Path) -> Dict:
        provider = target["provider"]
        record = base_record(instance, target, ctx, self.name)
        # The setup id is the directory the runner scheduled this attempt under.
        record["setup"] = Path(out_dir).name
        record["judge"] = {"score": None}
        record["creative"] = {"status": "pending", "reason": ""}
        record["scoring"] = self._scoring(passed=None, craft=None, reason=None)
        record["render"] = {
            "profile": instance.id,
            "pins_sha256": instance.meta["pins_sha256"],
            "smoke": bool(ctx.smoke),
        }

        executor = None
        broker = None
        bridge_tmp = None
        try:
            workspace = out_dir / "workspace"
            if workspace.exists():
                shutil.rmtree(workspace)
            workspace.mkdir(parents=True, exist_ok=True)
            logs = out_dir / "logs"
            logs.mkdir(parents=True, exist_ok=True)
            evidence = out_dir / "evidence"
            evidence.mkdir(parents=True, exist_ok=True)
            os.chmod(evidence, 0o700)

            if provider != CREATIVE_PROVIDER:
                # Fail closed before any work: this track measures the stock
                # Octomind producer, and no other client can uphold that.
                return self._exclude(
                    record,
                    "refused",
                    f"creative tracks run on {CREATIVE_PROVIDER} only, not {provider!r}",
                )
            if ctx.executor_kind != "docker":
                return self._exclude(
                    record,
                    "refused",
                    "the rendered-short track runs in Docker only: the agent must not share a "
                    "machine with the generator credential",
                )
            try:
                ready = self._preflight(instance, ctx)
            except HarnessError as exc:
                return self._exclude(record, "harness_error", str(exc))

            wire = instance.meta["wire"]
            budget = Budget(**instance.meta["budget"])
            client = WanClient(wire, ready["api_key"])
            # A UNIX socket has a short pathname limit, unlike a results directory.
            bridge_tmp = tempfile.TemporaryDirectory(prefix="ob-wan-", dir="/tmp")
            bridge_dir = Path(bridge_tmp.name)
            # Mount an existing directory in the read-only tap, not a new file
            # below it (runc cannot create a missing mountpoint there).
            providers_dir = bridge_dir / "capability"
            tap = Path(os.environ.get("OCTOMIND_TAP_CACHE") or (DEFAULT_CACHE_ROOT / "tap"))
            shutil.copytree(tap.expanduser() / "capabilities" / CAPABILITY, providers_dir)
            shutil.copy2(ASSETS / CAPABILITY_FILE, providers_dir / f"{CAPABILITY_PROVIDER}.toml")
            shutil.copy2(ASSETS / BRIDGE_SCRIPT, bridge_dir / BRIDGE_SCRIPT)
            os.chmod(bridge_dir / BRIDGE_SCRIPT, 0o755)
            overlay = out_dir / CONFIG_OVERLAY
            write_text(overlay, CONFIG_OVERLAY_TEXT)

            executor = make_executor(
                ctx,
                workspace,
                workspace,
                instance.id,
                provider,
                extra_mounts=[
                    (bridge_dir, BRIDGE_MOUNT, "ro"),
                    (overlay, CONFIG_OVERLAY_MOUNT, "ro"),
                    (
                        providers_dir,
                        f"{DockerExecutor.TAP}/capabilities/{CAPABILITY}",
                        "ro",
                    ),
                ],
            )
            broker = GenerationBroker(
                client=client,
                wire=wire,
                budget=budget,
                workspace=bridge_dir,
                ledger_path=evidence / "generation-ledger.jsonl",
                socket_path=bridge_dir / BRIDGE_SOCKET,
                ffprobe=ready["ffprobe"],
            )
            broker.start()
            try:
                pr = get_provider(provider).run_task(
                    prompt=instance.prompt,
                    workdir=executor.container_workspace(),
                    provider_model=target["provider_model"],
                    session_name=_session_name(instance.id),
                    executor=executor,
                    stock_role=instance.meta["role"],
                    config_overrides=[f"capabilities.{CAPABILITY}={CAPABILITY_PROVIDER}"],
                )
            finally:
                broker.stop()

            write_text(logs / "brief.txt", instance.prompt)
            write_text(logs / "provider.stdout.log", pr.stdout or "")
            write_text(logs / "provider.stderr.log", pr.stderr or "")
            write_text(logs / "provider.raw.jsonl", pr.raw_output or "")
            pricing = ctx.models_cfg.get("models", {}).get(target["benchmark_model"], {}).get(
                "pricing"
            )
            apply_provider_result(record, pr, pricing)

            # No agent process may race host-side capture.
            capture_root = executor.workspace_host_path()
            executor.close()
            executor = None
            ledger = broker.records
            attempts = _attempt_summary(ledger)
            record["render"].update(
                {
                    "base_url": wire.base_url,
                    "image_model": wire.image_model,
                    "video_model": wire.video_model,
                    "tools_offered": any(r.get("event") == "tools_offered" for r in ledger),
                    "attempts": attempts,
                    "budget": {
                        "limits": dict(instance.meta["budget"]),
                        "used": {
                            "first_frame_calls": budget.first_frame_calls,
                            "video_takes": budget.video_takes,
                            "generation_calls": budget.generation_calls,
                        },
                    },
                    "service_failures": sum(
                        1 for attempt in attempts if attempt.get("status") == "service_error"
                    ),
                }
            )

            if not record["render"]["tools_offered"]:
                return self._exclude(
                    record,
                    "harness_error",
                    "the generator tools were never offered to the agent: the image-gen bridge "
                    "did not reach the broker",
                )
            if pr.exit_code != 0:
                return self._exclude(
                    record,
                    "infra_error",
                    f"the agent exited with code {pr.exit_code}; no deliverable can be trusted",
                )
            refused = [a for a in attempts if a.get("status") == "harness_error"]
            if refused:
                return self._exclude(
                    record,
                    "harness_error",
                    "the service refused the pinned route or credential: "
                    + "; ".join(str(a.get("error") or a.get("id")) for a in refused),
                )
            unknown = [a for a in attempts if a.get("status") == "unclassified"]
            if unknown:
                return self._exclude(
                    record,
                    "unclassified",
                    "the service answered in a way the references do not describe: "
                    + "; ".join(str(a.get("error") or a.get("id")) for a in unknown),
                )

            takes = [
                entry
                for entry in ledger
                if entry.get("event") == "attempt"
                and entry.get("kind") == VIDEO
                and entry.get("status") == "ok"
            ]
            try:
                selected = select_take(
                    scan_workspace(capture_root), pr.stdout, takes
                )
            except NoDelivery as exc:
                return self._no_delivery(record, attempts, str(exc))
            except NotAGeneratorTake as exc:
                return self._model_failure(record, "not_a_take", str(exc))
            except AmbiguousDelivery as exc:
                return self._exclude(record, "ambiguous", str(exc))
            except CaptureError as exc:
                return self._exclude(record, "capture_error", str(exc))

            try:
                sealed = seal_take(
                    capture_root,
                    selected.path,
                    selected.take["sha256"],
                    evidence,
                )
            except CaptureError as exc:
                return self._exclude(record, "capture_error", str(exc))
            record["render"]["selected"] = {
                "id": selected.take["id"],
                "file": selected.path,
                "sha256": selected.take["sha256"],
                "bytes": selected.take["bytes"],
                "duration_s": selected.take.get("duration_s"),
                "width": selected.take.get("width"),
                "height": selected.take.get("height"),
                "sealed_as": str(sealed.relative_to(out_dir)),
            }
            record["render"]["considered"] = list(selected.considered)

            if not self.run_judge_flag:
                return self._exclude(record, "unjudged", "judging was disabled for this run")

            from judges.video_judge import judge_video

            panel = judge_video(
                sealed,
                instance.prompt,
                instance.meta["dimensions"],
                self._judge_cfg(ctx),
                str(evidence),
            )
            checks = list(panel.get("checks") or [])
            record["judge"] = {
                "score": panel.get("score"),
                "confidence": panel.get("confidence"),
                "dimensions": panel.get("dimensions", {}),
                "judges": panel.get("judges", []),
                "status": panel.get("status"),
                "checks": checks,
                "evidence": panel.get("evidence", {}),
            }
            write_text(logs / "judge.raw.log", str(panel.get("_judge_raw", "")))
            write_text(
                logs / "checks.txt",
                "\n".join(
                    f"{'PASS' if check.get('passed') else 'FAIL'} {check.get('name')}: "
                    f"{check.get('detail')} [brief: {instance.meta['checks'][0]['stated']}]"
                    for check in checks
                ),
            )
            if ctx.smoke:
                self._write_receipt(instance, ctx, record, checks)

            if panel.get("status") == "model_failure":
                return self._model_failure(
                    record,
                    "brief_missed",
                    str(panel.get("reason") or "the delivered file misses what the brief asks for"),
                )
            if panel.get("status") != "scored":
                return self._exclude(record, "unjudged", str(panel.get("reason") or "unjudged"))

            passed = bool(checks) and all(bool(check.get("passed")) for check in checks)
            craft = float(panel["score"])
            record["creative"]["status"] = "scored" if passed else "constraint_failed"
            set_verdict(record, passed, "video_checks", {"checks": checks})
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
            if bridge_tmp is not None:
                bridge_tmp.cleanup()
        log(
            f"[bench] {self.name} {instance.id} {provider} passed={passed} craft={craft} "
            f"take={record['render']['selected']['id']}",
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

    def _model_failure(self, record: Dict, status: str, reason: str) -> Dict:
        """The agent delivered nothing usable: a model failure, not an excluded run.

        There is no artifact to judge, so no craft score exists and none is
        invented. The failed task stays visible in the record and in the ranking.
        """
        record["creative"].update({"status": status, "reason": reason})
        set_verdict(record, False, f"video_{status}", {})
        record["scoring"] = self._scoring(passed=False, craft=None, reason=None)
        return record

    def _no_delivery(self, record: Dict, attempts: Sequence[Dict], reason: str) -> Dict:
        """No take was delivered: whose failure depends on what the generator did.

        A take is what the brief asks for, so a run that never got a take out of
        the service because the service failed is infrastructure, even when an
        earlier call (a first frame) succeeded. A run that got a take back and
        delivered nothing is the model's failure.
        """
        video_ok = any(a.get("kind") == VIDEO and a.get("status") == "ok" for a in attempts)
        service_failed = [a for a in attempts if a.get("status") == "service_error"]
        if service_failed and not video_ok:
            return self._exclude(
                record,
                "service_error",
                f"{reason}, and the service failed the generator call(s): "
                + "; ".join(str(a.get("error") or a.get("id")) for a in service_failed),
            )
        generated = [a for a in attempts if a.get("status") == "ok"]
        if generated:
            return self._model_failure(
                record,
                "empty_output",
                f"{reason}, although the generator returned {len(generated)} file(s) this run",
            )
        return self._model_failure(
            record, "empty_output", f"{reason}, and the agent never called the generator"
        )

    def _write_receipt(
        self, instance: Instance, ctx: RunContext, record: Dict, checks: Sequence[Dict]
    ) -> None:
        """Leave the smoke receipt a compared run must find, when the smoke proved the path.

        The receipt is written only for a smoke run in which the agent called
        both generator tools, got a take back and delivered a file that passes
        every measured check. Anything less is a failed smoke, and a failed
        smoke leaves no receipt.
        """
        render = record["render"]
        attempts = render.get("attempts") or []
        called = {
            kind: sum(1 for a in attempts if a.get("kind") == kind and a.get("status") == "ok")
            for kind in (IMAGE, VIDEO)
        }
        passed = bool(checks) and all(bool(check.get("passed")) for check in checks)
        render["smoke_receipt"] = {
            "written": bool(record["judge"].get("status") == "scored" and passed and called[IMAGE] and called[VIDEO]),
            "image_calls": called[IMAGE],
            "video_calls": called[VIDEO],
            "checks_passed": passed,
        }
        if not render["smoke_receipt"]["written"]:
            return
        path = ctx.repo_root / instance.meta["smoke_receipt"]
        payload = {
            "profile": instance.id,
            "pins_sha256": instance.meta["pins_sha256"],
            "image": ctx.image,
            "base_url": render["base_url"],
            "image_model": render["image_model"],
            "video_model": render["video_model"],
            "tools_called": called,
            "selected": render["selected"],
            "checks": list(checks),
            "judge_status": record["judge"].get("status"),
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        write_text(path, json.dumps(payload, indent=2, sort_keys=True) + "\n")

    # --- ranking ------------------------------------------------------------

    def rank_results(self, records: Sequence[Dict]) -> List[str]:
        return CreativeAdapter.rank_results(self, records)
