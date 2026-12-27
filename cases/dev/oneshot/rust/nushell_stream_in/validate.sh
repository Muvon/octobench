#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/nushell/nushell"
GOLD_SHA="559515cc37432f168381550c8a16de304bdcf091"
TEST_PATHS=(
  tests/eval/mod.rs
  crates/nu-command/tests/commands/save.rs
  crates/nu-command/tests/commands/debug/metadata_access.rs
)

git remote add origin "${REPO_URL}" 2>/dev/null || true
git fetch -q --depth 1 origin "${GOLD_SHA}"
# Restore the upstream integration-test roots so agent edits cannot replace the tests.
git checkout -q "${GOLD_SHA}" -- tests crates/nu-command/tests crates/nu-test-support crates/testbins
git -c safe.directory='*' clean -fdq -- tests crates/nu-command/tests crates/nu-test-support crates/testbins
for path in "${TEST_PATHS[@]}"; do test -f "${path}"; done

cargo build --locked --offline --bin nu

run_tests() { # <minimum passed> <cargo test arguments...>
  local minimum="$1" output passed
  shift
  if ! output="$(cargo test --locked --offline "$@" 2>&1)"; then
    printf '%s\n' "${output}"
    exit 1
  fi
  printf '%s\n' "${output}"
  passed="$(sed -n 's/^test result: ok\. \([0-9]*\) passed; 0 failed.*/\1/p' <<<"${output}" | tail -1)"
  if [[ -z "${passed}" || "${passed}" -lt "${minimum}" ]]; then
    echo "expected at least ${minimum} passing tests for: $*" >&2
    exit 1
  fi
}

# The new streaming tests plus the evaluator, module and REPL suites around them.
run_tests 34 --test tests -- eval::in_
run_tests 5 --test tests -- eval::other_in_reads_still_collect
# plugin_process_exits_when_nushell_exits needs an init process that reaps orphans within 500 ms.
run_tests 100 --test tests -- --skip plugin_process_exits_when_nushell_exits
run_tests 10 -p nu-command --test tests -- commands::save
run_tests 1 -p nu-command --test tests -- metadata_access
