# AGENTS.md — Auro-Blood

Canonical instructions for AI coding agents and human contributors working in `pdl-clay/auro-blood`.

## Project Identity

- **What:** Native desktop application framework for the [Blood](https://blood-lang.org) programming language — Tauri's app shell over Blood's native GPU `pkg/ui`, with true view-level hot reload (`--export-rt` + `--emit dylib`).
- **Origin:** Brazilian open-source project (`pdl-clay`), sister project to [`pdl-clay/auro`](https://github.com/pdl-clay/auro) (Rust + GPUI).
- **License:** Dual-licensed `MIT OR Apache-2.0`.
- **Toolchain pin:** `workspace.blood` pins `toolchain: "0.0.28"`. Never bump the Blood toolchain inside unrelated PRs.

## Architecture Map

| Path | Role | Capabilities (`caps`) |
|---|---|---|
| `workspace.blood` | Workspace root & compiler pin (`0.0.28`) | — |
| `blood-lint.json` | Linter config (`{"lexicon": true}`) | — |
| `packages/auro-core/` | Pure app contract: `AppConfig`, `SnapshotEnvelope` (`encode_snapshot`/`decode_snapshot`), `ReloadTrace` JSON, restart labels | `[]` (pure) |
| `packages/auro-hot/` | Hot-reload runtime contracts: `GenerationTable` (`stage_load` / `commit_active`), `ReloadOutcome`, `outcome_label`, ABI-probe classification | `[]` (pure) |
| `packages/auro-desktop/` | Capability-scoped `DesktopHost` (`open_file`, `save_file`, `notify`, `open_url`, `reveal_path`, `message`/`ask`/`confirm` dialogs), `KeychainHost` (`LinuxSecretService` + `Memory`), XDG `AutostartEntry`, strict URL guard, linear `SingleInstance` lock, `relaunch_current_process`; desktop essentials: `AppDirs` (Linux XDG + Windows AppData), typed atomic `AppStore`, OS theme/locale detection (`dirs.blood`, `store.blood`, `system.blood`), and custom-scheme deep-link validation + Linux XDG / Windows HKCU handler rendering (`deeplink.blood`) | `[.Fs, .Process]` |
|`packages/auro-desktop-windows/`|Windows x86_64 `DesktopHost.Windows` layer (direct `powershell.exe -EncodedCommand` scripts with quoted-literal escaping, including `message`/`ask`/`confirm` message boxes), HKCU Run autostart, and optional `WindowsKeychain` layer for app-scoped Credential Manager read/delete|`[.Env, .Fs, .Process]` to import `auro-desktop`; native FFI provided by the host|
| `packages/auro-bundle/` | Relocatable Linux AppDir + `.tar.gz` (`build_linux_bundle`), opt-in Linux `.deb`/`.rpm`/`.pkg.tar.zst`/`.AppImage`/`.flatpak` (`build_linux_deb`/`build_linux_rpm`/`build_linux_arch_pkg`/`build_linux_appimage`/`build_linux_flatpak`, `flatpak.blood`), pure-Blood Windows `.zip` (`build_windows_bundle`), self-extracting `setup.exe` (`build_windows_installer`, `windows_installer.blood`), and NSIS/MSI installers (`build_windows_nsis`/`build_windows_msi`, `windows_nsis.blood`/`windows_msi.blood`), all with BLAKE3 sidecars | `[.Env, .Fs, .Process]` |
| `packages/auro-update/` | Signed release manifests (detached Ed25519 over exact bytes), multi-platform `latest.json` feed (`UpdateFeed`/`PlatformRelease`, plus `upsert_feed_platform` builder/merger), key rotation (`TrustedKey`/`verify_release_manifest_with_keyring`), BLAKE3 artifact size/digest checks, path-based staged install and rollback (`ReleaseManifest`, `InstallState`, `install_release`, `install_release_from_path`, `rollback_release`, `verify_installed_release`), network transport seam (`UpdateTransport` with `Memory` double; bounded HTTPS checks via `check_remote_update`/`download_and_verify_update`), and pure-Blood safe ZIP extraction (`extract_zip_safe` with path/symlink/size/entry-count/CRC/DEFLATE bounds, `extract.blood`); the package itself grants no `.Net`/`.Process`; Blood `0.0.28` crypto is pre-alpha/unaudited | `[.Fs, .Random]` + pure `semver` dep |
| `examples/log-viewer/` | Phase 2 two-window reference app (Main Log Viewer + Settings) wired into root workspace & CI with headless `ui.FakeShell` + `DesktopHost.Memory` + `MemFs` tests | `[.Fs, .Process, .Stdio]` + `ui` |
| `packages/auro-cli/` | CLI entry (`auro_cli.main` -> `u8`): `new <dir>`, `dev [dir] [--watch]`, `bundle [dir] [--entry --name --app-version --out --wgpu --deb --rpm --arch-pkg --appimage --flatpak --installer --nsis --msi --emit-update-manifest <latest.json> --update-url --update-key --update-key-id --update-channel --update-notes]`, `update verify|install|rollback|status|keygen|sign|check|download` (with a curl-backed HTTPS `UpdateTransport` in the CLI), `doctor [--setup-gpu]`, `version`, `help` (uses `pkg/watch`) | `[.Clock, .Env, .Fs, .Process, .Random, .Stdio]` + `Ffi {}` |
| `examples/hot-ui/` | Standalone `pkg/ui` hot-reload example with composite `Session { state, scene }` guarding `State` + `Msg` and staged `GenerationTable` tokens | — |
| `packages/auro-plugin/` | Linux Bubblewrap launcher and Windows restricted-environment child-process host (SYSTEMROOT-only env) with bounded stdio RPC; validates Linux/Windows plugin paths and grants only `log.input` | `[.Env, .Process, .Stdio]` + FFI descriptor fence |
| `examples/log-format-plugin/` | Standalone external log formatter for the Linux RPC host | `[.Stdio]` |
| `scripts/test-plugin-rpc.sh` | Linux E2E checks for plugin RPC authorization, sandbox isolation, and invalid sessions | — |
| `packages/auro-plugin-native/` | glibc Linux `dlopen` and Windows `LoadLibraryW` loader for explicitly trusted `cdylib`/DLL plugins with a versioned C ABI and strict Linux/Windows path validation | `[.Env, .Stdio]` + FFI loader (`native_loader.c`) |
| `examples/native-log-format-plugin/` | Standalone Blood `cdylib` log formatter for the trusted loader | `[]` + FFI exports |
| `scripts/test-plugin-native.sh` | Linux E2E checks for the native formatter and rejection of incompatible libraries and results | — |
| `packages/auro-webview/` | Opt-in Linux launcher for offline documentation; no GTK/WebKit link | `[.Process]` |
| `examples/offline-docs/` | Offline help reference app and separately built WebKitGTK 6 helper | `[.Env, .Process, .Stdio]` in Blood |
| `scripts/test-webview-docs.sh` | Real WebKit checks for rendering and enforced offline document policy | — |
| `scripts/check-policy.py` | Tier-0 CI policy, 2-way pin (`workspace.blood` ↔ `packages/auro-core/lib.blood`; CI reads `workspace.blood` dynamically), AI-index integrity, and append-only `regression_tests.blood` tamper guard | — |
| `scripts/test-hot-reload.sh` | Tier-2a CI integration test (`REG-001`: relative `auro new`/`dev` + 4-gen `.so` swap + 60B `.rodata` + `abi_mismatch`) | — |
| `scripts/check-perf.py` | Performance budget checker using `scripts/perf-budgets.json` (first `auro dev` cycle, bundled cold start, binary payload, idle PSS) | — |
| `scripts/test-perf.sh` | Tier-0 self-test for the performance budget checker, covering budget bounds and failure paths | — |
| `scripts/test-bundle.sh` | Tier-2b CI integration test (`REG-023`: `auro bundle` `$ORIGIN/../lib` `RUNPATH`, `.tar.gz` + `.blake3`, clean `env -i PATH=/usr/bin:/bin` execution, plus `.deb`, `.rpm` (`file`/`bsdtar`/`7z`), and `.pkg.tar.zst` (`pacman -Qip`/`bsdtar`) checks) | — |
| `scripts/test-windows.ps1` | Windows E2E: `REG-034` dev rebuild, `REG-035` portable ZIP, `REG-089` setup.exe, `REG-098` NSIS, `REG-099` MSI, and `REG-082` signed updates | — |
| `scripts/test-desktop-autostart.sh` | Linux E2E: `desktop-file-validate` + GLib parser/launch check for autostart `Exec` escaping and `%` rejection | — |
| `scripts/test-gpu-bundle.sh` | Tier-2c CI integration test (`REG-026`: rejects rendererless bundles, opens extracted Vulkan window under Xvfb, verifies the loaded `libwgpu_native.so` path, enforces idle PSS budget) | — |
| `.agents/skills/auro-blood-regression-testing/` | Project-local Agent Skill encoding the `RED -> GREEN -> LOCK` regression workflow and Blood `0.0.28` test patterns | — |
| `docs/architecture/` | Technical specs & invariants (`hot-reload.md`, `security-boundaries.md`) — canonical English | — |
| `docs/reference/` | Honest platform support matrix (`platform-support.md`) — canonical English | — |
| `llms.txt` | Compact navigation index for AI agents | — |
| `context7.json` | Context7 MCP indexing config (excludes `.pt-BR.md`, enforces Blood/hot-reload rules) | — |
| `scripts/build-docs.py` | Static GitHub Pages generator (`index.html`, `/llms.txt`, `/llms-full.txt`, `robots.txt`, `sitemap.xml`) | — |
| `scripts/docs_portal.py` | Static documentation portal renderer (`_site/docs/` pages, navigation, search index, Markdown-to-HTML), imported by `scripts/build-docs.py` | — |

## Blood `0.0.28` Native Agent Tooling & Discovery

Generic code indexers (`prowl`, `spannercg`) do not index `.blood` files yet. **Always use Blood's built-in offline introspection tools instead of blind grepping:**

- `blood map [--sig] [--docs] [--deps] [--outline]` — inspect workspace, `std`, and `pkg/*` symbols and signatures.
- `blood show [--sig | --docs | --callers] SYM...` — inspect exact definitions and callers.
- `blood pkg search [QUERY]` — offline catalog of first-party packages (`ui`, `ui.app`, `watch`, `walk`, `toml`, `config`, `semver`, `verify`, etc.).
- `blood guide <topic>` — offline language/stdlib cheat sheets (`ui`, `ffi`, `packages`, `traps`, `upgrading`, `effects`, `testing`).
- `blood --json check` & `blood lint --dead --entry auro_cli.main` — machine-readable diagnostics and dead-code checks.
- Bundled Blood agent skill: `~/.blood/toolchains/v0.0.28/share/skill/SKILL.md`.

## Hard Engineering Invariants

0. **Linux and Windows have equal first-class priority.** Stabilize both Linux (`x86_64`) and Windows (`x86_64`) equally before prioritizing other platforms. Never treat Windows as a secondary or best-effort target: every feature, bugfix, CLI behavior, path/filesystem/process change, and release gate must be designed and verified for both Linux and Windows (including running `blood test --guard` and `scripts/test-windows.ps1` on Windows / WinBoat VM when available).
1. **Never fork `pkg/ui` or `std`.** Keep the adapter boundary thin so `0.0.x` Blood upgrades stay cheap.
2. **Never `dlclose` old guest `.so`/`.dylib` generations during a dev session.** Unloading unmaps `.rodata` and invalidates static `str` slices stored in host-owned state. `auro_hot.GenerationTable` retains all loaded handles until host exit.
3. **Decouple staging from promotion (`stage_load` → ABI probe → `commit_active`).** Never promote a newly `dlopen`'d handle to `active_handle` before `std.hot.try_with_box_mut` succeeds.
4. **Guard BOTH `State` and `Msg` / `ui.Scene<Msg>` across dylib reloads.** Adding a UI widget often changes `enum Msg` without changing `State`; guard a composite session carrier (or keep `ui.Scene<Msg>` guest-managed over a `Msg`-erased host window).
5. **Decouple in-memory `AbiMismatch` from `SnapshotRestoreOutcome`.** Never trust a manual `schema_version: u32` alone to decide whether a restart snapshot decoded cleanly.
6. **Keep `caps` minimal.** Core packages stay `caps: []`. Never grant `.Fs`, `.Net`, or `allow_ffi` where not strictly required.
7. **Blood `0.0.28` syntax traps to avoid:**
   - No inherent `impl Type { ... }` blocks; define methods as `pub fn Type.method(t: Type, ...)`.
   - `self` is not a keyword; name the receiver parameter explicitly (`mut t: GenerationTable`).
   - No `/* */` block comments; use `//` or `///`.
   - Leading-dot enum literals (`.Some(...)`, `.Dark`) require an expected type at the site.
   - Use `std.sys.Env.var("K")` and `std.os.args()` (excludes `argv[0]`).

## Blood `0.0.x` Upgrade Sequence

Compiler upgrades happen only in dedicated PRs (`blood-upgrade` label):

1. Read `~/.blood/toolchains/v<NEW>/share/migrations/UPGRADE.md`.
2. Update `toolchain` in `workspace.blood` and `BLOOD_PIN` in `packages/auro-core/lib.blood` (CI derives the pin dynamically from `workspace.blood`).
3. If `package.lock` exists, run `blood pkg update` **before** `blood rewrite` and commit/stage cleanly (`blood rewrite --apply` refuses dirty trees and stale lock refs).
4. Run `blood rewrite --to <NEW> --apply` and `blood lint --fix`.
5. Run all verification gates below.

## Mandatory Documentation & Changelog Rules

1. **Update `CHANGELOG.md`** under `## [Unreleased]` using Keep-a-Changelog categories (`Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Docs`, `Security`). *Exemption:* pure chore, CI-only, or Dependabot PRs do not need a changelog entry.
   - **Community progress thread (Blood Discord `#community-projects`):** `https://discord.com/channels/1585068616708128942/1588182069903884378` — post milestone/phase updates here when shipping notable progress (only with explicit user confirmation).
2. **Bilingual boundary:**
   - **Bilingual (EN + PT-BR, keep in sync):** root user/contributor docs (`README*`, `ROADMAP*`, `CONTRIBUTING*`, `CODE_OF_CONDUCT*`, `SECURITY.md`).
   - **Canonical English:** `AGENTS.md`, `llms.txt`, `CHANGELOG.md`, and deep technical specs under `docs/**`.
3. **Keep `AGENTS.md` and `llms.txt` accurate** whenever adding a package, CLI command, or architecture doc.
4. **Never fabricate metrics or platform claims.** Update `docs/reference/platform-support.md` and benchmark tables only with observed measurements and environment context.

## Anti-Regression Rules & Verification Gates

Before fixing any bug or editing core/hot/CLI packages, read `.agents/skills/auro-blood-regression-testing/SKILL.md`.

1. **Rule of Iron (`RED -> GREEN -> LOCK`):** Reproduce every bug with a failing `test "REG-NNN: ..."` in `packages/<pkg>/regression_tests.blood` (or `scripts/test-hot-reload.sh` for dynamic-linker E2E bugs) **before** editing production code.
2. **Append-Only Regression Suites:** `packages/*/regression_tests.blood` are append-only. **NEVER** delete, rename, `@skip`, or reduce `assert` counts in them. `scripts/check-policy.py` fails CI on violations unless a human attaches the `allow-regression-edit` PR label.
3. **`.rodata` 23-Byte SSO Rule:** Blood `0.0.28` inlines `str <= 23` bytes. Any `.rodata` survival test across dylib swaps MUST use a static literal **`>= 24` bytes** and verify it *after* promoting a subsequent generation.
4. **Full 4-Tier Pre-Push Gate Sequence:**

```sh
python3 scripts/check-policy.py --base origin/main
python3 scripts/build-docs.py && rm -rf _site
blood check
blood lint
blood test --guard
blood test --release --guard --seeds 0:64
blood test --asan
./scripts/test-hot-reload.sh
./scripts/test-bundle.sh
./scripts/test-perf.sh
./scripts/test-desktop-autostart.sh
```

On Linux, also run the Phase 4 E2E scripts: `./scripts/test-plugin-rpc.sh`, `./scripts/test-plugin-native.sh`, and `./scripts/test-webview-docs.sh`.

For Linux GPU bundle changes, also run `./scripts/test-gpu-bundle.sh` with the [builder SDK and system headers](docs/reference/platform-support.md#bundle-a-linux-gpu-app), Xvfb, xauth, xdotool, and a Vulkan driver. Run the target-side check on a clean Linux guest before publishing a Linux preview.

**Windows parity gate (equal priority with Linux):** on Windows (or the local WinBoat Windows 11 VM), run:

```powershell
blood check
blood lint
blood test --guard
blood test --release --guard --seeds 0:64
blood build auro_cli.main -o auro.exe
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test-windows.ps1 -Auro .\auro.exe
```
