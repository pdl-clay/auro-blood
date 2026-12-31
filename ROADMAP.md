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

### Phase 3 — Ship It *(in progress)*

- Linux x86_64 milestone: relocatable GPU `.tar.gz`, with SDK diagnostics and an automated window smoke test. Validate the artifact on clean Linux without Blood or a system wgpu-native installation before a Linux preview.

- `auro-bundle`: package native binaries + required shared libraries (`libwgpu_native.so` with `$ORIGIN`/sibling `rpath` applied via `patchelf`/`install_name_tool` or `BLOOD_CC`, since Blood manifests restrict `ld_flags` `-rpath` to system paths) into AppImage/deb/rpm (Linux), `.app`/`.dmg` (macOS), and MSI/NSIS (Windows once Blood Windows exits experimental).
- `auro-update`: signed release manifests and atomic rollback (blocked on audited crypto/TLS or `tls.awslc` / `crypto.awslc`).
- **Exit criterion:** `auro bundle` produces a clean, relocatable artifact tested on a fresh container/VM without Blood or `wgpu-native` preinstalled.

### Phase 4 — Extensible

- Capability-scoped plugin host leveraging Blood's `caps`/`grants` and `--emit cdylib`/`dylib` boundaries.
- Out-of-process RPC plugin bridge for untrusted extensions.
- Optional scoped webview escape hatch (OAuth / embedded docs only).
- **Exit criterion:** one external plugin runs under restricted capabilities without access to ungranted host services.

### Phase 5 — 1.0

- API freeze aligned with Blood's stability milestone.
- Security audit of hot-reload/plugin/updater boundaries.
- CI performance regression gates (cold start, idle PSS RAM, binary payload, warm reload latency).
