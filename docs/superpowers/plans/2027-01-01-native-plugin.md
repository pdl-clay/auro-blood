# Trusted Linux Native Plugin Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Run a separately compiled trusted native log formatter on Linux.

**Architecture:** Create a separate `auro-plugin-native` package with an explicit-path CLI and a narrowly scoped C wrapper for the Linux loader. A standalone Blood `cdylib` exposes only a version probe and a buffer-based formatter. Leave the RPC and hot-reload paths unchanged.

**Tech Stack:** Blood 0.0.28, Linux/glibc `libdl`, C ABI, shell integration test.

**Spec:** `docs/superpowers/specs/2027-01-01-native-plugin-design.md`

## Global Constraints

- Keep Blood 0.0.28 and start on glibc Linux only.
- The chosen library and dependencies must be trusted; never describe ABI checking as isolation. No discovery, loading through `PATH`, host service callbacks, shared Blood runtime, or `dlclose`.
- Pass borrowed input and a separate 4096-byte host buffer. Accept a positive result length within capacity and valid UTF-8 only. Zero from a Blood trap is never accepted as success.

## Review Focus

- A missing library must map to a load error rather than a formatter error.
- An ABI mismatch must return before any formatter call, even when the symbol exists.
- The selected library must own its exports; a dependency must not supply a missing entry point.
- No bytes may be printed for invalid UTF-8, a zero/negative length, or an out-of-bounds reported length.
- UTF-8 byte lengths and empty input must survive the ABI boundary.

### Task 1: Native ABI and Linux example

**Files:** Add `packages/auro-plugin-native/{package.blood,lib.blood,native_loader.c}`, `examples/native-log-format-plugin/{package.blood,lib.blood,README.md}`, `scripts/test-plugin-native.sh`, and its fixtures in `scripts/fixtures/plugin-native/`. Update `workspace.blood`, `CHANGELOG.md`, `AGENTS.md`, and `llms.txt`.

**Interfaces:** `auro_plugin_native.main()` takes an absolute `.so` path and line. `uint32_t auro_plugin_abi_version(void)` returns 1; `int32_t auro_plugin_format_v1(const uint8_t *, size_t, uint8_t *, size_t)` returns a positive length or failure. The host reports distinct usage, load, missing-export, ABI, and result failures. The plugin produces `[NATIVE] ` followed by the selected line.

- [ ] Add `scripts/test-plugin-native.sh` and independent native fixtures for incompatible ABI, a missing export, a dependency-only export, out-of-bounds length, bad UTF-8, and zero (the trap return convention). Test the real plugin with Unicode and empty input. Expect the first run to fail because `auro_plugin_native.main` does not exist.
- [ ] Implement one host-to-C FFI symbol. Use `RTLD_NOW | RTLD_LOCAL`, resolve the version and format symbols from the selected object, and reject errors before reading any plugin-reported bytes. Build the example with `--emit cdylib` and document how to run it and what trust it requires.
- [ ] Run `bash scripts/test-plugin-native.sh`, `bash scripts/test-plugin-rpc.sh`, scoped Blood check/lint for both new packages, and `python3 scripts/check-policy.py --base origin/main`. Keep the native integration test in the repository.
