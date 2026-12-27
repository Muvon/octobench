#!/usr/bin/env bash
set -euo pipefail

export COREPACK_ENABLE_DOWNLOAD_PROMPT=0 CI=1

# Lint and format only what the agent changed.
mapfile -t changed < <(git diff --name-only --diff-filter=d HEAD -- 'packages/svelte/src/**/*.js'; git ls-files --others --exclude-standard -- 'packages/svelte/src/**/*.js')
[[ ${#changed[@]} -gt 0 ]] || { echo "no source changes" >&2; exit 1; }
pnpm exec eslint --quiet "${changed[@]}"
pnpm exec rsvelte format --check "${changed[@]}"
