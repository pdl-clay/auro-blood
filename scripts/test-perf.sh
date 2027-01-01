#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

checker=scripts/check-perf.py

metric_budget() {
    python3 -c 'import json, sys; print(json.load(open("scripts/perf-budgets.json"))[sys.argv[1]])' "$1"
}

expect_failure() {
    if "$@" >/dev/null 2>&1; then
        echo "Expected failure: $*" >&2
        exit 1
    fi
}

for metric in dev_reload_ms cold_start_ms binary_payload_bytes idle_pss_kb; do
    budget=$(metric_budget "$metric")
    python3 "$checker" "$metric" 0 >/dev/null
    python3 "$checker" "$metric" "$budget" >/dev/null
    expect_failure python3 "$checker" "$metric" "$((budget + 1))"
done
expect_failure python3 "$checker" unknown_metric 1
expect_failure python3 "$checker" dev_reload_ms not-a-number
expect_failure python3 "$checker"

printf 'Perf budget checker: passed\n'
