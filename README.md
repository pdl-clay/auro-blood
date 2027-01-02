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

Auro-Blood is a native desktop application framework for the [Blood](https://blood-lang.org) programming language — sister project to [Auro (Rust + GPUI)](https://github.com/pdl-clay/auro). It layers the missing application shell over Blood's first-party `pkg/ui`: live view-level hot reload (`auro dev`), GPU toolchain diagnostics (`auro doctor`), relocatable Linux bundles (`auro bundle`), single-instance & lifecycle management, state snapshots, and native desktop services where upstream `ui.desktop` is still incomplete — Linux desktop services through freedesktop tools (`zenity`, `notify-send`, `xdg-open`), XDG autostart, Secret Service plus optional Windows Credential Manager keychain access, and strict URL/path guards.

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
| 4 | Extensible | **complete** *(Linux plugin boundaries, native loader, optional webview)* |
| 5 | 1.0 | planned |

Full roadmap and exit criteria: [ROADMAP.md](ROADMAP.md) · [ROADMAP.pt-BR.md](ROADMAP.pt-BR.md).

---

## Why Auro-Blood

Blood's `pkg/ui` already gives us a fast GPU-accelerated renderer, widgets (`ui.kit`), springs (`motion`), and headless UI testing (`ui.FakeShell`). What it does **not** give you yet is the **application framework** required to develop and ship a real desktop product:

- **No `dev` server with live UI hot reload:** Blood provides `--export-rt`, `--emit dylib`, `std.hot`, and `pkg/watch` as low-level primitives, not a turnkey edit-to-see loop.
- **Manual Linux GPU setup:** Building a `pkg/ui` app on Linux today requires manually downloading `wgpu-native v29` and crafting a `BLOOD_CC` Clang wrapper.
- **Incomplete desktop integration:** `ui.desktop` is currently an `Unsupported` stub on Linux (no file dialogs, notifications, or keychain).
- **No bundler or signed updater:** Packaging `.AppImage`/`.deb`/`.rpm`, `.app`/`.dmg`, or `.msi` with proper `rpath` and signed updates is left to each app.

Auro-Blood fills that exact gap without forking `pkg/ui`.

### Measured baseline (Linux x86_64 · Wayland/niri · 2026-12-31)

| Metric | Electron | Tauri | Auro (Rust + GPUI) | Blood `0.0.28` (`pkg/ui`) |
|---|---|---|---|---|
| Renderer | Chromium | System webview | GPU native (GPUI) | **GPU native (`wgpu`/Metal/D3D12)** |
| Idle RAM (480×320 window, PSS) | 291 MB | 315 MB | 99 MB | **89.0 MB** *(32.9 MB Private_Dirty)* |
| Uncompressed payload (Linux) | 274 MB | **6.7 MB** | 14.9 MB | **10.7 MB** *(1.4 MB bin + 9.3 MB `libwgpu_native.so`)* |
| Warm typecheck (1-line edit) | — | — | — | **79 ms** |
| Warm hot-reload dylib (logic) | — | — | 368 ms *(data-only)* | **196–231 ms** |
| Warm hot-reload dylib (full UI view) | — | — | restart required | **693 ms** *(tweak)* · **1.76 s** *(new widget + layout)* |

*Pre-alpha measurements on Linux x86_64 (Wayland/niri, Clang 23.1.7, `wgpu-native v29.0.1.1`). Electron/Tauri/Auro Rust numbers come from the [Auro baseline](https://github.com/pdl-clay/auro#why).*

---

## Architecture

```text
+-------------------------------------------------------------------+
|  auro-cli      new · dev · doctor · bundle                        |
+-------------------------------------------------------------------+
|  auro-core     App contract · Config · Lifecycle · State Snapshot |
+-----------------------------+-------------------------------------+
|  auro-hot                   |  auro-desktop (Phase 2)             |
|  --export-rt host loader    |  LinuxFreedesktop (zenity/notify-   |
|  --emit dylib ABI guard     |    send/xdg-open)                   |
|  rodata-safe generation map |  Keychain (Linux Secret Service +   |
|                             |    optional Windows Credential Mgr) |
|                             |  Single-instance · XDG Autostart    |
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

To distribute a Linux x86_64 GPU app, follow the [GPU bundle guide](docs/reference/platform-support.md#bundle-a-linux-gpu-app). The destination needs the system graphics libraries and driver, but not Blood or a separate wgpu-native install. Add `--deb` to `auro bundle` to also produce an installable Debian package (`.deb` + `.blake3`).

On Windows x86_64, see [Windows development and portable ZIPs](docs/reference/platform-support.md#develop-and-bundle-on-windows). `auro dev --watch` rebuilds and restarts the process instead of reloading it in place.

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
