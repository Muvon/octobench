#!/usr/bin/env bash
set -euo pipefail

# With and without the unstable flag, as the feature must not leak into stable builds.
cargo check --offline -p tokio --features full
RUSTFLAGS="--cfg tokio_unstable" cargo check --offline -p tokio --features full
RUSTFLAGS="--cfg tokio_unstable" cargo check --offline -p tokio --no-default-features --features rt
mapfile -t changed < <(git diff --name-only --diff-filter=d HEAD -- 'tokio/src/**/*.rs'; git ls-files --others --exclude-standard -- 'tokio/src/**/*.rs')
[[ ${#changed[@]} -gt 0 ]] || { echo "no source changes" >&2; exit 1; }
rustfmt --check --edition 2021 --config skip_children=true "${changed[@]}" 2>/dev/null || rustfmt --check --edition 2021 "${changed[@]}"
