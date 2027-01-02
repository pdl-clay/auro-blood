---
name: auro-blood-regression-testing
description: Mandatory anti-regression testing workflow for Auro-Blood (Blood 0.0.28). Use before fixing any bug, adding a CLI/core/hot-reload feature, or upgrading the pinned Blood toolchain. Enforces RED -> GREEN -> LOCK, append-only regression_tests.blood suites, Blood native sanitizers (--guard, --release --guard --seeds 0:64, --asan), >=24B .rodata SSO testing, and Tier 0-3 CI gates.
---

# Auro-Blood Regression Testing Skill

Use this skill whenever fixing a bug, changing `auro-core` / `auro-hot` / `auro-cli`, or touching hot-reload / snapshot / docs / CI logic in `pdl-clay/auro-blood`.

## 1. The Rule of Iron (`RED -> GREEN -> LOCK`)

1. **RED first:** Before editing production code for any bug, add a failing test named `test "REG-NNN: <invariant>"` in `packages/<pkg>/regression_tests.blood` (or `scripts/test-hot-reload.sh` for real dynamic-linker `.so` behavior).
2. **Verify RED:** Run `blood test -k "REG-NNN"` and observe the exact failure.
3. **GREEN:** Apply the minimal root-cause fix without weakening types, adding catch-all error suppression, or relaxing assertions.
4. **LOCK:** Keep the test permanently in `packages/<pkg>/regression_tests.blood`.

## 2. Append-Only Protection (Never Weaken Tests)

- `packages/*/regression_tests.blood` files are **append-only**.
- **NEVER** delete, rename, `@skip`, or reduce `assert` counts in `regression_tests.blood`.
- `scripts/check-policy.py --base origin/main` enforces this mechanically in CI and fails unless a human maintainer attaches the `allow-regression-edit` PR label.

## 3. Blood `0.0.28` Testing Patterns (Use Instead of Real I/O or Flaky Hacks)

- **Zero-I/O CLI tests:** Inject `provide { std.sys.MemFs, std.sys.Process.Test, std.sys.Env.Test, std.sys.Stdio.Capture }` so Tier-1 tests never touch disk or spawn OS subprocesses.
- **Property tests (`std.Tape`):** Write `test "REG-NNN: ..." (seed: u64, mut t: std.Tape)` for serializers (`SnapshotEnvelope`) and state machines (`GenerationTable`). Run with `--seeds 0:64`; on failure, reproduce with `blood test --replay <token>` and lock the shrunk counterexample as a deterministic test.
- **`.rodata` 23-byte SSO trap:** Blood `0.0.28` inlines `str` values `<= 23` bytes by value. Any test proving `.rodata` pointer survival across guest `.so` reloads **must** store a static literal **`>= 24` bytes** in `genN`, promote `genN+1` without overwriting that field, and read it back afterwards.
- **Sanitizers:** Never combine `--guard` and `--asan` in the same `blood test` command (Blood `0.0.28` forbids it); run them as separate passes.

## 4. Equal Linux & Windows First-Class Priority (Hard Rule)

Linux (`x86_64`) and Windows (`x86_64`) have **equal first-class priority**. Stabilizing both platforms comes FIRST, before prioritizing macOS or any other platform. Never treat Windows as a secondary or best-effort target: every feature, bugfix, CLI command, path/filesystem/process change, and release gate must be designed and tested for BOTH Linux and Windows.

## 5. Full 4-Tier Pre-Push Gate Sequence & Windows Parity Gate

Run every command below and confirm zero errors / zero lint findings before committing or pushing:

```sh
python3 scripts/check-policy.py --base origin/main
python3 scripts/build-docs.py && rm -rf _site
blood check
blood lint
blood test --guard
blood test --release --guard --seeds 0:64
blood test --asan
./scripts/test-hot-reload.sh
./scripts/test-bundle.sh
```

**Windows parity gate (equal priority with Linux):** on Windows (or the local WinBoat Windows 11 VM), run:

```powershell
blood check
blood lint
blood test --guard
blood test --release --guard --seeds 0:64
blood build auro_cli.main -o auro.exe
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test-windows.ps1 -Auro .\auro.exe
```
