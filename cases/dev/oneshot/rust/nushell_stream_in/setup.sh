#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/nushell/nushell"
BASE_SHA="8015ae93f04713de9a17f954176bbe9788cc1101"

git config --global --add safe.directory "$(pwd)" || true
git init -q .
git remote add origin "${REPO_URL}"
git fetch -q --depth 1 origin "${BASE_SHA}"
git checkout -q "${BASE_SHA}"
git checkout -q -B main
git remote remove origin

cargo build --locked --bin nu
cargo test --locked --test tests --no-run
cargo test --locked -p nu-command --test tests --no-run
