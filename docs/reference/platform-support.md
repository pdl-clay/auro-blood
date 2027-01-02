# Platform Support Matrix

Auro-Blood tracks upstream Blood (`0.0.28`) and `pkg/ui` honestly from day one.

| Platform | Compiler & Runtime | GPU Renderer (`pkg/ui`) | Hot Reload (`--emit dylib`) | Desktop Services (`ui.desktop` / `auro-desktop`) |
|---|---|---|---|---|
| **Linux x86_64** (Wayland / X11) | Supported (CI, Clang 16+) | Vulkan via `wgpu-native v29` + FreeType/HarfBuzz (requires Clang 19+; no a11y / Wayland IME yet) | **Verified** (~200 ms logic / ~693 ms UI tweak) | Upstream stub (`Unsupported`); `auro-desktop` provides `LinuxFreedesktop` (`zenity`, `notify-send`, `xdg-open`), `message`/`ask`/`confirm` dialogs (`zenity`, `kdialog` fallback), `KeychainHost.LinuxSecretService` (`secret-tool`), XDG autostart, single-instance lock, XDG `AppDirs`, atomic `AppStore`, theme/locale detection, and XDG deep-link handler installation |
| **macOS arm64** (15.0+) | Supported upstream (no Auro-Blood CI in this repository yet) | Metal + CoreText (most mature upstream; Xcode CLT 16.3+) | Supported upstream (`--export-rt` + Mach-O dylib); not CI-tested here | Upstream `ui.desktop` only (file dialogs, notifications, dock badge, Keychain); Auro-Blood has no macOS `DesktopHost` implementation and no macOS CI in this repository yet |
| **Windows x86_64** | **Experimental** (`0.x`) | Direct3D 12 + DirectWrite (experimental) | Rebuild and restart with `auro dev --watch`; in-process reload unavailable in Blood `0.0.28` | `auro-desktop-windows` provides `DesktopHost.Windows` (PowerShell `-EncodedCommand` file dialogs, tray balloon notifications, URL open, Explorer reveal, `message`/`ask`/`confirm` message boxes), HKCU Run autostart, and experimental app-scoped `WindowsKeychain` lookup/delete; `auro-desktop` desktop essentials cover Windows AppData `AppDirs`, atomic `AppStore`, registry theme detection/locale normalization, and HKCU deep-link registry rendering |

## Plugins and optional webview

- **Untrusted extensions:** on Linux, `auro-plugin` runs an explicit standalone plugin under Bubblewrap with private namespaces, bounded stdio JSON RPC, and only the granted `log.input` method; on Windows it launches a validated drive-absolute `.exe`/`.com` directly with only `SYSTEMROOT` in the environment and the same bounded versioned JSON RPC. The Linux path is a reference integration (not a sandbox security audit or hard resource limit); the Windows path is restricted-environment child-process isolation, not an OS sandbox.
- **Trusted native plugins:** `auro-plugin-native` loads a Blood `cdylib` by absolute path through a versioned C ABI on glibc Linux (`dlopen`) and Windows (`LoadLibraryW`), validating `/.../*.so` and drive-absolute `*.dll` paths respectively and rejecting UNC, relative, and traversal paths. Native code shares the host's privileges and remains mapped until process exit; it is not isolated.
- **Offline documentation webview (Linux, opt-in):** `auro-webview` launches a separate GTK 4 / WebKitGTK 6 helper for a bundled HTML document (at most 256 KiB). The normal app build does not link GTK or WebKitGTK. OAuth stays in the system browser.

## Develop and bundle on Windows

Use Blood `0.0.28`, Clang 19+ and a Visual Studio developer shell for the Windows SDK/CRT. Keep the checkout, compiler cache and temporary files on a local NTFS volume. Build the CLI and use a Windows scaffold:

```powershell
blood build auro_cli.main -o auro.exe
.\auro.exe new demo
.\auro.exe dev demo --watch
```

`dev` builds and runs `host.main`. In watch mode a successful rebuild replaces the previous process; a failed build leaves it alone. Windows scaffolds do not use the POSIX loader or restore in-memory state after restarting. Existing Linux scaffolds must replace the loader-based `host.main` with a regular Windows entry point.

```powershell
.\auro.exe bundle demo --name demo --app-version 0.1.0 --out dist
Expand-Archive .\dist\demo-0.1.0-windows-x86_64.zip .\unpacked
.\unpacked\demo.exe
.\auro.exe bundle demo --name demo --app-version 0.1.0 --out dist --installer
.\dist\demo-0.1.0-windows-x86_64-setup.exe --silent --dir "$env:LOCALAPPDATA\demo"
```

The Windows 11 builder writes a deterministic ZIP in pure Blood using `std.compress.deflate` and CRC32, alongside a BLAKE3 sidecar (no external `tar.exe` required). The ZIP contains the executable and `bundle-manifest.json`; the target does not need Blood or Clang. The ZIP does not install prerequisites or copy third-party DLLs or assets. Use an entry that only needs built-in Windows libraries, such as a Direct3D app. `--wgpu` is Linux-only.

Pass `--installer` to also build `<app>-<version>-windows-x86_64-setup.exe` and its `.blake3` sidecar. It embeds the ZIP payload after a generated std-only Blood setup stub, followed by a 56-byte `AUROSFX1` trailer containing the ZIP offset, length, and BLAKE3 digest; no IExpress, NSIS, or WiX tools are required on the builder. The setup stub supports `--verify-only`, `--silent`/`/S`, `--dir <target_dir>` (default `%LOCALAPPDATA%\<app>`), and `--uninstall --silent --dir <target_dir>`; it verifies the trailer and BLAKE3 digest, extracts STORE/DEFLATE ZIP entries with Zip-Slip checks, and writes the app executable and manifest. `--installer` requires Windows x86_64.

Pass `--nsis` to build `<app>-<version>-windows-x86_64-nsis-setup.exe` and its `.blake3` sidecar with `makensis` (or `MAKENSIS` env override). The generated Unicode NSIS script installs per-user into `%LOCALAPPDATA%\<app>`, writes HKCU uninstall metadata, creates a Start Menu shortcut, and removes all installed files on uninstall. Pass `--msi` to build `<app>-<version>-windows-x86_64.msi` and its `.blake3` sidecar with WiX Toolset v3 (`candle.exe` then `light.exe -sval`). The rendered WiX source uses a deterministic UUIDv5-formatted `UpgradeCode`, a validated MSI numeric `Major.Minor.Patch` version, and a single per-user `Win64` HKCU component. Both `--nsis` and `--msi` require Windows x86_64 and reuse the bundled ZIP payload and manifest.

Run `scripts/test-windows.ps1 -Auro .\auro.exe` from the Windows developer shell to exercise restart, recovery after a failed edit, execution from the extracted ZIP, installer verify/install/run/uninstall (`REG-089`), NSIS install/run/uninstall (`REG-098`), MSI install/run/uninstall (`REG-099`), and the signed `auro update` verify/install/status/rollback flow (`REG-082`).

## Windows desktop backend and autostart

`auro_desktop_windows.DesktopHost.Windows` implements `open_file`, `save_file`, `notify`, `open_url`, and `reveal_path` by launching `powershell.exe` directly with `-NoProfile -NonInteractive -STA -EncodedCommand <base64 UTF-16LE>`, using validated PowerShell single-quoted literals and the shared URL/path guards (no `cmd.exe` or raw shell strings). A Windows x86_64 app with `Ffi {}` provides `std.sys.Process`, `std.sys.Env`, and installs the `DesktopHost.Windows` layer; real dialogs and notifications require an interactive desktop session, while fake-`Process` coverage runs on both Linux and Windows.

`enable_windows_autostart`, `disable_windows_autostart`, and `is_windows_autostart_enabled` manage a `REG_SZ` UTF-16LE value in `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` through `windows_sys_core.win32.system.registry` (no shell). App IDs and executable paths are validated, and the command is quoted. On Windows, run `blood test -k REG-076 --engine native` to exercise the real registry lifecycle with a unique temporary app ID.

## Signed updates (`auro-update`)

`packages/auro-update` provides detached Ed25519 verification over exact manifest bytes, strict manifest schema validation, SemVer comparison, bounded artifact reads, constant-time BLAKE3 digest checks, atomic staging (`<root>/versions/.stage-<version>` → `<root>/versions/<version>`), atomic `<root>/state.json` updates, downgrade protection, and rollback (`install_release`, `rollback_release`, `verify_installed_release`, `read_install_state`). `auro bundle --emit-update-manifest <latest.json>` atomically builds/merges a multi-platform `latest.json` feed (`--update-url`, optional `--update-key`/`--update-key-id`/`--update-channel`/`--update-notes`), and `auro update verify <manifest> --signature <sig> --pubkey <64-hex>`, `auro update install <root> --manifest <path> --signature <path> --pubkey <hex> --artifact <name> --payload <path>`, `auro update rollback <root>`, `auro update status <root> [--pubkey <hex>]`, `auro update check <feed-url-or-file> --current <ver> --target <triple> [--channel <ch>]`, and `auro update download <feed-url-or-file> --current <ver> --target <triple> --out <dir> [--pubkey <hex> --key-id <id>] [--channel <ch>]` expose the flow on Linux and Windows x86_64.

`auro-update` keeps a bounded HTTPS `UpdateTransport` seam (`Memory` double for tests; the CLI supplies a `curl`/`curl.exe` transport restricted with `--proto =https --proto-redir =https`, a max size, and a 30-second timeout) and pure-Blood safe ZIP extraction (`extract_zip_safe`) that rejects traversal, absolute/drive/ADS paths, symlinks, oversized or too-many entries, bad CRCs, unsupported methods, and DEFLATE bombs. `REG-110`–`REG-114` cover these flows.

**Caveat:** Blood `0.0.28` `std.crypto` Ed25519 and `std.hash` BLAKE3 are pre-alpha and unaudited. The package itself grants no `.Net` or `.Process`; network transport is a caller-provided service, the system `curl` binary is the live HTTPS fetcher, and `latest.json` is not detached-signed as a whole (per-platform manifest/artifact signatures are verified). macOS `.app`/`.dmg` remain deferred. `scripts/fixtures/update/` holds deterministic signed fixtures for the Windows E2E check (`REG-082`).

## Windows Credential Manager

`auro_desktop_windows.WindowsKeychain(app_id)` implements `auro_desktop.KeychainHost` for generic credentials in the current Windows user's Credential Manager. In a Windows x86_64 host with `Ffi {}`, provide `std.Unsafe`, `windows_sys_crypto.Advapi32`, and `windows_sys_core.Kernel32` at the trusted app entry point, then install the `WindowsKeychain` layer inside that scope. The app's feature code only needs `auro_desktop.KeychainHost`. The binding packages come from the locked MIT-licensed `win32-blood` git revision `e395cc659cf9af7cf5c5bcec7dc4754bcba01af0` (recorded as version `0.1.0` in `package.lock`).

Choose a stable app ID you control. The target is `auro:keychain:v1/<hex-app-id>/<hex-service>/<hex-account>`, with each component encoded as lowercase hex of its UTF-8 bytes. For example, `app`, `svc`, and `acct` map to `auro:keychain:v1/617070/737663/61636374`. Provision entries with UTF-8 blob bytes through a trusted installer or another tool; Auro does not write entries, enumerate the vault, or read other target formats. The namespace prevents accidental collisions; it is not a security boundary against other processes running as the same Windows user.

Run `blood test -k REG-030 --engine native` from the signed-in Windows desktop session. The test writes and removes only its own temporary credential. We verified it on Windows 11 x86_64 in WinBoat; the same test did not pass in the guest's non-interactive SSH session.

## Linux Prerequisites

- **Pure Blood workspace (Phase 0, headless tests):** glibc 2.27+, Clang 16+.
- **Native GPU windows (`pkg/ui`, Phase 1+):**
  - Clang 19+
  - Vulkan driver
  - `wgpu-native` v29 and matching system headers (see below)
  - Dev headers: `wayland-client`, `xcb`, `xkbcommon`, `freetype2`, `harfbuzz`, `fontconfig`

## Bundle a Linux GPU app

On the **build machine**, run `doctor --setup-gpu` once to download the SDK into the user cache. Auro verifies the archive against the pinned SHA-256 of the official release before extracting it. For external `pkg/ui`, Blood 0.0.28 accepts SDK headers from system include directories, not the downloaded cache. Install the matching `webgpu.h` and `wgpu.h` from that SDK into `/usr/local/include/webgpu/` if your build image does not provide them in `/usr/include/webgpu/`. Auro never writes to system directories. Keep the library in the Auro cache.

```sh
blood run auro_cli.main -- doctor --setup-gpu
sdk="$HOME/.cache/auro/wgpu-native"
sudo install -Dm644 "$sdk/include/webgpu/webgpu.h" /usr/local/include/webgpu/webgpu.h
sudo install -Dm644 "$sdk/include/webgpu/wgpu.h" /usr/local/include/webgpu/wgpu.h
blood run auro_cli.main -- doctor
blood run auro_cli.main -- bundle /path/to/app --entry app.main --name my-app --app-version 2.4.1 --out dist --wgpu
```

With `--app-version 2.4.1`, the archive is `my-app-2.4.1-linux-x86_64.tar.gz`, the checksum is `my-app-2.4.1-linux-x86_64.tar.gz.blake3`, and the bundle manifest records `2.4.1`. Omit the flag to keep using the Auro-Blood version.

Pass `--deb` to also write `<app>_<version>_amd64.deb` and its `.blake3` sidecar. Non-GPU Debian packages install `/usr/bin/<app>` and `/usr/share/applications/<app>.desktop`. GPU Debian packages install the executable at `/usr/lib/<app>/bin/<app>`, the renderer at `/usr/lib/<app>/lib/libwgpu_native.so`, a `/usr/bin/<app>` launcher, and the desktop entry, so multiple GPU packages do not own a shared renderer path. Debian package names must be 2–64 lowercase letters, digits, or `-` characters starting with a letter or digit; versions are 1–48 bytes, start with a digit, use only ASCII letters, digits, `.`, `-`, `+`, or `~`, and cannot contain `..` or end with `-`. The builder uses GNU `tar`/`gzip` and writes the `ar` container itself, so `dpkg-deb` is not required to build; the E2E check also validates with `dpkg-deb` when it is available.

Pass `--rpm` to write `<app>-<version>-1.x86_64.rpm` and its `.blake3` sidecar in pure Blood (RPM v4 lead, signature/main headers with SHA-256 and file digests, SVR4 `newc` cpio payload compressed with gzip). RPM versions map `-` to `~` (for example `2.4.1-rc.1+build.7` becomes `2.4.1~rc.1+build.7`). Pass `--arch-pkg` to write `<app>-<version>-1-x86_64.pkg.tar.zst` and its `.blake3` sidecar in pure Blood (`.PKGINFO`, POSIX ustar tar, zstd); Arch versions map `-`/`~` to `_` and `+` to `.`. Both share the Debian install layout above, including app-private `--wgpu` paths, and need no `rpmbuild`, `fakeroot`, or distro packaging tools. `--rpm`, `--arch-pkg`, and `--deb` require Linux x86_64 and are rejected before creating output on other targets. `scripts/test-bundle.sh` verifies `.rpm` with `file`, `bsdtar`, and `7z`, and `.pkg.tar.zst` with `pacman -Qip` and `bsdtar`. AppImage and macOS `.app`/`.dmg` remain deferred.

`--wgpu` also needs `readelf` (binutils) on the builder. It refuses to package a binary without a dynamic dependency on `libwgpu_native.so`. `BLOOD_CC` is not required for `auro bundle`; it configures its own relocatable link. For direct `blood build` commands, use the `wgpu-clang` generated by the current `doctor --setup-gpu`.

On the **destination**, extract the `.tar.gz` and start `my-app.AppDir/AppRun`. The Linux x86_64 bundle carries `libwgpu_native.so`, but does not carry the OS's graphics stack: use a compatible glibc system, a graphical session, the Vulkan loader and driver, and the XCB, Wayland client, xkbcommon, FreeType, HarfBuzz and Fontconfig runtime libraries. Blood, the SDK and compiler are not required.

Pass `--appimage` to build `<app>-<version>-x86_64.AppImage` and its `.blake3` sidecar. The builder ensures `<app>.AppDir` contains `<app>.svg`, `.DirIcon`, and `Icon=<app>` in `<app>.desktop`, then runs `appimagetool` (or the `APPIMAGETOOL` env override) with `ARCH=x86_64`. `--appimage` requires Linux x86_64 and a local `appimagetool`; missing tools report an actionable archive error.

Pass `--flatpak` to build `<app>-<version>-x86_64.flatpak` and its `.blake3` sidecar. The builder derives a three-segment reverse-DNS application ID (`org.auro.<sanitized>`), renders minimal-sandbox `[Application]`/`[Context]` metadata (Wayland/X11 sockets, DRI, IPC; no host filesystem or network access), stages `files/` plus exported desktop and scalable SVG icons, and runs `flatpak build-export` then `flatpak build-bundle` (or the `FLATPAK` env override) for x86_64. `--flatpak` requires Linux x86_64 and a local `flatpak`; missing tools report an actionable archive error.

### Linux preview release gate

CI uses X11 under Xvfb with Mesa software Vulkan to open the extracted window, check the loaded library path, and enforce the idle PSS memory budget (`idle_pss_kb`). It also rejects a rendererless binary presented as a GPU bundle. To repeat the test for a preview, keep the smoke archive on the builder:

```sh
out=$(mktemp -d)
AURO_GPU_TEST_OUT="$out" ./scripts/test-gpu-bundle.sh
```

Transfer the archive and the test script to a clean Linux x86_64 guest with the runtime dependencies above, Xvfb, `xauth` and `xdotool`. Confirm Blood and system wgpu-native are absent, then run `bash test-gpu-bundle.sh gpu-smoke-*.tar.gz` there. With an archive argument the script only extracts and runs the app: it never builds or downloads anything.

This path was verified on Ubuntu 24.04.5 LTS x86_64 in a QEMU/KVM guest (kernel `6.8.0-155-generic`, Mesa `25.2.8-0ubuntu0.24.04.5` software Vulkan). Hardware Vulkan, Wayland sessions, and other Linux distributions were not verified by this test.
