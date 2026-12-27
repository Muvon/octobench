#!/usr/bin/env bash
set -euo pipefail

GOLD_SHA="f916714a476a0f9054aad73bb36c5d03f0125bdf"
export COREPACK_ENABLE_DOWNLOAD_PROMPT=0 CI=1

git remote add origin https://github.com/sveltejs/svelte 2>/dev/null || true
git fetch -q --depth 1 origin "${GOLD_SHA}"
# Upstream tests and test configuration, so agent edits cannot bypass them.
git checkout -q "${GOLD_SHA}" -- packages/svelte/tests vitest.config.js vitest-reporter.js vitest-xhtml-environment.ts package.json
git -c safe.directory='*' clean -fdxq -- packages/svelte/tests

# The changed samples run inside the complete runtime and signal suites, which
# also catch regressions in scheduling.
pnpm test runtime-runes signals
