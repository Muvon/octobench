#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/python/mypy"
GOLD_SHA="902ebb2a29df611e642e28b39bd8cbeb4eb1c876"

git fetch -q --depth 1 "${REPO_URL}" "${GOLD_SHA}"
# Restore the upstream test cases, collectors, helpers and configuration.
git checkout -q "${GOLD_SHA}" -- conftest.py pyproject.toml mypy/test test-data
git -c safe.directory='*' clean -fdxq -- mypy/test test-data mypy/conftest.py

NEW_TESTS=(
  testInferenceContextBothSidesInvariant
  testInferenceContextBothSidesNarrow
  testTwoSidedInferenceWithParamSpec
  testTwoSidedInferenceWithTypeVarTuple
  testReturnAnyGeneric
  testRedundantCastGenericReturn
  testTypeObjectJoinWithOverloadsCorrectFallback
  testRecursiveAliasNestedWithAny
  testTypeGuardOnRecursiveType
)
# Upstream expectations that the request does not determine (see case.yaml).
NOT_DETERMINED="testInferenceContextBothSidesJoin or testParamSpecApplyResultsFromUnionWithAnyNoCrash or testRecursiveAliasWithRecursiveInstance"

run() {
  PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS='' \
    python -m pytest -q -p xdist -n 4 -c pyproject.toml -o addopts='' mypy/test/testcheck.py -k "$1"
}

new_expr="$(printf ' or %s' "${NEW_TESTS[@]}")"
new_output="$(run "${new_expr# or }" 2>&1)" || { printf '%s\n' "${new_output}"; exit 1; }
printf '%s\n' "${new_output}"
passed="$(sed -n 's/^\([0-9]*\) passed.*/\1/p' <<<"${new_output}" | tail -1)"
[[ "${passed:-0}" -ge "${#NEW_TESTS[@]}" ]] || { echo "not every new test ran" >&2; exit 1; }

# Everything else the type checker is expected to do.
run "not (${NOT_DETERMINED})"
