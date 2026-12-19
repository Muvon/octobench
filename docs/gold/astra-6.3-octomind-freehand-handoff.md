# GOLD handoff: GPT-6.3 Astra — Octomind vs Freehand

**Prepared, not launched.** Release verification on `dev` (2026-12-19), amd64 musl tarball SHA-256: Octomind **0.82.0** `3936cde8ea60f5ff91bba450bd57a1f311e5ab32cf400000016a9fed06b97a08`; Besydr **0.12.2** `cde6d199a3e141204e32cba4cdec639038c52f162e5bf65fb50d85efcf75846b`. OctoFS remains **0.31.0**. [PyPI `freehand-ai`](https://pypi.org/project/freehand-ai/) now offers **0.1.6**, but [Freehand **0.1.5**](https://github.com/microsoft/FreeHand/releases/tag/v0.1.5) remains frozen; an upgrade requires review because the runner expects 0.1.5. Recheck release assets and checksums before building. Live execution requires explicit approval.

Follow [GOLD](../GOLD.md), [protocol](PROTOCOL.md), and [HARNESS](../HARNESS.md). Start with **five fresh paired rounds**: 13 one-shots then 2 uncapped 15-turn sequences per round, in suite-file order, both clients. That's 65 one-shots and 10 sequences per client. Five is the floor: before publication check the protocol's paired log-cost SE ≤ 0.05 target; if not met, agree on additional paired rounds. Use frozen prompts/tests, medium reasoning, 300K context and each client's own same-plan ChatGPT login. Octomind uses shipped developer + octofs; Freehand uses its own tools (no octofs wiring). The runner applies the seal, clean workspace, 24 GiB/container and no swap.

## 1. Verify the checkout and reserve the evidence location

Later, on `ssh dev`, use a dedicated Bash 4.4+ session with tracing off. Use the approved secret loader for the live stage only; never print credentials or inspect auth payloads. Keep the same shell for the blocks below.

`15f15c4584961db2ef6e024d49d0f360bc4452c5` is the frozen build base, not the runtime revision. Its Octomind config (schema 38) fails validation on a read-only mount with Octomind 0.82.0. Before preflight, obtain approval for one clean, single-parent commit directly on that base containing only the pinned Dockerfile, this handoff, and the exact verified schema-39 config. The campaign records that actual commit in `$state/revision`; launch and resume must match it. Uncommitted inputs do not qualify.

```bash
set +x
set -euo pipefail
shopt -s inherit_errexit
umask 077
cd /home/box/work/muvon/octobench
export PYTHONDONTWRITEBYTECODE=1
check_inputs() {
  local base=15f15c4584961db2ef6e024d49d0f360bc4452c5
  local head ancestry changes config_blob dockerfile_blob entry extras
  local -a paths=(AGENTS.md scripts/ cli/ cases/ configs/ providers/ runners/ judges/ scoring/ benchmarks/ tests/
    docker/Dockerfile.agent docs/gold/astra-6.3-octomind-freehand-handoff.md)
  head=$(git rev-parse --verify HEAD) || return
  if [[ "$head" != "$1" ]]; then
    printf 'Unexpected HEAD: %s (campaign requires %s)\n' "$head" "$1" >&2
    return 1
  fi
  ancestry=$(git rev-list --parents -n 1 "$head") || return
  if [[ "$ancestry" != "$head $base" ]]; then
    printf 'HEAD must be a single-parent commit directly on %s: %s\n' "$base" "$head" >&2
    return 1
  fi
  changes=$(git diff --no-ext-diff --no-renames --name-status "$base" "$head" | LC_ALL=C sort) || return
  if [[ "$changes" != $'M\tconfigs/octomind/octomind.toml\nM\tdocker/Dockerfile.agent\nM\tdocs/gold/astra-6.3-octomind-freehand-handoff.md' ]]; then
    printf 'Unexpected changes from the frozen build base:\n%s\n' "$changes" >&2
    return 1
  fi
  config_blob=$(git rev-parse --verify "${head}:configs/octomind/octomind.toml") || return
  dockerfile_blob=$(git rev-parse --verify "${head}:docker/Dockerfile.agent") || return
  if [[ "$config_blob" != 5b33f603cce60cc1cef4712b8590d87deafb1e0e || "$dockerfile_blob" != b989f0cd6877debad7b991f70b62786a09665183 ]]; then
    printf 'Unexpected runtime blobs: config=%s Dockerfile=%s\n' "$config_blob" "$dockerfile_blob" >&2
    return 1
  fi
  git diff --no-ext-diff --exit-code "$head" -- "${paths[@]}" || return
  git diff --no-ext-diff --cached --exit-code "$head" -- "${paths[@]}" || return
  while IFS= read -r entry || [[ -n "$entry" ]]; do
    extras=$(git ls-files --others -- "cases/dev/$entry/") || return
    if [[ -n "$extras" ]]; then
      printf 'Untracked or ignored files in copied case tree %s:\n%s\n' "$entry" "$extras" >&2
      return 1
    fi
  done < configs/suites/gold.txt
}
# Check the candidate HEAD before allocating fresh campaign state.
revision=$(git rev-parse --verify HEAD)
check_inputs "$revision"
state=$(mktemp -d "$HOME/.cache/octobench/gold-astra63.XXXXXX")
(set -o noclobber; printf '%s\n' "$revision" > "$state/revision")
export GOLD_STATE="$state"
model=gpt-6.3-astra
py=.venv/bin/python
"$py" -c 'import yaml'
# Round, mode, item/sequence ID, retried client (tab-separated).
touch "$state/timing-exclusions.tsv"
printf 'Campaign evidence: %s\n' "$state"
printf '%s  %s\n' 296abd4e834567eed83710e275364539042c50fde23ac4d90fb329abdae343aa \
  configs/suites/gold.txt > "$state/suite.sha256"
sha256sum -c "$state/suite.sha256"
out=()
for client in octomind freehand; do
  for round in {1..5}; do out+=("results-gold-paired-$model-$client-r$round"); done
done
printf '%s\n' "${out[@]}"
```

On `dev`, `.venv/bin/python` imported PyYAML **6.0.3** successfully; keep the import check above to catch later environment drift.

**Keep the old rounds untouched.** Per [the paired amendment](PROTOCOL.md#amendments), use the `gold-paired` label; all ten paired destinations were free on `dev`. The existing repo-root `results-gold-…-r1/r2` for both clients are not inputs and need no archival or moves. The new run's logs and canonical-name aliases live only under the fresh campaign evidence directory. An active runner, occupied paired destination, missing provenance, unreviewed run-input changes (including ignored files), or shared login use blocks launch. The extra-file gate checks only the 15 copied GOLD case/sequence trees, including ignored files. Manually review other run inputs before proof, launch and resume; do not clean the checkout.

## 2. Freeze and prove the image

`octobench-agent:gold43` lacks Freehand. After verifying the Octomind and Besydr release tarballs against the SHA-256 values above and confirming the unchanged OctoFS release asset, build the pinned base and the inline Freehand image below. The derived build needs PyPI access; the wheel hash pins Freehand, not its transitive dependencies. Retain the pip install report and final immutable image ID; use that same image for both clients and every round.

```bash
base_tag="octobench-agent:$(basename "$state")-base"
final_tag="octobench-agent:$(basename "$state")"
git show "${revision}:docker/Dockerfile.agent" |
  docker build -f - -t "$base_tag" --build-arg OCTOMIND_VERSION=0.82.0 \
    --build-arg OCTOFS_VERSION=0.31.0 --build-arg BESYDR_VERSION=0.12.2 docker
docker build -t "$final_tag" --build-arg "BASE=$base_tag" - <<'DOCKERFILE'
ARG BASE
FROM ${BASE}
RUN python3 -m venv /opt/freehand-release \
 && /opt/freehand-release/bin/python -m pip install --report /opt/freehand-release/install.json \
    'https://files.pythonhosted.org/packages/af/ef/b74253794f3bf2f53669781fa1a58f9163f712dc0c68f12b74ae65b4e984/freehand_ai-0.1.5-py3-none-any.whl#sha256=11a1023f73d8fad74734b9d394146d7d37f535961f4dca448632d537637ca06a' \
 && /opt/freehand-release/bin/pip check \
 && ln -s /opt/freehand-release/bin/freehand /usr/local/bin/freehand
DOCKERFILE
export GOLD_IMAGE
GOLD_IMAGE=$(docker image inspect --format '{{.Id}}' "$final_tag")
printf '%s\n' "$GOLD_IMAGE" > "$state/image.id"
docker run --rm --network none --entrypoint cat "$GOLD_IMAGE" \
  /opt/freehand-release/install.json > "$state/freehand-install.json"
docker run --rm --network none --entrypoint bash "$GOLD_IMAGE" -euo pipefail -c '
  for pin in octomind:0.82.0 octofs:0.31.0 besydr:0.12.2; do
    version=$("${pin%%:*}" --version)
    printf "%s\n" "$version"
    [[ " $version " == *" ${pin#*:} "* ]]
  done
  command -v freehand
  /opt/freehand-release/bin/python -m pip check
  /opt/freehand-release/bin/python -c "import freehand; assert freehand.__version__ == \"0.1.5\""
'
check_inputs "$revision"
docker run --rm --network none \
  --mount "type=bind,source=$PWD/configs/octomind/octomind.toml,target=/cfg/octomind.toml,readonly" \
  -e OCTOMIND_CONFIG_PATH=/cfg/octomind.toml \
  --entrypoint /usr/local/bin/octomind "$GOLD_IMAGE" config --validate
```

Use a clean environment for preflight and launch. Bypass the host launcher: its `gold45` judge pins (Octomind 0.78.0, Besydr 0.9.0) are stale, and it sets shared state and a host OpenCode override. Extract both judge binaries from the final image and verify that the frozen config loads without migration; stop on incompatibility. Load secrets separately.

```bash
unset OCTOMIND_BIN OCTOFS_BIN BESYDR_BIN CODEX_BIN OPENCODE_BIN OCTOBENCH_OPENCODE_BIN
unset OCTOBENCH_OCTOMIND_CONFIG OCTOBENCH_BESYDR_CONFIG OCTOBENCH_NATIVE_CODE_MODE OCTOBENCH_ALLOW_HOSTS
unset ROUND_START INFRA_RETRIES INFRA_RETRY_DELAY_S SEQ_TIMEOUT OCTOBENCH_DOCKER_CPUSET
mkdir "$state/judge-bin"
(
  cid=$(docker create "$GOLD_IMAGE")
  trap 'docker rm "$cid" >/dev/null' EXIT
  for bin in octomind besydr; do
    docker cp "$cid:/usr/local/bin/$bin" "$state/judge-bin/$bin"
  done
)
export PATH="$state/judge-bin:/usr/local/bin:/usr/bin:/bin"
export OCTOBENCH_JUDGE_BIN="$state/judge-bin/octomind"
export BESYDR_CONFIG_PATH="$PWD/configs/besydr/besydr.toml"
export BESYDR_DATA_DIR="$state/judge-besydr"
export OCTOMIND_DATA_DIR="$state/judge-octomind"
export OCTOBENCH_JUDGE_MODELS=openrouter:thinkingmachines/inkling-2-small,openrouter:minimax/minimax-m3.1-flash,openrouter:deepseek/deepseek-v4.1-flash-1017
export OCTOBENCH_CACHE_ROOT="$state/cache"
export OCTOBENCH_MODEL_CACHE="$OCTOBENCH_CACHE_ROOT/models"
export OCTOMIND_TAP_CACHE="$OCTOBENCH_CACHE_ROOT/tap"
export OCTOBENCH_GIT_MIRRORS="$HOME/.cache/octobench/git-mirrors"
export FREEHAND_HOME="${FREEHAND_HOME:-$HOME/.freehand}" # dedicated benchmark login directory
test -s "$FREEHAND_HOME/auth.json"
test -s "$HOME/.config/octolib/chatgpt/auth.json"
[[ "$FREEHAND_HOME" = /* ]]
for pin in octomind:0.82.0 besydr:0.12.2; do
  version=$("$state/judge-bin/${pin%%:*}" --version)
  printf '%s\n' "$version"
  [[ " $version " == *" ${pin#*:} "* ]]
done
sha256sum "$state/judge-bin/"{octomind,besydr} > "$state/judge.sha256"
"$py" scripts/bench_selftest.py
"$py" -m unittest discover -s tests -p test_freehand_provider.py
docker run --rm --network none --entrypoint bash \
  -v "$FREEHAND_HOME/auth.json:/check/freehand.json:ro" \
  -v "$HOME/.config/octolib/chatgpt/auth.json:/check/octomind.json:ro" \
  "$GOLD_IMAGE" -euc 'for p in /check/{freehand,octomind}.json; do test -r "$p"; test -s "$p"; done'
docker run --rm --network none -e FREEHAND_HOME=/check \
  -v "$FREEHAND_HOME/auth.json:/check/auth.json:ro" \
  -v "$PWD/configs/freehand/config.json:/check/config.json:ro" \
  --entrypoint /opt/freehand-release/bin/python "$GOLD_IMAGE" -c '
from pathlib import Path
from freehand import __version__, session
from freehand.runtime.auth import Store
c = session.new_config(Path.cwd(), interactive=False)
if (__version__, c["model"], c["reasoning_effort"], c["context_window"],
        c["auth"], c["provider"]) != ("0.1.5", "gpt-6.3-astra", "medium", 300000,
                                      "chatgpt", "openai-responses") or not Store().has_login():
    raise SystemExit("Freehand version, GOLD settings or login mismatch")
'
```

Root-owned `0600` logins are valid: check size on the host and readability/size only inside the final image via read-only bind mounts. Do not require host readability or change permissions. The scored runner uses its existing writable auth directory mounts for token rotation (`scripts/bench.sh:111–128`, `runners/executor.py:631–652`).

### Pin the Octomind tap and seed private caches

The frozen config resolves `muvon/tap` to `github.com/muvon/octomind-tap` at `feature/flat-agents`. Approve the observed commit `a84f5852007aaa4fdd4b03ddd540ec93c9140ba0` before staging it; master (`4c383854b4ec2fdf7694e91adb0c6350ae95b53b`) is not a substitute. Freehand does not mount this tap. Restore this verifier, not the staging or warming blocks, when resuming.

```bash
check_campaign_cache() {
  local campaign root tap head dirty image_id
  campaign=$(realpath -e -- "${GOLD_STATE:?}") || return
  root="$campaign/cache"
  tap="$root/tap"
  [[ "${OCTOBENCH_CACHE_ROOT:-}" == "$root" &&
     "${OCTOBENCH_MODEL_CACHE:-}" == "$root/models" &&
     "${OCTOMIND_TAP_CACHE:-}" == "$tap" &&
     -z "${OCTOMIND_BIN:-}" ]] || { printf 'Unexpected campaign cache paths or Octomind override\n' >&2; return 1; }
  [[ ! -L "$root" && ! -L "$tap" && ! -L "$tap/.git" && -d "$tap/.git" &&
     ! -L "$root/models" && ! -L "$root/models/huggingface" &&
     ! -L "$root/models/octolib" ]] || { printf 'Missing tap checkout or symlinked cache path\n' >&2; return 1; }
  head=$(git -C "$tap" rev-parse --verify HEAD) || return
  dirty=$(git -C "$tap" status --porcelain=v1 --untracked-files=all --ignored) || return
  [[ "$head" == a84f5852007aaa4fdd4b03ddd540ec93c9140ba0 && -z "$dirty" &&
     -f "$tap/agents/developer/default.toml" && ! -L "$tap/agents/developer/default.toml" &&
     -s "$tap/agents/developer/default.toml" ]] || {
    printf 'Wrong or dirty tap, or missing developer manifest: %s\n' "$head" >&2; return 1;
  }
  IFS= read -r image_id < "$campaign/image.id" || return
  [[ "$image_id" =~ ^sha256:[0-9a-f]{64}$ && "${GOLD_IMAGE:-}" == "$image_id" ]] || {
    printf 'Unexpected campaign image ID\n' >&2; return 1;
  }
  docker image inspect "$image_id" >/dev/null
}
```

Only after approval, stage into the fresh campaign root. Do not reuse or update another checkout. The exact checkout must pass even if the branch tip has moved.

```bash
check_inputs "$revision"
test "$OCTOBENCH_CACHE_ROOT" = "$(realpath -e -- "$state")/cache"
test "$OCTOMIND_TAP_CACHE" = "$OCTOBENCH_CACHE_ROOT/tap"
test ! -e "$OCTOBENCH_CACHE_ROOT"
test ! -L "$OCTOBENCH_CACHE_ROOT"
mkdir -- "$OCTOBENCH_CACHE_ROOT"
git clone --no-checkout --single-branch --branch feature/flat-agents \
  https://github.com/muvon/octomind-tap "$OCTOMIND_TAP_CACHE"
git -C "$OCTOMIND_TAP_CACHE" checkout --detach a84f5852007aaa4fdd4b03ddd540ec93c9140ba0
check_campaign_cache
(set -o noclobber; git -C "$OCTOMIND_TAP_CACHE" rev-parse HEAD > "$state/tap.revision")
```

Make a private warmer and review its diff: only the clone/pull block may change. Warming downloads models and makes a model call; run only after separate live approval in the exclusive window. The helper uses a fixed container name, so require it to be idle and absent before warming.

```bash
"$py" - "$state" <<'PY'
import sys
from pathlib import Path

source = Path("scripts/prepare_caches.sh").read_text()
start = source.index('# --- tap: octomind\'s agent manifests')
end = source.index("# --- models:", start)
replacement = """# --- tap: verify the staged campaign checkout, never update it
[[ "$TAP" == "$OCTOMIND_TAP_CACHE" && "$MODELS" == "$OCTOBENCH_MODEL_CACHE" &&
   "$IMAGE" == "$GOLD_IMAGE" ]] || exit 1
check_campaign_cache || exit 1

"""
with (Path(sys.argv[1]) / "prepare_caches.sh").open("x") as private:
    private.write(source[:start] + replacement + source[end:])
PY
diff -u scripts/prepare_caches.sh "$state/prepare_caches.sh" || test "$?" -eq 1
```

After reviewing the diff and obtaining live approval:

```bash
check_inputs "$revision"
check_campaign_cache
test ! -e "$OCTOBENCH_MODEL_CACHE"
warmer=$(docker ps -aq --filter 'name=^/octobench-cache-warm$')
test -z "$warmer"
(
  export -f check_campaign_cache
  bash "$state/prepare_caches.sh" "$GOLD_IMAGE"
) 2>&1 | tee "$state/cache-warm.log"
```

Verify both `.warmed` stamps match the recorded image, inspect the log and actual model files, and verify mirror coverage and mount/egress sealing. Check host capacity (`nproc` even, contiguous available CPUs starting at 0; two disjoint equal cpusets; enough available RAM for both caps plus host headroom; ≥100 GiB free at start, monitor through the run; runner stops sequences below 40 GiB).

## 3. Materialize and inspect a temporary paired driver (no model calls)

The inspected driver uses only `--cases`. At this revision `scripts/bench.sh` accepts **both** switches; nonempty `--cases` suppresses auto-materialization. The temporary adaptation validates against the immutable GOLD list and stages only that one member, then calls the canonical runner directly (`--suite gold --cases ...`) without the stale host launcher. Keep the original host scripts untouched. For either client, an unclassified nonzero validator exit, failed validation, runner error or invalid record pauses the campaign at the pair boundary. There are no automatic retries.

```bash
"$py" - "$HOME/bin/gold_paired.sh" "$state" <<'PY'
import hashlib, json, re, subprocess, sys
from pathlib import Path

import yaml

source, state = map(Path, sys.argv[1:])
data = source.read_bytes()
if hashlib.sha256(data).hexdigest() != "70ed5cbe7d1bb5aa6d6788ca456800bf6b67f2984af7033fcfd5d1a244fbcf59":
    raise SystemExit("driver drift: review before adapting")
suite = Path("configs/suites/gold.txt")
if suite.read_bytes() != subprocess.check_output(["git", "show", "HEAD:" + str(suite)]):
    raise SystemExit("suite drift")
entries = {}
for entry in suite.read_text().splitlines():
    if not re.fullmatch(r"(oneshot|longrun)/[a-z0-9_]+/[a-z0-9_]+", entry):
        raise SystemExit(f"noncanonical or capped entry: {entry}")
    mode = entry.split("/")[0]
    name = "case.yaml" if mode == "oneshot" else "sequence.yaml"
    root = Path("cases/dev") / entry
    if entry in entries or list(root.rglob(name)) != [root / name]:
        raise SystemExit(f"duplicate or invalid manifest: {entry}")
    m = yaml.safe_load((root / name).read_text())
    if mode == "longrun" and len(m["turns"]) != 15:
        raise SystemExit(f"sequence length changed: {entry}")
    entries[entry] = m["id"]
if [k.split("/")[0] for k in entries] != ["oneshot"] * 13 + ["longrun"] * 2 or len(set(entries.values())) != 15:
    raise SystemExit("not the ordered 13+2 suite")
model = yaml.safe_load(Path("configs/models.yaml").read_text())["models"]["gpt-6.3-astra"]
if model["reasoning_effort"] != "medium" or model["providers"] != {
    "octomind": "chatgpt:gpt-6.3-astra", "freehand": "gpt-6.3-astra"
}:
    raise SystemExit("provider mapping drift")
(state / "items.json").write_text(json.dumps(entries, indent=2) + "\n")

text = data.decode()
def replace(old, new):
    global text
    if text.count(old) != 1:
        raise SystemExit(f"unexpected driver structure: {old}")
    text = text.replace(old, new)

replace("set -u", "set -uo pipefail")
replace("LOG=/tmp/gold-rounds-$LABEL.log", 'LOG="$GOLD_STATE/paired.log"')
replace('INFRA_RETRIES=${INFRA_RETRIES:-3}', 'INFRA_RETRIES=0')
replace('        CASES=.suite-$LABEL-$C-r$R-$MODE-$item\n'
        '        rm -rf "$CASES"; mkdir -p "$CASES/$(dirname "$rel")"; cp -r "cases/dev/$MODE/$rel" "$CASES/$rel"',
        '''        CASES=$(mktemp -d "$GOLD_STATE/item.XXXXXX") || exit 2
        mkdir -p "$CASES/$(dirname "$rel")" &&
          cp -r "cases/dev/$MODE/$rel" "$CASES/$rel" &&
          diff -qr "cases/dev/$MODE/$rel" "$CASES/$rel" || exit 2''')
replace('bash ~/bin/octobench-launch.sh "$MODE" "$C" "$MODEL" --cases "$CASES"',
        'bash scripts/bench.sh "$MODE" "$C" "$MODEL" --suite gold --cases "$CASES"')
replace('/tmp/gold-rounds-$LABEL-$C-r$R-$MODE-$item.log',
        '$GOLD_STATE/$C-r$R-$MODE-$item.log')
replace('            log "STEP-END r$R $C $MODE $id rc=$? $(now)"',
        '''            rc=$?
            log "STEP-END r$R $C $MODE $id rc=$rc $(now)"
            [ "$rc" -eq 0 ] || exit "$rc"''')
replace('then log "INFRA-GIVEUP r$R $C $MODE $id $(now)"; break;',
        'then log "INFRA-GIVEUP r$R $C $MODE $id $(now)"; exit 1;')
replace('      wait "${PIDS[@]}"', '''      failed=0
      for pid in "${PIDS[@]}"; do wait "$pid" || failed=1; done
      for i in "${RUN[@]}"; do
        .venv/bin/python "$GOLD_STATE/check-item.py" "$MODE" "$id" "${CLIENTS[$i]}" "$R" || failed=1
      done
      if [ "$failed" -ne 0 ]; then
        log "PAIR-PAUSE r$R $MODE $id: review both clients before resuming"
        exit 1
      fi''')
(state / "paired.sh").write_text(text)
PY

cat > "$state/check-item.py" <<'PY'
import json
import sys
from pathlib import Path

kind, item, client, round_id = sys.argv[1:]
model = "gpt-6.3-astra"
out = Path(f"results-gold-paired-{model}-{client}-r{round_id}")
id_key, model_key = ("case_id", "model") if kind == "oneshot" else ("sequence_id", "benchmark_model")
records = [r for f in out.glob("*/results.json") for r in json.loads(f.read_text())["results"]
           if r.get(id_key) == item]
if len(records) != 1:
    sys.exit(f"{out}/{item}: expected exactly one retained result")
r = records[0]
if (r.get(model_key), r.get("provider"), r.get("provider_model")) != (
    model, client, f"chatgpt:{model}" if client == "octomind" else model
) or any(r.get(k) for k in ("infra_failed", "timed_out", "error", "container_oom_kills")):
    sys.exit(f"{out}/{item}: result identity, timeout or infrastructure failure")
if kind == "oneshot":
    scripts = r.get("scripts", {})
    code = scripts.get("validate", {}).get("exit_code")
    healthy = scripts.get("setup", {}).get("exit_code") == r.get("result", {}).get("exit_code") == 0
    healthy = healthy and r.get("tokens", {}).get("total", 0) not in (None, 0)
    if type(code) is not int or code != 0:
        sys.exit(f"{out}/{item}: validator exit {code!r}; review retained evidence")
else:
    turns = r.get("turns", [])
    if any(t.get("restore_failed_dependencies") for t in turns):
        sys.exit(f"{out}/{item}: dependency restore failed")
    scored = [t for t in turns if t.get("status") != "unscored"]
    healthy = len(turns) == 15 and len(scored) == 14 and r.get("setup", {}).get("exit_code") == 0
    healthy = healthy and all(t.get("status") == "completed" and not t.get("infra_failed")
                              and t.get("tokens", {}).get("total", 0) not in (None, 0) for t in scored)
    for t in scored:
        validation = t.get("validation", {})
        code = validation.get("exit_code")
        if type(code) is not int or code != 0 or validation.get("passed") is not True:
            sys.exit(f"{out}/{item}: turn {t.get('turn')} validator exit {code!r}; review retained evidence")
if not healthy:
    sys.exit(f"{out}/{item}: stop and investigate before continuing")
PY
bash -n "$state/paired.sh"
"$py" -m py_compile "$state/check-item.py"
diff -u "$HOME/bin/gold_paired.sh" "$state/paired.sh" > "$state/driver.diff" || test "$?" -eq 1
sha256sum "$state/"{paired.sh,check-item.py,items.json} > "$state/driver.sha256"
```

Review `driver.diff` before use: it must stage the selected suite member, pass both options, and wait for both clients before testing the pair. Keep the saved driver, hashes and launch logs with the campaign. The dev launcher was inspected read-only (credential initializer not read), SHA-256 `07ca4f93bc106d3f6b2fff04aa46179328810aa4088810913f5903eb86bc6409`; it is not used. No writes to either wrapper or the dirty agent Dockerfile.

## 4. Release and launch gates (live later, separate approval)

- Obtain an exclusive window; stage dedicated logins and OpenRouter credit for the three judge seats **and** Octomind supervisor/compaction. Verify real judge panel, both Astra requests, Freehand resume/counters and, in the sealed Octomind smoke, require trace evidence that the effective `developer` came from the pinned tap with native octofs visible (not a fallback). Keep smoke outputs separate from canonical rounds. Freeze judge/image/config/cache after smoke; reject fallback routes, host binary overrides, schema migrations, short panels, or missing trace/counter evidence.
- Run Gate V model-free proofs on the final image before scoring. Preseed mirrors and dependencies for an offline proof; otherwise verifiers may fetch. Keep the copies and all logs private and outside scored mounts. Review the copy diffs: the only change is to save each validation log and raw exit status before cleanup or overwrite, returning the original status to the verifier. Require three actual base failures and three gold passes for each scored item/turn, not setup or infrastructure failures; reconfirm sealing.

```bash
check_inputs "$revision"
sha256sum -c "$state/suite.sha256"
mkdir -m 700 "$state/proofs"
"$py" - "$state/proofs" <<'PY'
import re
import sys
from pathlib import Path

proofs = Path(sys.argv[1])
wrapper = r'''
proof_step() {
  local log=$1 rc=0 evidence
  shift
  step "$@" > "$log" 2>&1 || rc=$?
  evidence="$PROOF_DIR/${log##*/.}.r${rep}"
  cp -- "$log" "$evidence.log" && printf '%s\n' "$rc" > "$evidence.status" || exit 2
  return "$rc"
}
'''
for name, logs in (
    ("verify_case.sh", (".val-base.log", ".val-gold.log")),
    ("verify_longrun.sh", (".t$((i+1)).pre.log", ".t$((i+1)).post.log")),
):
    src = Path("scripts") / name
    text = src.read_text(encoding="utf-8")
    anchor = 'step() { docker exec -w /workspace "${NAME}" bash "$@"; }\n'
    if text.count(anchor) != 1:
        raise SystemExit(f"{src}: step definition drift")
    text = text.replace(anchor, anchor + wrapper)
    for log in logs:
        dest = '"${WS}/' + log + '"'
        pattern = r'(if (?:! )?)step (.+) > (' + re.escape(dest) + r') 2>&1; then'
        text, count = re.subn(pattern, r'\1proof_step \3 \2; then', text)
        if count != 1:
            raise SystemExit(f"{src}: validation leg drift: {log}")
    (proofs / name).write_text(text, encoding="utf-8")
PY
for verifier in verify_case.sh verify_longrun.sh; do
  bash -n "$state/proofs/$verifier"
  diff -u "scripts/$verifier" "$state/proofs/$verifier" > "$state/proofs/$verifier.diff" || test "$?" -eq 1
done
```

After reviewing both diffs, run the private copies:

```bash
check_inputs "$revision"
sha256sum -c "$state/suite.sha256"
while IFS= read -r entry || [[ -n "$entry" ]]; do
  case "$entry" in
    oneshot/*) verifier=verify_case.sh ;;
    longrun/*) verifier=verify_longrun.sh ;;
    *) exit 2 ;;
  esac
  evidence="$state/proofs/${entry//\//_}"
  mkdir -m 700 "$evidence"
  rc=0
  PROOF_DIR="$evidence" PYTHON="$PWD/$py" VERIFY_REPEAT=3 LR_KEEP_LOGS_DIR="$evidence" \
    bash "$state/proofs/$verifier" "cases/dev/$entry" "$GOLD_IMAGE" > "$evidence/verifier.log" 2>&1 || rc=$?
  printf '%s\n' "$rc" > "$evidence/verifier.status"
  test "$rc" -eq 0
done < configs/suites/gold.txt
```

Measure route latency, don't borrow the old Codex/Sol baseline. Supply `ROUTE_PAD` pointing to a non-secret text file (record hash). Use the same frozen image/config and distinct same-plan logins; capture effective endpoint/transport names, no auth data. Later run:

```bash
: "${OPENROUTER_API_KEY:?load through approved secret loader}"
: "${ROUTE_PAD:?provide a non-secret route padding text file}"
sha256sum "$ROUTE_PAD" > "$state/route-pad.sha256"
"$py" scripts/route_latency.py run --with-freehand --model "$model" --image "$GOLD_IMAGE" \
  --pad-file "$ROUTE_PAD" --rounds 15 --out "$state/route"
"$py" scripts/route_latency.py summary "$state/route/samples.tsv" > "$state/route.md"
```

Require usable matched single-request samples and confidence intervals; investigate missing pairs, route drift, or metric discrepancies before reporting wall-time ratios. Route artifacts are not GOLD outputs.

Use the same input gate and return-code handling for fresh launch and resume:

```bash
check_launch_inputs() {
  local revision
  unset OCTOBENCH_ALLOW_HOSTS
  IFS= read -r revision < "$state/revision" || return
  check_inputs "$revision" || return
  check_campaign_cache || return
  local model_cache stamp
  for model_cache in huggingface octolib; do
    IFS= read -r stamp < "$OCTOBENCH_MODEL_CACHE/$model_cache/.warmed" || return
    [[ "$stamp" == "$GOLD_IMAGE" ]] || { printf 'Wrong cache image stamp: %s\n' "$model_cache" >&2; return 1; }
  done
  sha256sum -c "$state/suite.sha256" "$state/driver.sha256" "$state/judge.sha256"
}
run_paired() {
  driver_rc=0
  bash "$state/paired.sh" gold "$model" 5 gold-paired octomind freehand || driver_rc=$?
  if (( driver_rc != 0 )); then
    printf 'STOP: driver rc=%s; keep this shell and lock, review both records before resuming.\n' "$driver_rc" >&2
  fi
}
```

**Only after reviewed preflight and explicit launch approval**, hold a host lock, recheck resources/configs, and require all ten paired paths and the new run's logs to be absent (including symlinks). Keep the process supervised in an operator-owned terminal or tmux. This is the sole fresh launch; do not run this block to resume.

```bash
exec 9>"$HOME/.cache/octobench/gold-paired.lock"
flock -n 9
: "${GOLD_LAUNCH_APPROVED:?set to yes only after explicit approval and gates above}"
test "$GOLD_LAUNCH_APPROVED" = yes
test "${#out[@]}" -eq 10
for path in "${out[@]}" "$state/paired.log" "$state/"*-r*-*.log; do
  if [[ -e "$path" || -L "$path" ]]; then printf 'Occupied: %s\n' "$path" >&2; exit 2; fi
done
check_launch_inputs
run_paired
```

On nonzero `driver_rc`, stop manually: inspect the pair log, both clients' step logs and both records (or establish why a record is missing), even if only one side raised the stop. Classify each failure against validation and trace evidence. Retain a legitimate miss only when the logs show the intended tests actually ran and a stated requirement failed; an exit such as 128 from a failed Git fetch is not a test failure. Record the classification and evidence in the campaign directory. Keep both valid records for the driver's existing-record skip; do not reroll a legitimate miss. Repair any short judge panel by rejudging retained evidence and confirm a clean judge re-audit (section 5) before resuming; never rerun the client for a short panel. For confirmed client/infrastructure failure, archive only the void run child directory so it cannot trigger a skip. Record every solo retry in `$state/timing-exclusions.tsv`: round, mode, exact case/sequence ID, and retried client (tab-separated). Halt for harness or fairness defects, leakage, flakes or undetermined status; repair only as protocol allows, re-prove, then rerun affected work without mixing incompatible evidence.

If the operator session is lost, first confirm there is no active campaign runner. In a new dedicated Bash session restore section 1's shell settings and checkout, point `state` and exported `GOLD_STATE` at the **existing** evidence directory, restore `model`, `py`, `out` and `check_inputs` from section 1, and export `GOLD_IMAGE="$(cat "$state/image.id")"`. Restore section 2's frozen environment using the existing judge binaries, caches and dedicated logins; reload secrets through the approved loader. Restore `check_launch_inputs` and `run_paired` above and reacquire the same host lock with the `exec 9` and `flock -n 9` lines. Do not rerun the evidence creation, image build, driver generation or fresh-launch blocks.

After both records are classified and the expected recorded skips verified, resume the **same frozen campaign** under that lock. Set `RESUME_ROUND` from the reconciled pair log (1–5) before running:

```bash
[[ "$RESUME_ROUND" =~ ^[1-5]$ ]]
check_launch_inputs
ROUND_START="$RESUME_ROUND" run_paired
```

Apply the same manual stop on nonzero `driver_rc`. Reconcile 75 pair completions by round/item (not log line count), a complete retained-record matrix, and expected cpuset swaps. `ROUNDS-DONE` alone is not proof.

## 5. Audit and report

After all paired rounds finish, expose the onboarding names as **relative symlinks in the evidence directory only**. Audit and score the paired directories directly; never glob the repo-root canonical names.

```bash
for dir in "${out[@]}"; do
  test -d "$dir"
  test ! -L "$dir"
  alias_name="results-gold-${dir#results-gold-paired-}"
  target=$(realpath --relative-to="$state" -- "$dir")
  ln -sT -- "$target" "$state/$alias_name"
done
```

Verify per-client/round 13 distinct one-shot IDs and both sequence IDs against `items.json`, correct exact model/provider fields, one retained record each, 15 turns with the expected unscored turn (DuckDB 6, ESLint 7), explicit assisted turns, valid token/cost/time evidence, no unresolved infra, and trace/judgment coverage. Require both audits to show actual nonzero coverage, **zero forbidden, zero short, zero unauditable** (the judge audit does not fail its exit code on unauditable records). Repair short panels only from retained evidence with `scripts/rejudge_longrun.py <results.json> ...`. For rejudge only, use a subshell with the frozen `OCTOBENCH_JUDGE_MODELS` and OpenRouter credential, and `export OCTOMIND_BIN="$OCTOBENCH_JUDGE_BIN"` as onboarding requires; keep `OCTOMIND_BIN` unset for scored runs. For one-shots inspect `scripts/rejudge.py` eligibility individually before rerunning a judge. Preserve originals and re-audit. If the tools cannot repair a record, block publication.

```bash
"$py" scripts/audit_tools.py "${out[@]}" | tee "$state/tool-audit.log"
"$py" scripts/audit_judges.py "${out[@]}" | tee "$state/judge-audit.log"
```

**Reporting only — blocked for Freehand.** On the existing `js_vue_vapor_select_sync` record, the scorecard's efficiency lookup (`scripts/gold_scorecard.py:222,331`) raises `unsupported efficiency provider: freehand` (`scoring/efficiency.py:1523`). Do not run the scorecard preview or `scripts/gold_rounds_report.py` until Freehand reporting support is validated separately. Neither report command runs during the benchmark; campaign collection and audits proceed independently.

```bash
"$py" scripts/gold_scorecard.py --suite=gold \
  "octomind=results-gold-paired-$model-octomind-r[1-5]/*/results.json" \
  "freehand=results-gold-paired-$model-freehand-r[1-5]/*/results.json" > "$state/scorecard.md"
```

Reconcile the timing exclusions ledger with the pair log and retained inputs; a missing or unreconciled ledger blocks publication. The ordinary scorecard matches by round and solved ID, not concurrent execution. If the ledger has any entries, **do not publish ordinary timing figures**: separately recompute paired time ratios, CIs and timing coverage, dropping each listed round/ID from **both** clients for paired timing only. Keep all valid retained results in solve, token, cost and all-attempt time per solve; report solo time separately, not as paired evidence.

Publish solve rate + CI, matched-work geometric-mean cost/token/time ratios + CIs (time only for actual paired records), all-attempt cost and time per solve, matched coverage, and assisted turns separately; place the new route baseline + CI beside every time ratio. State limitations rather than counting unsupported metrics as zero. If extra rounds were needed, change the selection to include only those approved rounds before reporting. Generate the flat per-column records using `scripts/gold_rounds_report.py --suite=gold --out=docs/gold/results/<client>-<exact-recorded-model>.md "$client=results-gold-paired-$model-$client-r[1-5]/*/results.json"`. Record actual dates, frozen versions and image ID; update the existing results index format. Only a newer complete audited same-model campaign may replace that model's rows; otherwise add a separate model section if new. Never use `--markers=GOLD` for Astra or overwrite Sol. Audit/report approval is separate from run approval; nothing is published by this handoff.
