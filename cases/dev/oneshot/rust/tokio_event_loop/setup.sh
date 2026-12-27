#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/tokio-rs/tokio"
BASE_SHA="7f8f1b08f8804a3ebc0b237f8cbf1ecb6bb8db01"

git config --global --add safe.directory "$(pwd)" || true
git init -q .
git remote add origin "${REPO_URL}"
git fetch -q --depth 1 origin "${BASE_SHA}"
git checkout -q "${BASE_SHA}"
git checkout -q -B master
git remote remove origin

# Tokio does not commit a lockfile (it is gitignored); pin the dependencies here.
cp "${CASE_DIR}/fixtures/Cargo.lock" Cargo.lock
RUSTFLAGS="--cfg tokio_unstable" cargo test --locked -p tokio --features full \
  --test rt_basic --test rt_local --test rt_metrics --test async_send_sync --no-run
