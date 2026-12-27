#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/pydantic/pydantic"
GOLD_SHA="4c65dbda9970a488e2ff21c8693fc6f6d70a3358"

git remote add origin "${REPO_URL}" 2>/dev/null || true
git fetch -q --depth 1 origin "${GOLD_SHA}"
# Upstream tests and their Pytest harness, so agent edits cannot replace them.
git checkout -q "${GOLD_SHA}" -- pydantic-core/tests tests/conftest.py tests/test_aliases.py tests/test_main.py \
  tests/test_types.py tests/types/test_model.py tests/test_dataclasses.py tests/test_json.py
git -c safe.directory='*' clean -fdq -- pydantic-core/tests tests/pydantic_core tests/types

# Not offline: a solution may add a crate that the base lock file does not have.
VIRTUAL_ENV=/opt/venv \
  maturin develop --manifest-path pydantic-core/Cargo.toml --locked

python -c 'from pathlib import Path; import pydantic, pydantic_core, pydantic_core._pydantic_core as native; root = Path.cwd().resolve(); paths = {"pydantic": Path(pydantic.__file__).resolve(), "pydantic_core": Path(pydantic_core.__file__).resolve(), "pydantic_core._pydantic_core": Path(native.__file__).resolve()}; print(*(f"{name}: {path}" for name, path in paths.items()), sep="\n"); assert all(path.is_relative_to(root) for path in paths.values()), paths'

run_pytest() {
  local test_output
  if ! test_output="$(python -m pytest -q -o addopts='' -p no:cacheprovider "$@" 2>&1)"; then
    printf '%s\n' "${test_output}" | tail -n 150
    exit 1
  fi
  printf '%s\n' "${test_output}" | tail -n 5

  if ! grep -Eq '(^|[^0-9])[1-9][0-9]* passed' <<<"${test_output}"; then
    echo "pytest completed without running a passing selected test" >&2
    exit 1
  fi
}

run_pytest tests/types/test_model.py tests/test_main.py tests/test_aliases.py tests/test_types.py
# Existing model, dataclass and typed-dict behaviour that uses the same lookup code.
run_pytest tests/test_dataclasses.py tests/test_json.py
run_pytest pydantic-core/tests/validators
