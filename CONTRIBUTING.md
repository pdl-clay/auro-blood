# Contributing to Auro-Blood

**English** · [Português (Brasil)](CONTRIBUTING.pt-BR.md)

Thank you for your interest in contributing to **Auro-Blood**, a Brazilian open-source native desktop framework for the [Blood](https://blood-lang.org) programming language. Contributions, issues, and discussions are welcome in both **English** and **Brazilian Portuguese (PT-BR)**.

---

## Code of Conduct

All participation in this project is governed by our [Code of Conduct](CODE_OF_CONDUCT.md) ([PT-BR](CODE_OF_CONDUCT.pt-BR.md)).

---

## Development Setup

1. Install the pinned Blood toolchain (`0.0.28`) directly in one step:

   ```sh
   curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28
   export PATH="$HOME/.blood/bin:$PATH"
   blood toolchain default 0.0.28
   ```

2. Clone and verify the workspace:

   ```sh
   git clone https://github.com/pdl-clay/auro-blood
   cd auro-blood
   blood check
   blood test
   ```

3. Pure Blood workspace checks require Clang 16+. For native GPU window work on Linux, install Clang 19+, Vulkan drivers, Wayland/XCB/xkbcommon/FreeType/HarfBuzz/Fontconfig dev libraries, and `wgpu-native v29`. Run `blood run auro_cli.main -- doctor` to inspect your environment.
4. **Linux (`x86_64`) and Windows (`x86_64`) are equal first-class targets.** Every behavior change must work on both; a Linux-only change is incomplete unless explicitly documented as Linux-only. On Windows, verify with `blood check`, `blood lint`, `blood test --guard`, `blood test --release --guard --seeds 0:64`, and `scripts/test-windows.ps1`.

---

## Workflow & Pull Requests

- **Small, focused PRs.** One feature, fix, or refactor per PR.
- **Compiler pinning.** Do not bump `toolchain` in `workspace.blood` inside unrelated PRs; compiler upgrades happen in dedicated PRs using `blood rewrite`.
- **Tests required.** Add deterministic regressions to the append-only `packages/*/regression_tests.blood` suites for every behavior change, following the `RED -> GREEN -> LOCK` workflow (enforced by `scripts/check-policy.py`, which rejects edits that remove or weaken existing assertions). Use Blood's `provide` with in-memory services (`std.sys.MemFs`, `std.sys.Clock.Fixed`) whenever possible so tests stay fast and offline.
- **Update `CHANGELOG.md`.** Add a concise entry under `## [Unreleased]` for feature, fix, breaking, or doc PRs (pure chore, CI-only, and Dependabot PRs are exempt).
- **Run checks before pushing:**

  ```sh
  python3 scripts/check-policy.py --base origin/main
  blood check
  blood lint
  blood test --guard
  blood test --release --guard --seeds 0:64
  blood test --asan
  blood run auro_cli.main -- doctor
  ```

  Run the E2E scripts relevant to your change: `scripts/test-hot-reload.sh`, `scripts/test-bundle.sh`, `scripts/test-desktop-autostart.sh`, `scripts/test-gpu-bundle.sh`, `scripts/test-plugin-rpc.sh`, `scripts/test-plugin-native.sh`, `scripts/test-webview-docs.sh`, `scripts/test-perf.sh`, and `scripts/test-windows.ps1` on Windows.

- **Bilingual user-facing docs.** Root docs (`README*`, `ROADMAP*`, `CONTRIBUTING*`, `CODE_OF_CONDUCT*`, `SECURITY.md`) are bilingual EN + PT-BR; deep technical specs under `docs/**` are canonical English. Keep both languages in sync when editing root docs.

---

## Licensing of Contributions

Auro-Blood is dual-licensed under [MIT](LICENSE-MIT) and [Apache-2.0](LICENSE-APACHE). Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in Auro-Blood is dual-licensed under the same terms, without any additional terms or conditions.
