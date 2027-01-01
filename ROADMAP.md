# Auro-Blood Roadmap

> Tauri's app shell. Blood's native GPU UI. View-level hot reload. Zero webview.

[Português (Brasil)](ROADMAP.pt-BR.md) · **English**

Living document. Phases close when their exit criteria are verified, not on arbitrary calendar dates.

---

## Core Thesis

Blood's `pkg/ui` gives native GPU rendering, widgets, and headless testing out of the box, and Blood's compiler gives incremental checks (< 100 ms) and native `--export-rt` / `--emit dylib` hot reload. What is missing is the **desktop application framework** on top:

- Turnkey `auro dev` with view-level hot reload and snapshot restart fallback.
- Automated GPU toolchain provisioning (`auro doctor` for `wgpu-native` + `BLOOD_CC` on Linux).
- Desktop OS parity (especially Linux XDG Portals where `ui.desktop` is currently a stub).
- Cross-platform bundling and signed updates.

---

## Compiler Pinning Strategy (`0.0.x`)

Blood ships breaking releases rapidly during `0.0.x`. To keep development predictable:

1. `workspace.blood` pins an exact `toolchain` version (currently `"0.0.28"`).
2. Toolchain bumps happen in dedicated PRs using `blood rewrite --to X.Y.Z` after CI is green.
3. No direct forks of `pkg/ui` or `std`.

---

## Phases

### Phase 0 — Foundations *(complete)*

- Open-source repository governance (bilingual EN/PT-BR docs, dual MIT/Apache-2.0 licenses, issue/PR templates, CI).
- Pinned Blood workspace with three foundational packages:
  - `packages/auro-core`: `AppConfig` validation, `SnapshotRestoreOutcome`, restart labels, and version constants.
  - `packages/auro-hot`: `GenerationTable` (`stage_load` / `commit_active`), `ReloadOutcome` ABI-probe classification, and `.rodata`-safe retention policy.
  - `packages/auro-cli`: CLI entry point (`auro_cli.main` -> `u8`) with `doctor`, `version`, and `help` commands.
- **Exit criterion:** `blood check`, `blood test`, `blood lint`, and `blood run auro_cli.main -- doctor` pass cleanly on Linux and CI.

### Phase 1 — Hot Native *(complete)*

- `auro new` project scaffold and versioned snapshot serialization (`std.Json` / `bind.Pack`).
- Live `auro dev` loop powered by `pkg/watch` + `--export-rt` host + `--emit dylib --state-type` guest.
- Real Vulkan/Metal window hosting `ui.Window` with composite `State` + `Msg`/`ui.Scene<Msg>` ABI guarding while hot-reloading `draw` and `on` in-process.
- Two-phase swap (`stage_load` → `std.hot.try_with_box_mut` probe → `commit_active`) with labelled restart fallback (`restarted (state restored|reset: ...)`).
- JSON timing trace per edit (`save -> build -> swap -> frame`) plus headless CI integration tests (`ui.FakeShell` + real two-generation `.so` swap).
- **Exit criterion:** editing a `ui.View` layout/widget updates a live window in < 1 s warm on Linux with state preserved; `State` or `Msg` schema changes trigger a clean labelled restart.

### Phase 2 — Desktop Parity *(complete)*

- `auro-desktop`: unified capability-scoped desktop services wrapping `ui.desktop` on macOS/Windows and filling Linux gaps via XDG Desktop Portals (file dialogs, notifications, Secret Service/keychain).
- Single-instance lock, tray icon, autostart, deep links, and global shortcuts.
- Deterministic `Host.Memory` test doubles for every platform service.
- **Exit criterion:** a two-window reference app (log viewer + settings) runs on Linux and macOS with file open/save, notifications, and persisted config.

### Phase 3 — Ship It *(complete)*

- **Scope:** portable distribution for Linux and Windows x86_64.
- **Linux:** a relocatable GPU `.tar.gz` with a bundled renderer, SDK diagnostics, and an automated window test. The [Lovablood tip splitter](https://github.com/adirbenyossef/lovablood/pull/115) ran in a clean Ubuntu VM without Blood or system wgpu-native, with independent confirmation on Debian 13 and Fedora 45.
- **Windows:** a [portable `.zip`](https://github.com/pdl-clay/auro-blood/pull/6) with the executable, manifest and BLAKE3 sidecar. The extracted Direct3D demo opened and closed in WinBoat with Blood off `PATH`. A clean Windows installation was not tested. The ZIP does not bundle third-party DLLs. `auro dev --watch` rebuilds and restarts on Windows; it does not reload in place.
- **Exit criterion met:** run the extracted portable artifacts on both platforms; Linux was verified in a clean guest, and Windows was verified in the available VM with a restricted `PATH`. See the [platform support matrix](docs/reference/platform-support.md).

#### Deferred distribution work

- Native package formats: AppImage/DEB/RPM for Linux, `.app`/`.dmg` for macOS, and MSI/NSIS for Windows.
- Clean-install Windows validation, and true Windows hot reload once the Blood toolchain supports the host/guest DLL link.
- `auro-update`: signed release manifests and atomic rollback, pending an audited crypto/TLS foundation.

### Phase 4 — Extensible

- Capability-scoped plugin host leveraging Blood's `caps`/`grants` and `--emit cdylib`/`dylib` boundaries.
- Out-of-process RPC plugin bridge for untrusted extensions.
- [Optional Linux webview](examples/offline-docs/README.md) for bundled offline documentation. OAuth stays in the system browser.
- **Exit criterion:** one external plugin runs under restricted capabilities without access to ungranted host services.

### Phase 5 — 1.0

- API freeze aligned with Blood's stability milestone.
- Security audit of hot-reload/plugin/updater boundaries.
- CI performance regression gates (cold start, idle PSS RAM, binary payload, warm reload latency).
