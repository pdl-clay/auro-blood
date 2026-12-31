# Changelog

All notable changes to **Auro-Blood** are documented in this file.

> **Maintainer & AI Agent Rule (`AGENTS.md`):** Every PR or meaningful change **must** add a concise entry under `## [Unreleased]` using the categories `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Docs`, or `Security`. Keep entries user- and contributor-facing (what changed and why, not raw diff narration).

The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) starting at `0.1.0`.

## [Unreleased]

### Added
- **Phase 0 Blood Workspace (`workspace.blood` pinned to `toolchain: "0.0.28"`):**
  - `packages/auro-core`: `AppConfig` validation, `LifecycleState`, versioned `SnapshotCompat`, and labelled restart formatting (`restarted (state restored|reset: schema mismatch)`).
  - `packages/auro-hot`: `GenerationTable` (enforcing the `.rodata`-safe no-`dlclose` retention invariant in dev) and `ReloadOutcome` ABI-probe classification.
  - `packages/auro-cli`: `auro_cli.main` CLI with `doctor`, `version`, and `help` commands.
- **Bilingual Open-Source Governance (EN & PT-BR):**
  - `README.md` and `README.pt-BR.md` with Brazilian open-source project highlight and measured Linux/Wayland baseline (`Blood 0.0.28` + `wgpu-native v29.0.1.1`).
  - `ROADMAP.md` and `ROADMAP.pt-BR.md` covering Phases 0–5 with objective exit criteria.
  - `CONTRIBUTING.md` / `CONTRIBUTING.pt-BR.md`, `CODE_OF_CONDUCT.md` / `CODE_OF_CONDUCT.pt-BR.md`, `SECURITY.md`, and dual `LICENSE-MIT` / `LICENSE-APACHE`.
- **AI-Optimized Repository Context:**
  - `AGENTS.md`, `CLAUDE.md`, and `llms.txt` documenting architecture, Blood `0.0.28` invariants, mandatory changelog updates, and verification gates.
- **GitHub Automation & Templates:**
  - Hardened `.github/workflows/ci.yml` (`contents: read`, concurrency cancellation, job timeout) running `blood check`, `blood test`, `blood lint`, and CLI `doctor` smoke test.
  - `.github/dependabot.yml` for GitHub Actions updates, `.github/CODEOWNERS`, YAML issue forms, and PR template.

### Docs
- Added `docs/README.md`, `docs/architecture/hot-reload.md`, and `docs/reference/platform-support.md`.
