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

- `auro new` project scaffold and versioned snapshot serialization (`std.Json`).
- Live `auro dev` loop powered by `pkg/watch` + `--export-rt` host + `--emit dylib --state-type` guest.
- Real Vulkan/Metal window hosting `ui.Window` with composite `State` + `Msg`/`ui.Scene<Msg>` ABI guarding while hot-reloading `draw` and `on` in-process.
- Two-phase swap (`stage_load` → `std.hot.try_with_box_mut` probe → `commit_active`) with labelled restart fallback (`restarted (state restored|reset: ...)`).
- JSON timing trace per edit (`generation`, `outcome`, `build_ms`, `swap_ms`, `total_ms`) plus headless CI integration tests (`ui.FakeShell` + real two-generation `.so` swap).
- **Exit criterion:** editing a `ui.View` layout/widget updates a live window in < 1 s warm on Linux with state preserved; `State` or `Msg` schema changes trigger a clean labelled restart.

### Phase 2 — Desktop Parity *(complete)*

- `auro-desktop`: capability-scoped `DesktopHost` (`open_file`, `save_file`, `notify`, `open_url`, `reveal_path`) with a production `LinuxFreedesktop` layer via freedesktop tools (`zenity`, `notify-send`, `xdg-open`) and a deterministic `DesktopHost.Memory` test double.
- `KeychainHost` backed by Linux `secret-tool` (Secret Service) and an optional Windows Credential Manager adapter in `auro-desktop-windows`; Windows `DesktopHost.Windows` (PowerShell `-EncodedCommand` scripts with validated quoted literals) and HKCU Run autostart; XDG autostart entries with INI/path-traversal guards, a linear single-instance lock, and strict URL/path guards.
- `examples/log-viewer`: two-window reference app (log viewer + settings) tested headlessly with `ui.FakeShell` + `DesktopHost.Memory` + `MemFs`.
- Desktop essentials: per-app `AppDirs` (Linux XDG + Windows AppData), native `message`/`ask`/`confirm` dialogs on both backends, typed `AppStore` with atomic JSON persistence, OS theme/locale detection, and custom-scheme deep-link validation with Linux XDG handler install and Windows HKCU registry rendering (`REG-102`–`REG-106`, Windows `REG-103w`).
- **Deferred:** runtime deep-link argument delivery in the reference app, tray icon, global shortcuts, D-Bus XDG Portals, and macOS `DesktopHost` layers.
- **Exit criterion met:** the two-window reference app exercises file open, notifications, autostart, and persisted config headlessly.

### Phase 3 — Ship It *(complete)*

- **Scope:** portable distribution for Linux and Windows x86_64.
- **Linux:** a relocatable GPU `.tar.gz` with a bundled renderer, SDK diagnostics, and an automated window test. The [Lovablood tip splitter](https://github.com/adirbenyossef/lovablood/pull/115) ran in a clean Ubuntu VM without Blood or system wgpu-native, with independent confirmation on Debian 13 and Fedora 45.
- **Windows:** a [portable `.zip`](https://github.com/pdl-clay/auro-blood/pull/6) with the executable, manifest and BLAKE3 sidecar. The extracted Direct3D demo opened and closed in WinBoat with Blood off `PATH`. A clean Windows installation was not tested. The ZIP does not bundle third-party DLLs. `auro dev --watch` rebuilds and restarts on Windows; it does not reload in place.
- **Signed updates:** `auro-update` verifies detached Ed25519 signatures over exact manifest bytes, checks artifact sizes and BLAKE3 digests, stages installs atomically, and rolls back via an atomic state pointer; `auro bundle --emit-update-manifest <latest.json>` atomically merges multi-platform feeds (with optional artifact signing), and `auro update verify|install|rollback|status|keygen|sign|check|download` exposes the flows in the CLI. `UpdateTransport` provides a bounded HTTPS seam (`Memory` double + CLI `curl` transport that rejects non-HTTPS protocols/redirects), and `auro-update` adds pure-Blood safe ZIP extraction with path/symlink/size/entry-count/CRC/DEFLATE bounds (`REG-110`–`REG-114`). Blood `0.0.28` Ed25519/BLAKE3 crypto is pre-alpha/unaudited.
- **Exit criterion met:** run the extracted portable artifacts on both platforms; Linux was verified in a clean guest, and Windows was verified in the available VM with a restricted `PATH`. See the [platform support matrix](docs/reference/platform-support.md).

#### Deferred distribution work

- Native package formats: Linux `.tar.gz`, `.deb` (`--deb`), `.rpm` (`--rpm`), `.pkg.tar.zst` (`--arch-pkg`), AppImage (`--appimage` via `appimagetool`/`APPIMAGETOOL`), and single-file Flatpak (`--flatpak` via `flatpak`/`FLATPAK`); Windows portable `.zip`, self-extracting `setup.exe` (`--installer`), NSIS (`--nsis` via `makensis`/`MAKENSIS`), and MSI (`--msi` via WiX v3 `candle.exe`/`light.exe`) are available via `auro bundle`. macOS `.app`/`.dmg` remain deferred.
- Clean-install Windows validation, and true Windows hot reload once the Blood toolchain supports the host/guest DLL link.
- An audited cryptographic/TLS foundation for `auro-update` remains deferred; Blood `0.0.28` crypto is pre-alpha/unaudited. `latest.json` itself is not detached-signed by the package, and update transport relies on the system `curl` binary as the HTTPS fetcher.

### Phase 4 — Extensible *(complete)*

- **Plugin boundaries:** `auro-plugin` runs an explicit standalone plugin under Bubblewrap with private namespaces, a clean environment, fenced host descriptors, and bounded versioned JSON RPC over stdio on Linux, and provides Windows parity through a restricted-environment child process with only `SYSTEMROOT` set. Only the granted `log.input` method returns data; ungranted methods are denied. See [examples/log-format-plugin](examples/log-format-plugin/README.md).
- **Trusted native plugins:** `auro-plugin-native` loads a Blood `cdylib` selected by absolute path through a versioned C ABI on glibc Linux (`dlopen`) and Windows (`LoadLibraryW`), with strict OS-specific path validation and no unloading until process exit. Native code runs with the host's privileges; use the isolated RPC path for untrusted extensions. See [examples/native-log-format-plugin](examples/native-log-format-plugin/README.md).
- **[Optional Linux webview](examples/offline-docs/README.md):** displays bundled offline documentation in a separate GTK 4 + WebKitGTK 6 helper without adding a webview dependency to the app build. The helper uses an ephemeral session, restrictive CSP, fail-closed navigation policy, and no scripting or host bridge; OAuth stays in the system browser.
- **Exit criterion met:** `scripts/test-plugin-rpc.sh` runs one external plugin under restricted capabilities with no access to ungranted host services, including RPC denial, filesystem, fenced descriptors, environment, and loopback network checks. `scripts/test-plugin-native.sh` and `scripts/test-webview-docs.sh` verify the other boundaries.

#### Deferred extensibility work

- Plugin installers, discovery, signing/revocation, and permission UI. The Linux RPC reference is not a sandbox security audit or hard CPU/memory confinement; the Windows RPC path is restricted-environment child-process isolation, not an OS sandbox.
- Native plugins currently require an explicit trusted absolute path.

### Phase 5 — 1.0

- API freeze aligned with Blood's stability milestone.
- Security audit of hot-reload/plugin/updater boundaries; the initial review, plugin/hot-reload/desktop/CLI/bundle-manifest hardening, and the updater network/extraction threat model are recorded in [docs/architecture/security-boundaries.md](docs/architecture/security-boundaries.md). This is not a full security audit, and Blood `0.0.28` crypto remains pre-alpha/unaudited.
- CI performance regression gates: Tier-2 budgets for the first `auro dev` cycle (`dev_reload_ms`), bundled cold start (`cold_start_ms`), binary payload (`binary_payload_bytes`), and idle PSS RAM (`idle_pss_kb`) run through `scripts/check-perf.py`.
