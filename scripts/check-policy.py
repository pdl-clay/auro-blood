#!/usr/bin/env python3
"""Tier-0 policy, AI-index integrity, and append-only regression-test guard."""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def fail(msg: str) -> None:
    print(f"POLICY ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def check_blood_pin() -> str:
    ws_text = (ROOT / "workspace.blood").read_text(encoding="utf-8")
    m_ws = re.search(r'toolchain:\s*"([^"]+)"', ws_text)
    if not m_ws:
        fail("workspace.blood missing toolchain pin")
    ws_pin = m_ws.group(1)

    core_text = (ROOT / "packages/auro-core/lib.blood").read_text(encoding="utf-8")
    m_core = re.search(r'BLOOD_PIN:\s*str\s*=\s*"([^"]+)"', core_text)
    if not m_core:
        fail("packages/auro-core/lib.blood missing BLOOD_PIN")
    code_pin = m_core.group(1)

    if ws_pin != code_pin:
        fail(f"BLOOD_PIN mismatch: workspace.blood='{ws_pin}' vs auro_core.BLOOD_PIN='{code_pin}'")

    print(f"ok: BLOOD_PIN synced ({ws_pin})")
    return ws_pin


def check_context7() -> None:
    path = ROOT / "context7.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"context7.json invalid JSON: {exc}")

    if not data.get("rules"):
        fail("context7.json must declare non-empty rules")

    for fname in data.get("excludeFiles", []):
        if not (ROOT / fname).exists():
            fail(f"context7.json excludeFiles entry does not exist: {fname}")

    print("ok: context7.json valid and excludeFiles exist")


def check_llms_txt() -> None:
    text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
    if not links:
        fail("llms.txt has no links")
    for target in links:
        if target.startswith(("http://", "https://", "#")):
            continue
        clean = target.split("#", 1)[0]
        if not (ROOT / clean).exists():
            fail(f"llms.txt broken local link: {target}")
    print(f"ok: llms.txt ({len(links)} links verified)")


def check_bilingual_phase_parity() -> None:
    for en_name, pt_name in [("README.md", "README.pt-BR.md"), ("ROADMAP.md", "ROADMAP.pt-BR.md")]:
        en = (ROOT / en_name).read_text(encoding="utf-8")
        pt = (ROOT / pt_name).read_text(encoding="utf-8")
        en_phases = len(re.findall(r"^\| [0-5] \|", en, re.MULTILINE))
        pt_phases = len(re.findall(r"^\| [0-5] \|", pt, re.MULTILINE))
        if en_phases != pt_phases:
            fail(f"Phase table count mismatch: {en_name} ({en_phases}) vs {pt_name} ({pt_phases})")
    print("ok: EN/PT-BR phase tables in sync")


def check_regression_lock(base_ref: str | None) -> None:
    labels = {l.strip() for l in os.environ.get("PR_LABELS", "").split(",") if l.strip()}
    if "allow-regression-edit" in labels:
        print("ok: regression lock bypassed via allow-regression-edit PR label")
        return

    reg_files = sorted(ROOT.glob("packages/*/regression_tests.blood"))
    if not reg_files:
        fail("No packages/*/regression_tests.blood files found")

    for rf in reg_files:
        for lineno, line in enumerate(rf.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.lstrip()
            if not stripped.startswith("//") and "@skip" in stripped:
                fail(f"@skip is forbidden in append-only regression suite: {rf.relative_to(ROOT)}:{lineno}")

    if not base_ref:
        print(f"ok: regression suites scanned ({len(reg_files)} files, no base diff)")
        return

    probe = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", base_ref],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if probe.returncode != 0:
        print(f"ok: base ref '{base_ref}' not available locally; skipped diff lock")
        return

    diff = subprocess.run(
        ["git", "diff", "--unified=0", base_ref, "--", "packages/*/regression_tests.blood"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout

    removed_tests = [
        line for line in diff.splitlines() if line.startswith("-") and not line.startswith("---") and 'test "REG-' in line
    ]
    if removed_tests:
        fail(
            "Deleted/renamed REG-NNN test(s) without `allow-regression-edit` label:\n"
            + "\n".join(removed_tests)
        )

    removed_asserts = sum(
        1 for line in diff.splitlines() if line.startswith("-") and not line.startswith("---") and "assert " in line
    )
    added_asserts = sum(
        1 for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++") and "assert " in line
    )
    if removed_asserts > added_asserts:
        fail(
            f"Assertion count decreased in regression_tests.blood (-{removed_asserts}/+{added_asserts}) "
            "without `allow-regression-edit` label"
        )

    print(f"ok: append-only regression lock clean against {base_ref}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=None, help="Git base ref for append-only regression diff check")
    args = parser.parse_args()

    check_blood_pin()
    check_context7()
    check_llms_txt()
    check_bilingual_phase_parity()
    check_regression_lock(args.base)


if __name__ == "__main__":
    main()
