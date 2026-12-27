#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/vercel/streamdown"
BASE_SHA="49c4b53021145adc8214563d150f11e93944d420"

git config --global --add safe.directory "$(pwd)" || true
git init -q .
git remote add origin "${REPO_URL}"
git fetch -q --depth 1 origin "${BASE_SHA}"
git checkout -q "${BASE_SHA}"
git checkout -q -B main
git remote remove origin

export COREPACK_ENABLE_DOWNLOAD_PROMPT=0 CI=1
corepack enable
# Only the library packages: the website and the test app are not part of the tasks.
pnpm install --frozen-lockfile --filter . --filter "./packages/*"
# The component package imports the built output of its sibling packages.
pnpm --filter "./packages/*" build
