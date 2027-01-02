# Changelog

All notable changes to **Auro-Blood** are documented in this file.

> **Maintainer & AI Agent Rule (`AGENTS.md`):** Every feature, fix, breaking, or doc PR **must** add a concise entry under `## [Unreleased]` using the categories `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Docs`, or `Security`. Pure chore, CI-only, and Dependabot PRs are exempt.

The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html) starting at `0.1.0`.

## [Unreleased]

### Docs
- Refreshed the bilingual README benchmark table (EN/PT-BR) with directly measured same-machine 2027-01-02 comparisons of the minimal Counter + Dark/Light app across Electron `45.8.3`, Tauri v2 `2.13.1`, and Auro-Blood `pkg/ui` (package sizes, idle full-tree PSS RAM, cold start, and Blood warm-loop timings).
- Synchronized the bilingual root documentation with the implemented codebase: Linux (`x86_64`) and Windows (`x86_64`) first-class platform wording, accurate architecture diagram (`auro-cli` commands and `auro-desktop` layers), honest Phase 1/Phase 2 roadmap scope and deferred work, contributor verification gates and append-only regression suites, plus refreshed technical specs, AI indexes, and static docs portal.

### Added
- Desktop essentials: `auro-desktop` adds per-app `AppDirs` (Linux XDG + Windows AppData), native `message`/`ask`/`confirm` dialogs (zenity/kdialog on Linux, PowerShell message boxes in `auro-desktop-windows`, `DesktopHost.Memory` double), typed `AppStore` JSON persistence with atomic saves, OS theme/locale detection, and custom-scheme deep-link validation with Linux XDG handler installation and Windows HKCU registry rendering; Windows dialog script coverage `REG-103w`; `REG-102`–`REG-106`.
- Updater transport and release flow: `auro-update` adds multi-platform `latest.json` feed building/merging (`upsert_feed_platform`), a bounded HTTPS `UpdateTransport` seam (`Memory` double; `check_remote_update`/`download_and_verify_update` with size/BLAKE3/Ed25519 checks), and pure-Blood safe ZIP extraction (`extract_zip_safe` rejecting traversal, absolute/drive/ADS paths, symlinks, oversized/too-many entries, bad CRCs, unsupported methods, and DEFLATE bombs); `auro bundle` adds `--emit-update-manifest <latest.json>` with `--update-url`, `--update-key`, `--update-key-id`, `--update-channel`, and `--update-notes`; `auro update check|download` use a `curl`/`curl.exe` HTTPS transport with `--proto =https --proto-redir =https`; `REG-110`–`REG-114`.
- Windows plugin parity: `auro-plugin` adds a validated drive-absolute Windows RPC host with a `SYSTEMROOT`-only scrubbed environment and the same bounded JSON RPC grants; `auro-plugin-native` adds Windows `LoadLibraryW` loading with strict Linux/Windows path validation and no unloading; `REG-118`–`REG-121`.
- Linux single-file Flatpak bundles: `auro bundle --flatpak` derives a three-segment `org.auro.<sanitized>` application ID, stages minimal-sandbox metadata (`org.freedesktop.Platform/x86_64/24.08`, Wayland/fallback-X11, DRI, IPC; no host filesystem or network), `.desktop` and scalable SVG exports, app-private `--wgpu` paths, then runs `flatpak build-export`/`build-bundle` (or `FLATPAK`) to write `<app>-<version>-x86_64.flatpak` with a `.blake3` sidecar; `--flatpak` requires Linux x86_64; `REG-100`/`REG-101`.
- AppImage and Windows installer formats: `auro bundle --appimage` stages `<app>.AppDir` icons (`.svg`/`.DirIcon`), runs `appimagetool` (or `APPIMAGETOOL`) with `ARCH=x86_64`, writes `<app>-<version>-x86_64.AppImage`, and emits a `.blake3` sidecar; `--nsis` renders an escaped NSIS script, runs `makensis` (or `MAKENSIS`), and writes `<app>-<version>-windows-x86_64-nsis-setup.exe`; `--msi` validates SemVer-to-MSI numeric versions, derives a deterministic UUIDv5-formatted UpgradeCode from BLAKE3, renders ICE-clean WiX v3 source, runs `candle.exe`/`light.exe` with `-sval`, and writes `<app>-<version>-windows-x86_64.msi`; `REG-094`–`REG-097` and Windows E2E `REG-098`/`REG-099`.
- Updater parity: `auro-update` adds `UpdateFeed`/`PlatformRelease` multi-platform `latest.json` parsing/validation/rendering, SemVer+channel resolution, `TrustedKey` keyring rotation (`verify_release_manifest_with_keyring`), `install_release_from_path`, key hex/signing-seed helpers, and CLI `auro update keygen`/`sign`; `auro-desktop` adds `relaunch_current_process`; `REG-090`–`REG-093`.
- Pure-Blood Linux package exporters: `auro bundle --rpm` writes RPM v4 `.rpm` packages (lead, signature/main headers with SHA-256 and file digests, SVR4 `newc` cpio payload compressed with gzip) and `--arch-pkg` writes Arch Linux `.pkg.tar.zst` packages (`.PKGINFO`, POSIX ustar tar, zstd); both share the Debian install layout (including app-private `--wgpu` paths) and emit `.blake3` sidecars; `REG-083`–`REG-085`.
- Pure-Blood Windows packaging and self-extracting installer: a deterministic ZIP writer (STORE/DEFLATE + CRC32) replaces the `tar.exe` dependency; `auro bundle --installer` builds `<app>-<version>-windows-x86_64-setup.exe` with an `AUROSFX1` trailer (ZIP offset/length + BLAKE3), a generated std-only Blood setup stub (`--verify-only`, `--silent`/`/S`, `--dir`, `--uninstall`), and a `.blake3` sidecar; `REG-087`, `REG-088`, and Windows E2E `REG-089`.
- Windows desktop parity: `auro_desktop_windows.DesktopHost.Windows` (direct `powershell.exe -EncodedCommand` scripts with validated quoted literals, shared URL/path guards, no shell) and HKCU Run autostart (`format_windows_autostart_command`, `enable_windows_autostart`, `disable_windows_autostart`, `is_windows_autostart_enabled`); `REG-073`–`REG-076`.
- Signed updates: `packages/auro-update` (detached Ed25519 manifest signatures, strict schema, BLAKE3 artifact checks, SemVer downgrade protection, atomic staged install, atomic state pointer, and rollback), `auro update verify|install|rollback|status` CLI subcommand, deterministic `scripts/fixtures/update/` fixtures, `REG-077`–`REG-081`, and Windows E2E `REG-082` in `scripts/test-windows.ps1`; Blood `0.0.28` crypto is pre-alpha/unaudited.
- Tier-2 performance budgets: `scripts/check-perf.py` enforces the first `auro dev` cycle latency (`dev_reload_ms`), bundled reference-app cold start (`cold_start_ms`), binary payload (`binary_payload_bytes`), and idle PSS RAM (`idle_pss_kb`) limits from `scripts/perf-budgets.json`, with a standalone checker regression test.
- Linux Debian packages: `auro bundle --deb` writes an amd64 `.deb` and BLAKE3 sidecar from the staged AppDir without requiring `dpkg-deb`; `--deb` requires Linux x86_64.
- Optional offline help on Linux: display bundled documentation in a separate WebKitGTK window without adding a webview dependency to the native app build.
- Trusted native plugins on glibc Linux: explicitly load a standalone Blood `cdylib` through a versioned C ABI, without sharing the host runtime.
- Linux plugin RPC reference: run a standalone log formatter under Bubblewrap, with only the selected log line available through the host and no fallback outside the sandbox.
- Windows x86_64: `auro dev --watch` rebuilds and restarts a normal executable without in-process hot reload. `auro bundle` creates a portable `.zip` and BLAKE3 sidecar.
- `auro bundle --app-version <version>` sets the app version in the Linux archive name, checksum sidecar, and bundle manifest. Omitting the flag keeps the existing Auro-Blood version default.
- Experimental Windows x86_64 keychain adapter: opt-in lookup and deletion of application-scoped generic credentials in Windows Credential Manager.
- A Linux GPU bundle regression opens the extracted application on X11 with Mesa software Vulkan and checks that it loads wgpu-native from the archive.
- **Phase 3 — Ship It (`auro-bundle` Linux relocatable packaging):**
  - `packages/auro-bundle`: added pure-Blood Linux bundler (`BundleSpec`, `BundleManifest`, `validate_spec`, `render_desktop_entry`, `render_apprun`, `render_bundle_cc_wrapper`, `stage_appdir`, `build_linux_bundle`, `hash_bytes_blake3_hex`) producing relocatable `<app>.AppDir` trees with link-time `$ORIGIN/../lib` `RUNPATH` (via generated `BLOOD_CC` wrapper — no `patchelf` required), optional `libwgpu_native.so` bundling, `.tar.gz` archives, and 64-hex BLAKE3 integrity sidecars.
  - `packages/auro-cli`: wired `bundle [dir] [--entry <sym>] [--name <app>] [--out <dir>] [--wgpu]` subcommand into `auro_cli.main`.
  - `packages/auro-bundle/regression_tests.blood` & `packages/auro-cli/regression_tests.blood`: added append-only `REG-018`–`REG-022` (path traversal/shell injection guards, `$ORIGIN/../lib` rpath & `AppRun` contract, `MemFs` AppDir staging, 64-seed `std.Tape` fuzzer, and `bundle` CLI flag parsing).
  - `scripts/test-bundle.sh` (`REG-023`) & `.github/workflows/ci.yml`: added Tier-2b E2E gate verifying `readelf -d` `$ORIGIN/../lib` `RUNPATH`, BLAKE3 sidecar format, and execution of the extracted bundle under `env -i PATH=/usr/bin:/bin` without Blood on `PATH`.
  - `scripts/build-docs.py`: added `AURO_CUSTOM_DOMAIN` / `AURO_SITE_URL` support (emitting `_site/CNAME` when set) to prepare for custom domain activation (`auro.bloodpkgs.org`).
- **Phase 2 — Desktop Parity (complete):**
  - `packages/auro-desktop`: added capability-scoped `DesktopHost` (`open_file`, `save_file`, `notify`, `open_url`, `reveal_path`) with `DesktopHost.LinuxFreedesktop` and deterministic `DesktopHost.Memory` layers, `KeychainHost` (`LinuxSecretService` via `secret-tool` + `Memory` test double), XDG Linux autostart (`AutostartEntry`, `enable_linux_autostart`, `disable_linux_autostart`, `is_linux_autostart_enabled` with INI/path-traversal guards), strict `validate_external_url` allowlist, and linear single-instance lock (`acquire_single_instance` / `release_single_instance`).
  - `packages/auro-desktop/regression_tests.blood`: append-only regression suite covering `REG-012`–`REG-017` (including `std.Tape` URL fuzzer, `MemFs` single-instance lock contention, `reveal_path`, XDG autostart lifecycle & INI injection guards, and `KeychainHost.Memory`).
  - `examples/log-viewer`: two-window reference app (Main Log Viewer + Settings) wired into root `workspace.blood` and CI, proving file open, notifications, autostart toggle, and validated `AppConfig` persistence headlessly.
- **Anti-Regression System & Local Testing Skill:**
  - Append-only regression suites (`packages/auro-core/regression_tests.blood`, `packages/auro-hot/regression_tests.blood`, `packages/auro-cli/regression_tests.blood`) covering `REG-002`–`REG-009` with `std.Tape` property tests and `MemFs`/`Env.Test`/`Process.Test`/`Stdio.Capture` layers.
  - `scripts/check-policy.py`: Tier-0 CI gate enforcing `BLOOD_PIN` sync, `context7.json` & `llms.txt` integrity, bilingual phase parity, and the append-only regression test tamper lock (`allow-regression-edit` label override).
  - `.agents/skills/auro-blood-regression-testing/SKILL.md`: project-local Agent Skill encoding the `RED -> GREEN -> LOCK` workflow and Blood `0.0.28` testing patterns.
  - Upgraded `.github/workflows/ci.yml` to run Tier-0 policy/docs build on PRs, dynamic `workspace.blood` toolchain pinning, `blood test --guard`, `blood test --release --guard --seeds 0:64`, `blood test --asan`, exact exit-code `2` CLI checks, and `REG-001`.
- **Phase 1 — Hot Native (complete):**
  - `auro_core`: added `@derive(std.Json)` versioned `SnapshotEnvelope`, `encode_snapshot`/`decode_snapshot` (detecting explicit version bumps, struct field drift, and corrupt JSON), `decode_config`, and `ReloadTrace` JSON timing trace formatter.
  - `auro_hot`: added `StagedGen` typed staging tokens and `outcome_label` for machine-readable reload trace output.
  - `auro_cli`: implemented `new <dir>` (scaffolding a complete `shared/` + `view/` + `host/` hot-reloadable Blood workspace with snapshot save/restore on `abi_mismatch`), `dev [dir]` (building `--export-rt` host + `--emit dylib` guest + JSON `ReloadTrace`), and `dev [dir] --watch` (live recursive file-watching loop powered by first-party `pkg/watch` with automatic host rebuild & snapshot restore on schema changes).
  - `auro_cli`: added `doctor --setup-gpu` automating Linux `wgpu-native v29.0.1.1` download and `~/.cache/auro/wgpu-native/bin/wgpu-clang` wrapper generation (covered by `REG-011`).
  - `examples/hot-ui`: standalone `pkg/ui` hot-reload example demonstrating composite `Session { state, scene, window }` ABI guarding over `ui.View<Msg>`, `ui.kit.switch`, and `ui.kit.button` — verified both headless and on a live Vulkan GPU window (`--gpu`).
  - `scripts/test-hot-reload.sh` (`REG-001`): Tier-2 headless integration test wired into CI verifying relative `auro new`/`dev`, non-clobber protection, 4-generation `.so` swap with 60-byte `.rodata` string survival (`> 23B` SSO), `abi_mismatch` exit `3` persisting `.auro-dev/snapshot.json`, and labelled host restart (`restarted (state restored)`).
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

### Changed
- `auro bundle` accepts `--rpm` and `--arch-pkg` on Linux x86_64 and `--installer` on Windows x86_64; Windows ZIP creation no longer requires `tar.exe`; `scripts/test-bundle.sh` verifies RPM with `file`/`bsdtar`/`7z` and Arch packages with `pacman -Qip`/`bsdtar`; `scripts/test-windows.ps1` verifies the installer verify/install/run/uninstall lifecycle.
- Updated the `ReloadTrace` doc comment to describe its actual fields instead of the old build pipeline stages.

### Security
- Completed the Phase 5 updater threat model in `docs/architecture/security-boundaries.md` and documented Windows plugin path/RPC/loader boundaries; Blood `0.0.28` crypto remains pre-alpha/unaudited.

### Fixed
- `auro-desktop` now validates single-instance lock paths against control bytes and leading dashes, and both `DesktopHost` layers reject control-byte titles and unsafe dialog default paths; `REG-064`.
- `auro-bundle` builders now verify that `project_dir` is an existing directory before creating `out_dir`, and a missing Windows `tar.exe` reports actionable bsdtar/`PATH` guidance; `REG-065`.
- `auro doctor` now adapts output on Windows with `windows-x86_64` and Direct3D 12 guidance instead of Linux-only Wayland/wgpu-native hints, and Windows dev build/app startup I/O failures report actionable diagnostics; `REG-066`, `REG-067`.
- `auro-core` now rejects whitespace-only `AppConfig` `name` and `title` values; `REG-068`.
- `auro-bundle` `stage_appdir` validates an empty wgpu library before removing an existing AppDir; `auro-desktop` and `auro-desktop-windows` reject option-like or whitespace-only keychain service/account names; Linux `auro dev` build/run I/O failures now report actionable `PATH`/executable guidance matching Windows; `REG-069`–`REG-072`.
- `auro new` now refuses existing non-empty directories before creating or overwriting any files, while existing empty and nonexistent directories still scaffold; `new` and `dev` reject dash-prefixed option-like directory arguments; `REG-057`, `REG-058`.
- Linux bundle staging removes any pre-existing `<app>.AppDir` before staging so stale files cannot enter new archives; `auro bundle` rejects missing/non-directory projects before creating `--out`, and Linux/Windows build process I/O failures now report actionable detail; `REG-059`, `REG-060`.
- `auro doctor` resolves the managed wgpu-native cache from non-empty `XDG_CACHE_HOME` before `$HOME`, warns separately when `BLOOD_CC` is not a regular file without changing the escaped `BLOOD_CC:` line, and `doctor --setup-gpu` rejects Windows with a Linux-only error; `REG-061`, `REG-062`, `REG-063`.
- `scripts/test-gpu-bundle.sh` preflights `blood`, `xvfb-run`, `xauth`, `xdotool`, and system wgpu headers with actionable diagnostics, and prints unexpected `--wgpu` bundle errors instead of exiting silently when the missing-link assertion fails.
- CLI diagnostics for the managed GPU SDK now use fixed `~/.cache/auro/wgpu-native` text and a copyable `$HOME`-relative export command, and escape untrusted tool/error output across doctor, GPU setup, bundle compiler/inspect/archive diagnostics, Linux and Windows dev build failures, watcher errors, and user-supplied path/argument diagnostics; `REG-042`, `REG-046`, `REG-051`, `REG-052`, `REG-056`, `scripts/test-bundle.sh`, `scripts/test-gpu-bundle.sh`, `scripts/test-hot-reload.sh`, and `scripts/test-windows.ps1` lock the escaping.
- GPU Debian packages now install the executable and renderer under app-private `/usr/lib/<app>/bin` and `/usr/lib/<app>/lib` with a `/usr/bin/<app>` launcher, so multiple packages do not conflict over `libwgpu_native.so`; package directories are normalized to `0755` and non-x86_64 ELF payloads are rejected.
- `--deb` rejects non-Linux and non-x86_64 hosts before creating output, and Debian metadata rejects empty version revisions and names outside the shared bundle-name rules.
- `scripts/test-hot-reload.sh` now resolves the repository root from its own path, so the regression gate works from any working directory.
- Linux bundles now remove `.auro-bundle-stage` after both successful and failed builds, avoiding leftover build artifacts in the output directory; `REG-055` locks the cleanup.
- Bundle option parsing now rejects option-like values for `--entry`, `--name`, `--out`, and `--app-version` instead of silently consuming another flag; `REG-054` locks the behavior.
- Bundle version validation now accepts `~` pre-release markers, matching Debian package rules and the documented `--deb` version format; `REG-053` locks the behavior.
- Generated Linux bundle desktop entries now escape literal backslashes in `Name` values per the Desktop Entry specification.
- Desktop path validation now rejects paths starting with `-`, preventing `reveal_path` from passing launcher options such as `--help` or `--version` to `xdg-open`.
- `auro_bundle.decode_manifest` now requires the exact manifest schema version, valid target/rpath/binary path layout, and a lowercase 64-character BLAKE3 digest, rejecting malformed or path-traversing manifests.
- `auro doctor` now escapes control characters, terminal escape sequences, Unicode separators, and bidi controls in environment values, preventing forged diagnostic lines or terminal manipulation.
- XDG autostart `.desktop` entries now apply both Desktop Entry escaping layers to `Exec` paths (string-value escaping before quoting, so literal backslashes become four on disk), reject `%` in executable paths (GLib resolves the path before field-code expansion), and escape literal backslashes in `Name`, preventing argument splitting, field-code expansion, or value corruption from crafted paths.
- Hot-reload `GenerationTable` now requires the exact staged generation/handle token and refuses stale or regressing commits, preventing forged or replayed tokens from changing the active generation.
- Generated Linux `auro dev` scaffold hosts and the standalone `examples/hot-ui` host now vendor `auro_hot` and route every loaded guest handle through `GenerationTable.stage_load`, committing with `commit_active` only after the ABI probe succeeds; `REG-050` and `scripts/test-hot-reload.sh` lock the wiring.
- Linux plugin RPC results now reject Unicode line and paragraph separators (`U+2028`, `U+2029`) in addition to control and bidi characters, preventing forged output lines.
- Linux GPU bundles now use matching wgpu-native headers from system include paths and report missing SDK pieces before building. Compiler errors remain visible, and `--wgpu` rejects binaries that do not link the renderer.
- `auro doctor --setup-gpu` verifies the wgpu-native SDK's pinned SHA-256 before extracting the archive.
- Fixed `auro dev <relative-dir>` double-prefixing `-o` paths under `cwd: dir` (now uses workspace-relative `.auro-dev/host` and `.auro-dev/libview_gen1.so`).
- Fixed `scripts/test-hot-reload.sh` (`REG-001`) to test relative `auro new demo` / `auro dev demo` paths, use a 60-byte `.rodata` string literal (`> 23B` Blood SSO threshold), and promote a valid `gen3` over `gen2` before `gen4` `abi_mismatch`.
- Added non-clobber protection to `auro_cli.scaffold_project` (`ScaffoldError.AlreadyExists`) so `auro new` never overwrites an existing `workspace.blood`.
- Hardened `auro_hot.GenerationTable.stage_load`/`commit_active` with typed `StagedGen` tokens and added `auro_core.decode_config` + `schema_version == 0` guard in `decode_snapshot`.
- Replaced `LICENSE-APACHE` with verbatim canonical Apache License 2.0 text (restoring Section 9 contributor indemnification and SPDX compliance).
- Guarded `NaN` and `Infinity` window dimensions in `auro_core.validate_config` and decoupled `GenerationTable.stage_load` from `commit_active` so ABI-incompatible dylibs never overwrite `active_handle`.
- Updated `auro_cli.main` to exit with status `2` on unknown subcommands or extra arguments.

### Docs
- Document the initial Phase 5 security boundary review for hot reload, plugin RPC, trusted native plugins, optional webview, and the deferred updater.
- Close Phase 4 for the Linux plugin boundaries and optional offline documentation viewer, with deferred cross-platform extensibility work listed in the roadmap.
- Link to the official website and online documentation from both READMEs.
- Close Phase 3 for portable Linux and Windows x86_64 distribution, with separate validation notes and the remaining distribution work listed in the roadmap.
- Added `docs/README.md`, `docs/architecture/hot-reload.md` (covering composite `State`/`Msg` ABI guarding and `AbiMismatch` vs `SnapshotRestoreOutcome`), and `docs/reference/platform-support.md`.
