#!/usr/bin/env bash
# The only supported way to start a benchmark run. Requires Bash 4.0+.
#
# Every clean-bench campaign that produced unusable numbers did so because a
# hand-written launcher forgot one export. This script owns those settings so a
# launcher cannot forget them, and cli.main refuses to start if they are unset.
#
#   scripts/bench.sh oneshot <client> <model> [--suite NAME | --cases DIR] [--out DIR]
#   scripts/bench.sh longrun <client> <model> [--suite NAME | --cases DIR] [--out DIR]
#   scripts/bench.sh rerun   <client> <model> --out DIR [--rounds N]
#
# rerun retries only the infra-failed records of an existing run, in place, under
# the identical environment — a retry configured differently from the run it
# patches is how a column ends up half one thing and half another.
#
#   client  octomind | codex | opencode | claude | pi | freehand
#   model   a key from configs/models.yaml (glm-5.3, claude-opus-5, gpt-5.6-sol, ...)
#   suite   a list file in configs/suites/ (oneshot default: oneshot-50).
#           Lines are `oneshot/<lang>/<case>` or `longrun/<lang>/<repo>[:N]`;
#           `:N` runs only turns 1..N. One suite can mix both kinds (gold does —
#           see docs/GOLD.md) and the launcher selects the lines matching MODE.
#           Bare `<lang>/<case>` lines mean oneshot (oneshot-50.txt format).
#
# Examples:
#   scripts/bench.sh oneshot octomind glm-5.3
#   scripts/bench.sh oneshot claude claude-opus-5 --out results-opus5-50
#
# Client binaries are taken from the image unless overridden in the environment
# (OCTOMIND_BIN / CODEX_BIN / OPENCODE_BIN / OCTOFS_BIN), which is how a run pins
# a specific release without rebuilding the image.
set -eo pipefail

REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
cd "$REPO"

MODE=${1:?usage: bench.sh <oneshot|longrun> <client> <model> [opts]}
CLIENT=${2:?missing client}
MODEL=${3:?missing model}
shift 3

SUITE=""
CASES=""
OUT=""
IMAGE=octobench-agent:latest
ROUNDS=2
while [ $# -gt 0 ]; do
  case "$1" in
    --suite) SUITE=$2; shift 2 ;;
    --cases) CASES=$2; shift 2 ;;
    --out)   OUT=$2;   shift 2 ;;
    --image) IMAGE=$2; shift 2 ;;
    --rounds) ROUNDS=$2; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
: "${OUT:=results-${MODEL}-${CLIENT}-$(date +%Y%m%d-%H%M%S)}"
if [ "$MODE" = rerun ] && [ ! -d "$OUT" ]; then
  echo "FATAL: rerun needs an existing --out dir; '$OUT' not found" >&2; exit 2
fi

case "$CLIENT" in
  octomind|codex|opencode|claude|pi|freehand) ;;
  *) echo "FATAL: unknown client '$CLIENT'" >&2; exit 2 ;;
esac

# ── Credentials: presence only, never the value ─────────────────────────────
need_env() {
  [ -n "${!1:-}" ] || { echo "FATAL: $1 is not set" >&2; exit 2; }
}
need_env OPENROUTER_API_KEY   # judge panel, not passed to the isolated clients
unset OCTOBENCH_CHATGPT_CLIENT
case "$CLIENT:$MODEL" in
  codex:gpt-6.3-astra|octomind:gpt-6.3-astra|pi:gpt-6.3-astra)
    if ! chatgpt_login_path=$(.venv/bin/python -B - "$CLIENT" <<'PYEOF'
import os
import sys

from runners.executor import (
    OCTOMIND_ASTRA_AUX_KEYS,
    codex_chatgpt_login_file,
    octomind_chatgpt_login_dir,
    pi_chatgpt_login_dir,
)

client = sys.argv[1]
try:
    print({
        "codex": codex_chatgpt_login_file,
        "octomind": octomind_chatgpt_login_dir,
        "pi": pi_chatgpt_login_dir,
    }[client]())
    if client == "octomind":
        for key in OCTOMIND_ASTRA_AUX_KEYS:
            if not os.environ.get(key):
                raise RuntimeError(f"{key} is not set")
except RuntimeError as exc:
    raise SystemExit(f"FATAL: {exc}") from None
PYEOF
    ); then
      exit 2
    fi
    export OCTOBENCH_CHATGPT_CLIENT="$CLIENT"
    ;;
  claude:*) need_env ANTHROPIC_API_KEY ;;
  codex:*)  need_env OPENAI_API_KEY ;;
esac
case "${OCTOBENCH_CHATGPT_CLIENT:-}" in
  codex)
    codex_bin=()
    if [ -n "${CODEX_BIN:-}" ]; then
      [ -x "$CODEX_BIN" ] || { echo "FATAL: CODEX_BIN is not executable" >&2; exit 2; }
      codex_bin=(-v "$CODEX_BIN:/usr/local/bin/codex:ro")
    fi
    # Select the same login as the executor without mounting any host runtime state.
    if ! login_status=$(docker run --rm --pull=never --network none \
      -e CODEX_HOME=/root/.codex \
      --mount "type=bind,src=$chatgpt_login_path,dst=/root/.codex/auth.json,readonly" \
      "${codex_bin[@]}" --entrypoint /usr/local/bin/codex "$IMAGE" \
      -c 'cli_auth_credentials_store="file"' login status 2>&1) ||
      ! grep -Fxq 'Logged in using ChatGPT' <<<"$login_status"; then
      echo "FATAL: the selected Codex binary did not recognize a ChatGPT login" >&2
      exit 2
    fi
    ;;
  pi)
    export PI_MODELS_JSON="$REPO/configs/pi/models.json"
    ;;
esac
# An operator records the live exact-model smoke; offline auth is not proof
# that the ChatGPT account can serve this model without substitution.
if [[ "${OCTOBENCH_CHATGPT_CLIENT:-}" = codex || "${OCTOBENCH_CHATGPT_CLIENT:-}" = pi ]] &&
  [ "${OCTOBENCH_ASTRA_SMOKE:-}" != "$CLIENT:$IMAGE" ]; then
  echo "FATAL: verify live ChatGPT inference on exact gpt-6.3-astra with the selected client/image before scoring" >&2
  echo "       Then set OCTOBENCH_ASTRA_SMOKE=$CLIENT:$IMAGE" >&2
  exit 2
fi
# The model's own provider key is named in configs/models.yaml, not here; a wrong
# one surfaces immediately as a provider error on case 1.

# ── Clean-bench invariants (cli/main.py refuses to run without them) ────────
export OCTOBENCH_SEAL_NETWORK=1
export OCTOBENCH_CLEAN_WORKSPACE=1
export OCTOBENCH_CONTEXT_WINDOW=300000
# Same memory cap for every container, swap off (runners/executor.py): paired
# clients share one host, and an uncapped build can push it into swap and slow
# the other client's run.
export OCTOBENCH_DOCKER_MEMORY=24g
export OCTOBENCH_JUDGE_MODELS="${OCTOBENCH_JUDGE_MODELS:-openrouter:thinkingmachines/inkling-2-small,openrouter:minimax/minimax-m3.1-flash,openrouter:deepseek/deepseek-v4.1-flash-1017}"
# Octomind runs its shipped developer agent. providers/octomind.py excludes tools
# that break isolation with -c mcp.allowed_tools. The workspace guard and sealed
# network also block web search.
if [ "$CLIENT" = octomind ]; then export OCTOMIND_AGENT=developer; fi

# Local git mirrors (scripts/build_git_mirrors.sh): containers fetch pinned
# SHAs from bare mirrors instead of github — the anonymous rate limit poisoned
# two campaigns before this existed.
if [ "${OCTOBENCH_GIT_MIRRORS+x}" != x ] && [ -d "$HOME/.cache/octobench/git-mirrors" ]; then
  export OCTOBENCH_GIT_MIRRORS="$HOME/.cache/octobench/git-mirrors"
fi
if [ "${OCTOBENCH_GIT_MIRRORS+x}" = x ]; then
  scripts/git_mirror_daemon.sh start "$IMAGE"
  echo "git mirrors: $OCTOBENCH_GIT_MIRRORS"
fi
# Authenticated github fetches for HARNESS phases (runners/executor.py
# harness_git_env): lifts the anonymous rate limit for anything unmirrored.
if [ -n "${GITHUB_TOKEN:-}" ]; then
  echo "github token: set (harness git auth)"
fi

# ── Preflight ───────────────────────────────────────────────────────────────
if [ "$CLIENT" = freehand ]; then
  export FREEHAND_HOME="${FREEHAND_HOME:-$HOME/.freehand}"
  [ -s "$FREEHAND_HOME/auth.json" ] || { echo "FATAL: Freehand ChatGPT login missing" >&2; exit 2; }
  # Offline: prove the actual image consumes the frozen settings and login,
  # without passing a judge key or mounting any writable credentials.
  EFFORT=$(.venv/bin/python -c 'import sys, yaml; print(yaml.safe_load(open("configs/models.yaml"))["models"][sys.argv[1]].get("reasoning_effort", ""))' "$MODEL")
  [ -n "$EFFORT" ] || { echo "FATAL: no reasoning_effort for '$MODEL' in configs/models.yaml" >&2; exit 2; }
  docker run --rm --network none -e FREEHAND_HOME=/check \
    -v "$FREEHAND_HOME/auth.json:/check/auth.json:ro" \
    -v "$REPO/configs/freehand/config.json:/check/config.json:ro" \
    --entrypoint /opt/freehand-release/bin/python "$IMAGE" -c '
from pathlib import Path
import sys
from freehand import __version__, session
from freehand.runtime.auth import Store
cfg = session.new_config(Path.cwd(), interactive=False)
if (__version__, cfg["model"], cfg["context_window"], cfg["auth"], cfg["provider"], cfg["reasoning_effort"]) != (
        "0.1.5", sys.argv[1], int(sys.argv[2]), "chatgpt", "openai-responses", sys.argv[3]) or not Store().has_login():
    sys.exit("Freehand release, GOLD settings or ChatGPT login mismatch")
print("Freehand", __version__, cfg["model"], sys.argv[3], cfg["context_window"], "ChatGPT login present")' "$MODEL" "$OCTOBENCH_CONTEXT_WINDOW" "$EFFORT" || exit 2
fi

grep -q "^  $MODEL:" configs/models.yaml || { echo "FATAL: '$MODEL' is not in configs/models.yaml" >&2; exit 2; }
[ -d "$HOME/.cache/octobench/models" ] || echo "WARNING: no warmed model cache — run scripts/prepare_caches.sh (sealed runs cannot fetch it)" >&2
if [ "$CLIENT" = codex ]; then
  # Profiles route `<profile>/<model>` values (configs/models.yaml) to their provider.
  export CODEX_PROFILES_DIR="${CODEX_PROFILES_DIR:-$REPO/configs/codex}"
  CODEX_MODEL=$(.venv/bin/python -c 'import sys, yaml; print(yaml.safe_load(open("configs/models.yaml"))["models"][sys.argv[1]]["providers"]["codex"])' "$MODEL")
  case "$CODEX_MODEL" in
    */*) [ -f "$CODEX_PROFILES_DIR/${CODEX_MODEL%%/*}.config.toml" ] || {
      echo "FATAL: codex profile ${CODEX_MODEL%%/*} missing in $CODEX_PROFILES_DIR (model $CODEX_MODEL)" >&2; exit 2; } ;;
  esac
fi
if [ "$CLIENT" = opencode ]; then
  if [ "${OCTOBENCH_NATIVE_CODE_MODE:-}" = 1 ]; then
    export OPENCODE_BIN="${OCTOBENCH_OPENCODE_BIN:?set OCTOBENCH_OPENCODE_BIN to the pinned OpenCode 2 executable}"
  fi
  [ -f configs/opencode/opencode.json ] || { echo "FATAL: configs/opencode/opencode.json missing (opencode would run unconfigured)" >&2; exit 2; }
  export OPENCODE_CONFIG_JSON="${OPENCODE_CONFIG_JSON:-$REPO/configs/opencode/opencode.json}"
  if ! .venv/bin/python - "$MODEL" "$OCTOBENCH_CONTEXT_WINDOW" "$OPENCODE_CONFIG_JSON" <<'PYEOF'
import json
import sys

import yaml

model, expected_raw, config_path = sys.argv[1:]
expected = int(expected_raw)
with open("configs/models.yaml", encoding="utf-8") as models_file:
    provider_model = yaml.safe_load(models_file)["models"][model]["providers"]["opencode"]
provider, model_name = provider_model.split("/", 1)
with open(config_path, encoding="utf-8") as config_file:
    configured = json.load(config_file)["provider"][provider]["models"][model_name]["limit"]["context"]
if configured != expected:
    raise SystemExit(
        f"FATAL: opencode context window for {provider_model} is {configured}, expected {expected}"
    )
PYEOF
  then
    exit 2
  fi
  # opencode is the one client not baked into the agent image; without the
  # override every case dies as "opencode: not found" and records as a run.
  [ -n "${OPENCODE_BIN:-}" ] && [ -x "$OPENCODE_BIN" ] || {
    echo "FATAL: OPENCODE_BIN must point at an executable (opencode is not in $IMAGE)" >&2; exit 2; }
fi
if [ "$CLIENT" = pi ]; then
  [ -f configs/pi/models.json ] || { echo "FATAL: configs/pi/models.json missing (pi would run unconfigured)" >&2; exit 2; }
  export PI_MODELS_JSON="${PI_MODELS_JSON:-$REPO/configs/pi/models.json}"
  if ! .venv/bin/python - "$MODEL" "$OCTOBENCH_CONTEXT_WINDOW" "$PI_MODELS_JSON" <<'PYEOF'
import json
import sys

import yaml

model, expected_raw, config_path = sys.argv[1:]
expected = int(expected_raw)
with open("configs/models.yaml", encoding="utf-8") as models_file:
    provider_model = yaml.safe_load(models_file)["models"][model]["providers"]["pi"]
# The optional :<level> suffix selects pi's thinking level, not a model.
provider, model_name = provider_model.split(":", 1)[0].split("/", 1)
with open(config_path, encoding="utf-8") as config_file:
    models = json.load(config_file)["providers"][provider]["models"]
configured = next(entry["contextWindow"] for entry in models if entry["id"] == model_name)
if configured != expected:
    raise SystemExit(
        f"FATAL: pi context window for {provider_model} is {configured}, expected {expected}"
    )
PYEOF
  then
    exit 2
  fi
  # Older images predate pi; without this every case records as an infra failure.
  docker run --rm --network none --entrypoint pi "$IMAGE" --version >/dev/null 2>&1 || {
    echo "FATAL: pi is not installed in $IMAGE" >&2; exit 2; }
fi
if [ "$CLIENT" = octomind ]; then
  if ! .venv/bin/python - "$OCTOBENCH_CONTEXT_WINDOW" configs/octomind/octomind.toml <<'PYEOF'
import sys
import tomllib

expected_raw, config_path = sys.argv[1:]
expected = int(expected_raw)
with open(config_path, "rb") as config_file:
    configured = tomllib.load(config_file)["max_session_tokens_threshold"]
if configured != expected:
    raise SystemExit(
        f"FATAL: octomind max_session_tokens_threshold is {configured}, expected {expected}"
    )
PYEOF
  then
    exit 2
  fi
fi
# OpenRouter funds the host judge panel. Check it before the campaign:
# an exhausted balance can silently store a score of 0.
OR_ERR=$(curl -s -m 30 https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"deepseek/deepseek-v4-flash-0731","messages":[{"role":"user","content":"ok"}],"max_tokens":1}' \
  | .venv/bin/python -c 'import json,sys
try:
    print((json.load(sys.stdin).get("error") or {}).get("message", ""))
except Exception as e:
    print(f"unparseable response: {e}")')
if [ -n "$OR_ERR" ]; then
  echo "FATAL: OpenRouter is not usable — the host judge panel requires it" >&2
  echo "       $OR_ERR" >&2
  exit 2
fi

AVAIL=$(df --output=avail -BG . | tail -1 | tr -dc '0-9')
[ "${AVAIL:-0}" -ge 15 ] || { echo "FATAL: only ${AVAIL}G free, need >=15G" >&2; exit 2; }

# ── Rerun: retry infra failures in place, same env, then re-audit ───────────
if [ "$MODE" = rerun ]; then
  MATRIX=$(mktemp /tmp/bench-matrix-XXXXXX.yaml)
  .venv/bin/python - "$CLIENT" "$MODEL" "$MATRIX" <<'PYEOF'
import sys, yaml
client, model, out = sys.argv[1:4]
spec = yaml.safe_load(open("configs/models.yaml"))["models"][model]
pm = (spec.get("providers") or {}).get(client)
run = {"provider": client, "model": model}
if pm:
    run["provider_model"] = pm
yaml.safe_dump({"runs": [run]}, open(out, "w"))
PYEOF
  cat "$MATRIX"
  for rj in "$OUT"/*/results.json; do
    echo "=== rerun $rj (rounds=$ROUNDS, image=$IMAGE) ==="
    .venv/bin/python scripts/rerun_failed.py "$rj" "$MATRIX" "$ROUNDS" "$IMAGE"
  done
  rm -f "$MATRIX"
  echo "=== tool audit ==="
  .venv/bin/python scripts/audit_tools.py "$OUT" || {
    echo "FATAL: forbidden tool use recorded — these results are NOT comparable" >&2
    exit 1
  }
  echo "=== judge panel audit ==="
  JUDGE_AUDIT_RC=0
  .venv/bin/python scripts/audit_judges.py "$OUT" || JUDGE_AUDIT_RC=$?
  echo "BENCH-DONE $OUT"
  if [ "$JUDGE_AUDIT_RC" -ne 0 ]; then
    echo "FATAL: records above were not scored by the full judge panel — rejudge before publishing" >&2
    exit 1
  fi
  exit 0
fi

# ── Case selection ──────────────────────────────────────────────────────────
declare -A SEQUENCE_MAX_TURNS=()
if [ "$MODE" = longrun ] && [ -z "$CASES" ] && [ -z "$SUITE" ]; then
  echo "FATAL: longrun needs --suite <list> or --cases <sequence tree>" >&2; exit 2
fi
if [ -z "$CASES" ]; then
  : "${SUITE:=oneshot-50}"
  if [ "$MODE" = longrun ]; then MARK=sequence.yaml; else MARK=case.yaml; fi
  LIST=configs/suites/$SUITE.txt
  [ -f "$LIST" ] || { echo "FATAL: no suite list at $LIST" >&2; exit 2; }
  # Per-out and per-mode name: two campaigns (or both kinds of one mixed
  # suite) can materialize concurrently.
  CASES=.suite-$SUITE-$MODE-$(basename "$OUT")
  rm -rf "$CASES"
  WANT=0
  while read -r rel; do
    [ -n "$rel" ] || continue
    max_turns=""
    case "$rel" in
      oneshot/*:*) echo "FATAL: oneshot suite entry cannot have a turn suffix: $rel" >&2; exit 2 ;;
      longrun/*:*)
        max_turns=${rel##*:}
        rel=${rel%:*}
        case "$max_turns" in
          ''|*[!0-9]*) echo "FATAL: invalid turn prefix in suite entry: $rel:$max_turns" >&2; exit 2 ;;
        esac
        [ "$max_turns" -gt 0 ] || { echo "FATAL: turn prefix must be positive: $rel:$max_turns" >&2; exit 2; }
        case "$rel" in
          *:*) echo "FATAL: invalid turn prefix in suite entry: $rel:$max_turns" >&2; exit 2 ;;
        esac
        ;;
      *:*) echo "FATAL: oneshot suite entry cannot have a turn suffix: $rel" >&2; exit 2 ;;
    esac
    case "$rel" in
      oneshot/*|longrun/*) kind=${rel%%/*}; sub=${rel#*/} ;;
      *) kind=oneshot; sub=$rel ;;
    esac
    [ "$kind" = "$MODE" ] || continue
    src=cases/dev/$kind/$sub
    [ -d "$src" ] || { echo "FATAL: suite lists a missing case: $src" >&2; exit 2; }
    mkdir -p "$CASES/$(dirname "$sub")"
    cp -r "$src" "$CASES/$sub"
    if [ -n "$max_turns" ]; then
      SEQUENCE_MAX_TURNS["$CASES/$sub/sequence.yaml"]=$max_turns
    fi
    WANT=$((WANT+1))
  done < "$LIST"
  [ "$WANT" -gt 0 ] || { echo "FATAL: suite $SUITE has no $MODE entries" >&2; exit 2; }
  GOT=$(find -L "$CASES" -name "$MARK" | wc -l)
  [ "$GOT" -eq "$WANT" ] || { echo "FATAL: suite $SUITE wanted $WANT entries, materialized $GOT" >&2; exit 2; }
fi

echo "=== $MODE | client=$CLIENT model=$MODEL cases=$CASES out=$OUT ==="
# A pinned binary runs inside the image, not on the host: one built against a
# newer libc than the image still reports its version here but cannot execute
# there. octofs failing that way is silent — the agent simply loses its tools —
# so prove every pin runs in the image before spending a campaign on it.
for pin in OCTOMIND_BIN OCTOFS_BIN CODEX_BIN OPENCODE_BIN; do
  bin="${!pin:-}"
  [ -n "$bin" ] || continue
  [ -x "$bin" ] || { echo "FATAL: $pin is not executable: $bin" >&2; exit 2; }
  if ! ver=$(docker run --rm -v "$bin:/pinned:ro" --entrypoint /pinned "$IMAGE" --version 2>&1); then
    echo "FATAL: $pin cannot run inside $IMAGE: $ver" >&2
    exit 2
  fi
  echo "$pin: $ver (verified in $IMAGE)"
done
if [ -n "${OCTOBENCH_JUDGE_BIN:-}" ]; then
  [ -x "$OCTOBENCH_JUDGE_BIN" ] || {
    echo "FATAL: OCTOBENCH_JUDGE_BIN is not executable: $OCTOBENCH_JUDGE_BIN" >&2
    exit 2
  }
  echo -n "judge binary: "; "$OCTOBENCH_JUDGE_BIN" --version
fi

if [ "$MODE" = longrun ]; then
  # One sequence per process. A sequence that dies takes only itself down, the
  # campaign resumes by skipping what is already recorded, and disk is rechecked
  # between sequences — a full disk mid-campaign has killed a run before. The
  # per-sequence cap only ever fires on a genuine hang: the longest sequence
  # ever measured is rust/ruff at 203m of agent time.
  : "${SEQ_TIMEOUT:=6h}"
  mapfile -t SEQS < <(find -L "$CASES" -name sequence.yaml | sort)
  [ "${#SEQS[@]}" -gt 0 ] || { echo "FATAL: no sequence.yaml under $CASES" >&2; exit 2; }
  echo "sequences: ${#SEQS[@]} (per-sequence cap $SEQ_TIMEOUT)"
  for sf in "${SEQS[@]}"; do
    sid=$(sed -n 's/^id: *//p' "$sf" | head -1 | tr -d "\"'" )
    if [ -n "$sid" ] && grep -qs "\"sequence_id\": \"$sid\"" "$OUT"/*/results.json; then
      echo "SKIP $sid (already recorded in $OUT)"
      continue
    fi
    FREE=$(df --output=avail -BG . | tail -1 | tr -dc '0-9')
    [ "${FREE:-0}" -ge 40 ] || { echo "ABORT: only ${FREE}G free before $sid" >&2; exit 3; }
    # GitHub anonymous rate limit: when tripped, every setup.sh dies in ~0.3s
    # with "could not read Username" and the whole list burns as setup-fails
    # in seconds (2026-09-02). Pause until anonymous fetch works again.
    # With mirrors or GITHUB_TOKEN the harness avoids the anonymous limit,
    # so probing anonymously would only false-pause the run.
    until [ -n "${OCTOBENCH_GIT_MIRRORS:-}" ] || [ -n "${GITHUB_TOKEN:-}" ] || timeout 20 git ls-remote --heads https://github.com/CLIUtils/CLI11 >/dev/null 2>&1; do
      echo "PAUSE github anonymous fetch unavailable before $sid; retry in 300s $(date -u +%FT%TZ)"
      sleep 300
    done
    echo "START $sid free=${FREE}G $(date -u +%FT%TZ)"
    rc=0
    MAX_TURNS_ARGS=()
    if [ -n "${SEQUENCE_MAX_TURNS[$sf]:-}" ]; then
      MAX_TURNS_ARGS=(--max-turns "${SEQUENCE_MAX_TURNS[$sf]}")
    fi
    timeout "$SEQ_TIMEOUT" .venv/bin/python -m cli.longrun run \
      --sequence "$(dirname "$sf")" \
      --providers "$CLIENT" \
      --models "$MODEL" \
      --executor docker \
      --image "$IMAGE" \
      --out "$OUT" \
      "${MAX_TURNS_ARGS[@]}" \
      --verbosity normal || rc=$?
    echo "FINISH $sid rc=$rc $(date -u +%FT%TZ)"
  done
else
  .venv/bin/python -m cli.main run \
    --cases "$CASES" \
    --providers "$CLIENT" \
    --models "$MODEL" \
    --executor docker \
    --image "$IMAGE" \
    --out "$OUT" \
    --verbosity normal || true
fi

# ── Post-hoc proof: no client reached the web, whatever its config said ─────
echo "=== tool audit ==="
.venv/bin/python scripts/audit_tools.py "$OUT" || {
  echo "FATAL: forbidden tool use recorded — these results are NOT comparable" >&2
  exit 1
}
# Not fatal: a short panel is recoverable by re-judging the stored payload, and
# aborting here would throw away a finished campaign over a judge outage.
echo "=== judge panel audit ==="
JUDGE_AUDIT_RC=0
.venv/bin/python scripts/audit_judges.py "$OUT" || JUDGE_AUDIT_RC=$?
echo "BENCH-DONE $OUT"
if [ "$JUDGE_AUDIT_RC" -ne 0 ]; then
  # The run's data is kept (a short panel is recoverable by re-judging the
  # stored payload) but the exit code must carry the failure: a score that is
  # not the full panel's mean is not a score, and a silent warning is how such
  # records reached a published table.
  echo "FATAL: records above were not scored by the full judge panel — rejudge before publishing" >&2
  exit 1
fi
