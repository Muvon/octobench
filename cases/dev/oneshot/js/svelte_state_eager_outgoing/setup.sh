#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/sveltejs/svelte"
BASE_SHA="2a6fd9a1108225efd3c587d0da05dfbe096de4f7"

git config --global --add safe.directory "$(pwd)" || true
git init -q .
git remote add origin "${REPO_URL}"
git fetch -q --depth 1 origin "${BASE_SHA}"
git checkout -q "${BASE_SHA}"
git checkout -q -B main
git remote remove origin

export COREPACK_ENABLE_DOWNLOAD_PROMPT=0 CI=1 PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
corepack enable
pnpm install --frozen-lockfile
