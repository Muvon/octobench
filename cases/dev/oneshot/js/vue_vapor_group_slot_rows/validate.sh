#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/vuejs/core"
GOLD_SHA="0b2d4b8edae1bb454770545089a7050633737efb"

git fetch -q --depth 1 "${REPO_URL}" "${GOLD_SHA}"

# Restore the whole upstream test and support trees, including shared helpers, so
# agent edits cannot replace the tests. The gold source change touches none of them.
support_paths=()
while IFS= read -r path; do
  case "${path}" in
    */__tests__/*|scripts/*|packages/runtime-test/*|package.json|*/package.json|\
    vite*|*/vite*|vitest*|*/vitest*|*.config.*|tsconfig*|*/tsconfig*|\
    pnpm-lock.yaml|pnpm-workspace.yaml|.npmrc|packages/global.d.ts|env.d.ts)
      support_paths+=("${path}")
      ;;
  esac
done < <(git ls-tree -r --name-only "${GOLD_SHA}")
git checkout -q "${GOLD_SHA}" -- "${support_paths[@]}"
for test_dir in packages/*/__tests__ scripts packages/runtime-test; do
  git -c safe.directory='*' clean -fdq -- "${test_dir}"
done

NO_COLOR=1 FORCE_COLOR=0 pnpm exec vp test run --project unit-jsdom --reporter=default \
  --passWithNoTests=false \
  packages/runtime-vapor/__tests__/vdomInteropTransition.spec.ts \
  packages/runtime-vapor/__tests__/hydration/interopTransition.spec.ts \
  packages/runtime-vapor/__tests__/components/TransitionGroup.spec.ts \
  packages/runtime-vapor/__tests__/components/Transition.spec.ts
