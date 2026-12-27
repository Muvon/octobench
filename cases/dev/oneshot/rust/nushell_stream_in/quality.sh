#!/usr/bin/env bash
set -euo pipefail

cargo fmt --all -- --check
cargo check --locked --offline -p nu-engine -p nu-parser -p nu-command
