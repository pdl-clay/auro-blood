# Auro-Blood

<img src="assets/auro-blood.svg" alt="A red crab turning into a blood drop" width="96" height="96">

[![License](https://img.shields.io/badge/license-MIT%20OR%20Apache--2.0-blue?style=flat-square)](#license)
[![Status](https://img.shields.io/badge/status-pre--alpha-orange?style=flat-square)](#status)
[![Blood](https://img.shields.io/badge/blood-0.0.28-crimson?style=flat-square)](https://blood-lang.org)
[![Listed on blood.so](https://blood.so/badges/pdl-clay--auro-blood.svg)](https://blood.so/project/pdl-clay--auro-blood/?utm_source=github&utm_medium=badge)
[![Platforms](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20x86__64-lightgrey?style=flat-square)](docs/reference/platform-support.md)
[![Made in Brazil](https://img.shields.io/badge/made%20in-Brazil%20%F0%9F%87%A7%F0%9F%87%B7-009c3b?style=flat-square)](#brazilian-open-source-project)

**English** · [Português (Brasil)](README.pt-BR.md)

[Official website](http://auro.bloodpkgs.org/) · [Online documentation](http://auro.bloodpkgs.org/docs/)

**Tauri's app shell. Blood's native GPU UI. View-level hot reload. Zero webview.**

Auro-Blood is a native desktop application framework for the [Blood](https://blood-lang.org) programming language — sister project to [Auro (Rust + GPUI)](https://github.com/pdl-clay/auro). It layers the missing application shell over Blood's first-party `pkg/ui`: live view-level hot reload (`auro dev`), GPU toolchain diagnostics (`auro doctor`), relocatable Linux bundles (`auro bundle`), single-instance & lifecycle management, state snapshots, and native desktop services where upstream `ui.desktop` is still incomplete — Linux desktop services through freedesktop tools (`zenity`, `notify-send`, `xdg-open`), native dialogs, per-app `AppDirs` (XDG/AppData), atomic `AppStore`, theme/locale detection, XDG autostart, deep-link handler registration, Secret Service plus optional Windows Credential Manager keychain access, strict URL/path guards, and plugin RPC/native-loader hosts on Linux and Windows.

> [!NOTE]
> ### 🇧🇷 Brazilian Open-Source Project
> **Auro-Blood is a proudly Brazilian open-source project**, designed and maintained in Brazil by [`pdl-clay`](https://github.com/pdl-clay) and community contributors. All core documentation, roadmaps, and contributor policies are maintained in both **English** and **Brazilian Portuguese (PT-BR)**. Issues, PRs, and discussions are welcome in either language.

---

## Status

**Early pre-alpha — designing and building in public.**

Blood itself is in rapid pre-alpha (`0.0.x`), so Auro-Blood pins an explicit compiler version in `workspace.blood` (`toolchain: "0.0.28"`) and upgrades in controlled batches using `blood rewrite`.

| Phase | Codename | State |
|---|---|---|
| 0 | Foundations | **complete** |
| 1 | Hot Native | **complete** |
| 2 | Desktop Parity | **complete** |
| 3 | Ship It | **complete** *(portable Linux and Windows bundles)* |
| 4 | Extensible | **complete** *(Linux/Windows plugin boundaries, native loader, optional webview)* |
| 5 | 1.0 | planned |

Full roadmap and exit criteria: [ROADMAP.md](ROADMAP.md) · [ROADMAP.pt-BR.md](ROADMAP.pt-BR.md).

---

## Why Auro-Blood

Blood's `pkg/ui` already gives us a fast GPU-accelerated renderer, widgets (`ui.kit`), springs (`motion`), and headless UI testing (`ui.FakeShell`). What it does **not** give you yet is the **application framework** required to develop and ship a real desktop product:

- **No `dev` server with live UI hot reload:** Blood provides `--export-rt`, `--emit dylib`, `std.hot`, and `pkg/watch` as low-level primitives, not a turnkey edit-to-see loop.
- **Manual Linux GPU setup:** Building a `pkg/ui` app on Linux today requires manually downloading `wgpu-native v29` and crafting a `BLOOD_CC` Clang wrapper.
- **Incomplete desktop integration:** `ui.desktop` is currently an `Unsupported` stub on Linux (no file dialogs, notifications, or keychain).
- **Native package ecosystem gaps:** macOS `.app`/`.dmg` and an audited cryptographic/TLS foundation for updates remain outside the current scope; Auro-Blood covers Linux `.tar.gz`/`.deb`/`.rpm`/`.pkg.tar.zst`/`.AppImage`/`.flatpak` and Windows `.zip`/self-extracting `setup.exe`/NSIS/MSI, plus signed update feeds and HTTPS update check/download.

Auro-Blood fills that exact gap without forking `pkg/ui`.

### Measured comparison (Linux x86_64 · Wayland/niri · 2027-01-02)

| Metric | Electron `45.8.3` | Tauri v2 `2.13.1` | Auro-Blood (`pkg/ui`, Blood `0.0.28`) |
|---|---|---|---|
| Renderer | Chromium | System WebKitGTK 4.1 | **GPU native (`wgpu` / Vulkan / D3D12)** |
| Release binary | `224.7 MiB` | `4.75 MiB` | **`1.33 MiB`** *(1.47 MiB bundled)* |
| Uncompressed package | `272.6 MiB` | `4.75 MiB` *(+ ~150 MB system WebKitGTK)* | **`10.4 MiB`** *(incl. 8.90 MiB `libwgpu_native.so`)* |
| Compressed package (`.tar.gz`) | `120.3 MiB` | **`1.76 MiB`** *(requires system WebKitGTK)* | **`3.81 MiB`** *(self-contained GPU)* |
| Idle RAM (full process tree PSS, median 3 runs) | `272.5 MiB` *(7 procs)* | `312.7 MiB` *(3 procs)* | **`122.2 MiB`** *(1 proc)* |
| Cold start (spawn → window mapped, median 5 runs) | `437 ms` | **`172 ms`** | **`210 ms`** |
| Warm typecheck (1-line edit) | — | — | **`79 ms`** *(Blood `0.0.28`)* |
| Warm hot-reload dylib (logic / full UI view) | — | — | **`196–231 ms`** *(logic)* · **`693 ms`** *(view tweak)* |

*Directly measured on this machine on 2027-01-02: Linux `7.4.0-2-cachyos` x86_64, AMD Ryzen 5 5600H, Mesa 26.3.3 / Vulkan, `niri 26.04` Wayland (tiling all three windows to identical `928×1004` geometry; each app requested 800×600). Each app is the same minimal Counter + Dark/Light toggle GUI. PSS is summed across the full process tree via `/proc/<pid>/smaps_rollup` at 3s idle (median of 3 runs); cold start is spawn → compositor window-mapped event (median of 5 runs). Tauri dynamically links system WebKitGTK 4.1/GTK3 (~150 MB of shared libraries not in the tarball), whereas Auro-Blood bundles `libwgpu_native.so` and Electron bundles Chromium + Node.js. Warm typecheck/hot-reload rows are Blood-only capabilities; Electron/Tauri have no equivalent warm dylib reload path (`—`).*

---

## Architecture

```text
+-------------------------------------------------------------------+
|  auro-cli      new · dev · doctor · bundle · update               |
+-------------------------------------------------------------------+
|  auro-core     App contract · Config · Lifecycle · State Snapshot |
+-----------------------------+-------------------------------------+
|  auro-hot                   |  auro-desktop (Phase 2)             |
|  --export-rt host loader    |  LinuxFreedesktop (zenity/notify-   |
|  --emit dylib ABI guard     |    send/xdg-open)                   |
|  rodata-safe generation map |  Keychain (Linux Secret Service +   |
|                             |    optional Windows Credential Mgr) |
|                             |  Single-instance · XDG Autostart    |
|                             |  AppDirs · dialogs · AppStore       |
|                             |  Theme/locale · deep links          |
|                             |  URL & path guards                  |
+-----------------------------+-------------------------------------+
|  Upstream Blood stdlib + pkg/ui + ui.app + ui.kit + pkg/watch     |
+-------------------------------------------------------------------+
```

### The three core decisions

1. **True view-level hot reload.** Using Blood's `--export-rt`, `--emit dylib --state-type`, and `std.hot.try_with_box_mut`, `auro-hot` reloads both logic **and** `ui.View` layout code inside the same process, keeps old `.so` generations mapped during dev to avoid `.rodata` dangling pointers on `dlclose`, and falls back to a labelled snapshot restart when state schemas change.
2. **Capabilities belong to the language.** Instead of reinventing a string-based permission layer, Auro-Blood builds directly on Blood's typed effects (`needs`/`provide`) and manifest `caps`/`grants`.
3. **Never fork `pkg/ui`.** Auro-Blood is an *application framework*, not a GUI toolkit or a CSS engine. We track upstream `pkg/ui` through a thin adapter boundary so compiler upgrades stay manageable.

---

## Quick start

Prerequisites: [Blood `0.0.28`](https://blood-lang.org/#get-started) installed on `PATH`.

```sh
git clone https://github.com/pdl-clay/auro-blood
cd auro-blood
blood check
blood test
blood lint
blood run auro_cli.main -- doctor
```

To distribute a Linux x86_64 GPU app, follow the [GPU bundle guide](docs/reference/platform-support.md#bundle-a-linux-gpu-app). The destination needs the system graphics libraries and driver, but not Blood or a separate wgpu-native install. Add `--deb`, `--rpm`, `--arch-pkg`, `--appimage`, or `--flatpak` to `auro bundle` to also produce installable Debian (`.deb`), RPM (`.rpm`), Arch Linux (`.pkg.tar.zst`), AppImage, or single-file Flatpak packages with `.blake3` sidecars.

On Windows x86_64, see [Windows development and portable ZIPs](docs/reference/platform-support.md#develop-and-bundle-on-windows). Pass `--installer`, `--nsis`, or `--msi` to also build a self-extracting `.exe` setup, NSIS installer, or MSI installer with `.blake3` sidecars; `auro dev --watch` rebuilds and restarts the process instead of reloading it in place.

Add `--emit-update-manifest <latest.json>` (with `--update-url`, optionally `--update-key`/`--update-key-id`/`--update-channel`/`--update-notes`) to `auro bundle` to build or merge a multi-platform update feed; `auro update check <feed> --current <ver> --target <triple>` and `auro update download <feed> --current <ver> --target <triple> --out <dir>` resolve and verify updates over a bounded HTTPS transport. Desktop apps get XDG/AppData `AppDirs`, native `message`/`ask`/`confirm` dialogs, an atomic typed `AppStore`, theme/locale detection, and deep-link handler rendering on both Linux and Windows; plugin RPC and native plugins now have Windows parity (restricted-environment RPC and validated `LoadLibraryW` loading).

---

## Documentation

- [Online documentation](http://auro.bloodpkgs.org/docs/)
- [Documentation in this repository](docs/README.md)
- [Roadmap (EN)](ROADMAP.md) · [Roadmap (PT-BR)](ROADMAP.pt-BR.md)
- [Hot Reload Architecture](docs/architecture/hot-reload.md)
- [Security Boundaries](docs/architecture/security-boundaries.md)
- [Platform Support Matrix](docs/reference/platform-support.md)
- [Runnable examples](examples/) (`hot-ui`, `log-viewer`, plugin and offline-docs references)
- [Contributing (EN)](CONTRIBUTING.md) · [Contribuindo (PT-BR)](CONTRIBUTING.pt-BR.md)
- [Code of Conduct (EN)](CODE_OF_CONDUCT.md) · [Código de Conduta (PT-BR)](CODE_OF_CONDUCT.pt-BR.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)
- [Blood Discord `#community-projects` Thread](https://discord.com/channels/1585068616708128942/1588182069903884378)

---

## License

Dual-licensed under either of the following, at your option:

- [MIT License](LICENSE-MIT)
- [Apache License, Version 2.0](LICENSE-APACHE)

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in Auro-Blood by you shall be dual-licensed as above, without any additional terms or conditions.
