#!/usr/bin/env python3
"""Compare measured performance metrics with the checked-in budgets."""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
BUDGETS = ROOT / "perf-budgets.json"


def fail(message: str) -> int:
    print(f"PERF ERROR: {message}", file=sys.stderr)
    return 1


def load_budgets() -> dict[str, int] | None:
    try:
        data = json.loads(BUDGETS.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"PERF ERROR: cannot read {BUDGETS.name}: {exc}", file=sys.stderr)
        return None
    if not isinstance(data, dict) or not data:
        print(f"PERF ERROR: {BUDGETS.name} must be a non-empty JSON object", file=sys.stderr)
        return None
    for metric, budget in data.items():
        if (
            not isinstance(metric, str)
            or not metric
            or isinstance(budget, bool)
            or not isinstance(budget, int)
            or budget <= 0
        ):
            print(f"PERF ERROR: invalid budget {metric!r}: {budget!r}", file=sys.stderr)
            return None
    return data


def main(argv: list[str]) -> int:
    if len(argv) < 3 or (len(argv) - 1) % 2 != 0:
        print("Usage: check-perf.py <metric> <value> [<metric> <value> ...]", file=sys.stderr)
        return 2
    budgets = load_budgets()
    if budgets is None:
        return 1

    ok = True
    for i in range(1, len(argv), 2):
        metric = argv[i]
        raw_value = argv[i + 1]
        if metric not in budgets:
            print(f"PERF ERROR: unknown metric '{metric}'", file=sys.stderr)
            ok = False
            continue
        try:
            value = int(raw_value)
        except ValueError:
            print(f"PERF ERROR: invalid value for {metric}: {raw_value!r}", file=sys.stderr)
            ok = False
            continue
        if value < 0:
            print(f"PERF ERROR: negative value for {metric}: {value}", file=sys.stderr)
            ok = False
            continue
        budget = budgets[metric]
        if value > budget:
            print(f"PERF ERROR: {metric}={value} exceeds budget {budget}", file=sys.stderr)
            ok = False
        else:
            print(f"ok: {metric}={value} <= {budget}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
