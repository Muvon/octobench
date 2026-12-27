#!/usr/bin/env bash
set -euo pipefail

GOLD_SHA="1f8d97c74d7f0d86201b804ee7dc39a5a53cce2e"
TEST_PATHS=(
  tokio/tests/rt_event_loop.rs
  tokio/tests/support/event_loop.rs
  tokio/tests/async_send_sync.rs
)
# Existing runtime behaviour that shares the scheduler and drivers with the new API.
REGRESSIONS=(rt_basic rt_local rt_metrics rt_unstable_metrics rt_handle_block_on rt_time_start_paused
  rt_busy_tick rt_common_before_park time_pause time_sleep)

git remote add origin https://github.com/tokio-rs/tokio 2>/dev/null || true
git fetch -q --depth 1 origin "${GOLD_SHA}"
git checkout -q "${GOLD_SHA}" -- "${TEST_PATHS[@]}"
for name in "${REGRESSIONS[@]}"; do
  git checkout -q "${GOLD_SHA}" -- "tokio/tests/${name}.rs"
done

export RUSTFLAGS="--cfg tokio_unstable"
targets=(--test rt_event_loop --test async_send_sync)
for name in "${REGRESSIONS[@]}"; do
  targets+=(--test "${name}")
done
cargo test --offline -p tokio --features full "${targets[@]}"
