# Linux Debian Package Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `auro bundle --deb` produces a valid amd64 Debian package and BLAKE3 sidecar from the staged Linux AppDir.

**Architecture:** Add pure Debian metadata/name validation and an `ar` writer in `packages/auro-bundle/deb.blood`. Build a staged Debian data/control tree with the existing `tar` process dependency, then write the `.deb` and checksum. Wire a `--deb` boolean through the CLI and reject unsupported targets (Windows, macOS, and non-x86_64 hosts) before output creation.

**Tech Stack:** Blood 0.0.28, `std.sys.Fs`, `std.sys.Process`, `std.bytes.Bytes`, `std.hash.blake3`, GNU tar/gzip.

**Spec:** `docs/superpowers/specs/2027-01-01-linux-deb-package-design.md`

## Global Constraints

- Linux x86_64 only; preserve existing `.tar.gz`, AppDir, manifest, and Windows zip behavior.
- Validate Debian package name/version/decription inputs before creating output; reject newlines/control bytes.
- `--deb` on unsupported targets fails before any directory or archive is created.
- No new external build dependency beyond `tar`/`gzip`; write the `ar` container in Blood.
- Keep temporary staging cleaned up on both success and failure.

## Review Focus

- Debian package names are stricter than `BundleSpec.app_name`; uppercase, underscores, one-character names, and leading punctuation must be rejected before staging.
- Versions must start with a digit and reject underscore/non-Debian characters without weakening existing bundle version rules.
- Control text must contain the exact validated fields and no injected lines.
- The `.deb` member order and ar headers must be valid (`debian-binary`, `control.tar.gz`, `data.tar.gz`), and the data payload must preserve executable mode.
- Windows and other unsupported `--deb` targets must not create the output directory.

### Task 1: Debian package builder and CLI flag

**Files:** Create `packages/auro-bundle/deb.blood`; modify `packages/auro-bundle/regression_tests.blood`, `packages/auro-cli/main.blood`, `packages/auro-cli/regression_tests.blood`, `scripts/test-bundle.sh`, `docs/reference/platform-support.md`, `AGENTS.md`, `llms.txt`, `CHANGELOG.md`, `ROADMAP.md`, `ROADMAP.pt-BR.md`, `README.md`, `README.pt-BR.md`.

**Interfaces:** `auro_bundle.validate_deb_spec(BundleSpec) -> Result<(), BundleError>`, `render_deb_control(BundleSpec, u64) -> Result<str, BundleError>`, `deb_archive_filename(BundleSpec) -> Result<str, BundleError>`, `build_linux_deb(out_dir: str, appdir: str, spec: BundleSpec) -> Result<DebOutput, BundleError> needs { std.sys.Fs, std.sys.Process }`. CLI `bundle` accepts boolean `--deb`.

- [ ] **Step 1:** Add failing `REG-037` tests in `packages/auro-bundle/regression_tests.blood` for control rendering, Debian filename, and invalid Debian name/version/description; add failing `REG-038` tests in `packages/auro-cli/regression_tests.blood` for `--deb` parsing and Windows early rejection. Run `blood test -k REG-037` and `blood test -k REG-038` and expect refusals/failures due to missing functions/fields.
- [ ] **Step 2:** Implement `deb.blood` with validation, control rendering, Debian filename, staged data/control tarballs, deterministic ar writer, `.deb` + `.blake3` output, and staging cleanup.
- [ ] **Step 3:** Wire `include_deb` through `Command::Bundle`, `BundleCliRequest`, parsing, help text, and `run_bundle` (early Windows rejection and Linux deb creation); update existing REG-022/REG-024 literals for the new field.
- [ ] **Step 4:** Extend `scripts/test-bundle.sh` to build `--deb`, validate the ar/control/data archives, executable mode, and reject a non-Debian name; run it and scoped check/lint. Update docs/roadmap/changelog/indexes.
- [ ] **Step 5:** Run the full Linux gate sequence and `scripts/test-windows.ps1` in WinBoat, then make a local commit only if all pass; do not push.
