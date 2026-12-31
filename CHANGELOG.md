# Changelog

All notable changes to **Auro-Blood** are documented in this file.

> **Maintainer & AI Agent Rule (`AGENTS.md`):** Every feature, fix, breaking, or doc PR **must** add a concise entry under `## [Unreleased]` using the categories `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Docs`, or `Security`. Pure chore, CI-only, and Dependabot PRs are exempt.

The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) starting at `0.1.0`.

## [Unreleased]

### Added
- **Phase 1 — Hot Native (in progress):**
  - `auro_core`: added `@derive(std.Json)` versioned `SnapshotEnvelope`, `encode_snapshot`/`decode_snapshot` (detecting explicit version bumps, struct field drift without version bump, and corrupt JSON), and `ReloadTrace` JSON timing trace formatter.
  - `auro_hot`: added `outcome_label` for machine-readable reload trace output.
  - `auro_cli`: implemented `new <dir>` (scaffolding a complete `shared/` + `view/` + `host/` hot-reloadable Blood workspace, tested with `std.sys.MemFs`) and `dev [dir]` (building `--export-rt` host + `--emit dylib --state-type` guest, executing it, and emitting a JSON `ReloadTrace`).
  - `scripts/test-hot-reload.sh`: automated Tier-2 headless integration test wired into CI, verifying `auro new` → `auro dev` → multi-generation `gen1 -> gen2 -> gen3_mismatch` `.so` swaps in a single process (preserving state & `.rodata` strings and returning exit `3` on ABI mismatch).
- **Phase 0 Blood Workspace (`workspace.blood` pinned to `toolchain: "0.0.28"`):**
  - `packages/auro-core`: `AppConfig` validation (including `NaN`/`Infinity` guards), `SnapshotRestoreOutcome`, and labelled restart formatting (`restarted (state restored|reset: ...)`).
  - `packages/auro-hot`: `GenerationTable` (`stage_load` decoupled from `commit_active`, enforcing the `.rodata`-safe no-`dlclose` retention invariant) and `ReloadOutcome` ABI-probe classification.
  - `packages/auro-cli`: `auro_cli.main` CLI returning proper `u8` exit codes (`doctor`, `version`, `help`, exit `2` on invalid/extra args).
  - `blood-lint.json` enabling Blood's official `lexicon` naming lints.
- **Bilingual Open-Source Governance (EN & PT-BR):**
  - `README.md` and `README.pt-BR.md` with Brazilian open-source project highlight and measured Linux/Wayland baseline (`Blood 0.0.28` + `wgpu-native v29.0.1.1`).
  - `ROADMAP.md` and `ROADMAP.pt-BR.md` covering Phases 0–5 with objective exit criteria.
  - `CONTRIBUTING.md` / `CONTRIBUTING.pt-BR.md`, `CODE_OF_CONDUCT.md` / `CODE_OF_CONDUCT.pt-BR.md`, `SECURITY.md`, and verbatim dual `LICENSE-MIT` / `LICENSE-APACHE`.
- **AI-Optimized Repository Context & Discoverability:**
  - `AGENTS.md`, `CLAUDE.md`, and `llms.txt` documenting architecture, Blood `0.0.28` native introspection tools (`blood map`, `blood show`, `blood pkg search`, `blood guide`), `0.0.x` upgrade sequence, testing tiers, and verification gates.
  - `context7.json` for Context7 MCP documentation indexing (excluding non-English `.pt-BR.md` files and publishing Blood/hot-reload rules).
  - `scripts/build-docs.py` and `.github/workflows/docs.yml` publishing GitHub Pages (`https://pdl-clay.github.io/auro-blood/`) with `/llms.txt`, `/llms-full.txt`, `robots.txt`, and `sitemap.xml`.
- **GitHub Automation & Templates:**
  - Hardened `.github/workflows/ci.yml` (`contents: read`, SHA-pinned `actions/checkout` and `actions/cache`, single-stage `--version 0.0.28` install, `BLOOD_PIN` sync check, `blood check`/`test`/`lint`, and CLI smoke/negative tests).
  - `.github/dependabot.yml`, `.github/CODEOWNERS`, YAML issue forms, and PR template.

### Fixed
- Replaced `LICENSE-APACHE` with verbatim canonical Apache License 2.0 text (restoring Section 9 contributor indemnification and SPDX compliance).
- Guarded `NaN` and `Infinity` window dimensions in `auro_core.validate_config` and decoupled `GenerationTable.stage_load` from `commit_active` so ABI-incompatible dylibs never overwrite `active_handle`.
- Updated `auro_cli.main` to exit with status `2` on unknown subcommands or extra arguments.

### Docs
- Added `docs/README.md`, `docs/architecture/hot-reload.md` (covering composite `State`/`Msg` ABI guarding and `AbiMismatch` vs `SnapshotRestoreOutcome`), and `docs/reference/platform-support.md`.
