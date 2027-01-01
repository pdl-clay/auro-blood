#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

checker=scripts/check-perf.py

budget=$(python3 -c 'import json; print(json.load(open("scripts/perf-budgets.json"))["warm_reload_ms"])')

python3 "$checker" warm_reload_ms 0 >/dev/null
python3 "$checker" warm_reload_ms "$budget" >/dev/null

expect_failure() {
    if "$@" >/dev/null 2>&1; then
        echo "Expected failure: $*" >&2
        exit 1
    fi
}

expect_failure python3 "$checker" warm_reload_ms "$((budget + 1))"
expect_failure python3 "$checker" unknown_metric 1
expect_failure python3 "$checker" warm_reload_ms not-a-number
expect_failure python3 "$checker"

printf 'Perf budget checker: passed\n'
