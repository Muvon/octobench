#!/usr/bin/env bash
set -euo pipefail

python -m compileall -q -x '(^|/)(test|typeshed)(/|$)' mypy
python -m mypy --config-file mypy_self_check.ini -p mypy
