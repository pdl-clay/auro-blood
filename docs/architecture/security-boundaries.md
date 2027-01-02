# Security Boundaries

Initial Phase 5 boundary review (2027-01-01), including the adjacent desktop autostart formatter, desktop path launching, CLI diagnostic output, and bundle manifest decoding. It now also covers the Windows `DesktopHost.Windows`/HKCU Run autostart layers, the Linux/Windows plugin loader and RPC hosts, and the Phase 5 updater security boundary (`auro-update`). This is not a full security audit, sandbox certification, or resource-confinement guarantee; report vulnerabilities through [SECURITY.md](../../SECURITY.md). **Blood `0.0.28` `std.crypto` Ed25519 and `std.hash` BLAKE3 are pre-alpha and unaudited**, so `auro-update` cryptographic verification is not a production-grade security boundary until that foundation is independently audited.

## Hot reload and snapshots

`auro dev` builds and loads guest libraries from the application's own workspace, so local project sources are trusted. The `GenerationTable` library contract stages handles before the structural ABI probe and retains them until process exit so `.rodata` pointers stay valid; generated Linux scaffold hosts vendor `auro_hot`, commit only the exact staged token after a successful probe, never call `dlclose`, and exit 3 on ABI mismatch. Snapshot files are local developer artifacts decoded as JSON with an explicit schema version, and malformed or incompatible data falls back to the labelled reset path. There is no remote input or privilege boundary in this path.

**2027-01-01 finding fixed:** `GenerationTable.commit_active` only checked that a handle existed in the retained set, so forged generation/handle combinations or replayed stale tokens could select an older generation. It now requires the exact staged generation/handle pair and rejects generations at or below the active generation; `REG-040` locks the library invariant. The generated Linux `auro dev` scaffold host now vendors `auro_hot` and wires this staged-token guard into its load/probe/commit path; `REG-050` and `scripts/test-hot-reload.sh` lock the scaffold wiring and runtime behavior.

## Untrusted plugin RPC

`auro-plugin` launches an explicit absolute plugin path under `/usr/bin/bwrap` with private namespaces (`--unshare-all --unshare-user --disable-userns`), `--cap-drop ALL`, `--new-session`, `--die-with-parent`, `--clearenv`, and `--chdir /`. Only `/plugin` and the trusted system runtime directories are bind-mounted read-only; failures to create the sandbox fail closed without running the plugin. The host fences descriptors `>= 3` as close-on-exec before spawning, clears the environment, and exposes only stdio pipes. The session is bounded to 2 seconds, 8 requests, 8 KiB frames, and a 512-byte input line. Versioned JSON RPC grants only `log.input`; every other method returns `permission_denied` without calling a host service. A successful result requires one printable text value, no trailing data, and clean exit code 0.

**2027-01-01 finding fixed:** result validation rejected C0/C1 controls and bidi controls but accepted Unicode line and paragraph separators (`U+2028`, `U+2029`), which could forge output lines. `printable` now rejects both; `REG-039` and the `line_sep` case in `scripts/test-plugin-rpc.sh` lock the behavior.

On Windows (`std.os.target() is .Windows`), `auro-plugin` requires a drive-letter absolute `.exe`/`.com` path (rejecting relative/drive-relative paths, UNC `\\server\share`, `..`, stream colons, illegal filename characters, and controls/NUL) and launches it directly through `std.sys.spawn_io` with `Command.env = .Some(["SYSTEMROOT=..."])`, which **replaces the entire environment** (no `USERPROFILE`, `APPDATA`, `PATH`, tokens, or caller secrets). The POSIX `close_range(CLOEXEC)` descriptor fence is skipped on Windows because inherited POSIX descriptors do not exist there; the same 2-second / 8-request / 8 KiB-frame / 512-byte-line bounded versioned JSON RPC runs, with only `log.input` granted and printable result validation. **Windows isolation is weaker than Linux:** there is no Bubblewrap, AppContainer, or Job Object confinement, so the plugin runs with the user's own file/network privileges; use the Linux Bubblewrap host for untrusted plugins requiring namespace isolation. `REG-120`/`REG-121` lock Windows path, env-scrub, host-selection, and method-grant invariants; `scripts/test-plugin-rpc.sh` covers real Linux isolation.

Limits: the Linux path is a reference integration, not a full sandbox security audit and not hard CPU, memory, or process-count confinement; the Windows path is restricted-environment child-process isolation only, not an OS sandbox.

## Trusted native plugins

`auro-plugin-native` validates the plugin path in Blood before calling the C loader: Linux glibc requires an absolute POSIX path ending in `.so`; Windows requires a drive-letter absolute path (`C:\...`, `D:\...`, case-insensitive `.dll`) and rejects UNC `\\server\share`, relative/drive-relative paths, `..`, stream colons, illegal filename characters, and controls/NUL. Paths exceeding 4096 bytes are rejected. On Linux glibc it loads with `dlopen(RTLD_NOW | RTLD_LOCAL)`, checks the export owner through the library's link map, requires `auro_plugin_abi_version == 1` before calling `auro_plugin_format_v1`, and validates the returned byte count and UTF-8 in the host. On Windows it converts the UTF-8 path to UTF-16 and calls `LoadLibraryW`; `GetProcAddress` searches only the loaded module (so a dependency cannot satisfy a missing export), and `GetLastError() == ERROR_BAD_EXE_FORMAT` maps to the ABI-mismatch diagnostic. Loaded handles are retained (`dlopen` without `dlclose`, `LoadLibraryW` without `FreeLibrary`) so `.rodata` pointers stay valid until process exit. Native code is trusted: constructors can run during library load before ABI validation, the library runs with the host's privileges, and it is never unloaded during the process. Use the isolated RPC host for untrusted extensions (prefer Linux Bubblewrap when isolation matters). `REG-118`/`REG-119` lock Windows/Linux path validation and loader diagnostics; `scripts/test-plugin-native.sh` covers the real Linux loader.

## Optional offline documentation webview

`auro-webview` launches a separate trusted GTK 4 / WebKitGTK 6 helper and streams one UTF-8 document of 1–256 KiB over stdin. The helper serves only `auro-docs://local/index.html` with a response CSP of `default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; sandbox`, uses an ephemeral WebKit network session, disables JavaScript and developer extras, allows navigation and response decisions only for that exact URI, denies permission requests, cancels downloads, and suppresses the context menu. There is no web-to-host bridge, local-file or remote-page loading, or OAuth flow; the policy is not an OS sandbox for untrusted content.

## Desktop autostart formatting

`auro_desktop.format_linux_desktop_entry` writes an XDG autostart `.desktop` file from a validated `app_id`, display name, and executable path. Control bytes/newlines and path traversal in `app_id` are rejected so the file cannot inject new keys or escape the autostart directory.

**2027-01-01 finding fixed:** `Exec` was written unquoted with raw `%` characters, so paths containing spaces or reserved characters could split into multiple arguments and `%` field codes could be expanded by the desktop launcher; literal backslashes in `Name`/`Exec` were not escaped. `Exec` now applies both Desktop Entry encoding layers (string-value escaping before Exec quoting: a literal backslash becomes four backslashes on disk, quote/dollar/backtick are preceded by two), while `Name` doubles literal backslashes. Executable paths containing `%` are rejected because GLib resolves the executable path before expanding field codes; `REG-041`, `REG-047`, and `scripts/test-desktop-autostart.sh` (real validator and GLib launch) lock the behavior.

## Desktop path launching

`DesktopHost.reveal_path` validates paths before passing a parent directory to `xdg-open` on Linux; empty paths and control bytes were already rejected.

**2027-01-01 finding fixed:** Paths starting with `-` were accepted, and `xdg-open` scans arguments for options such as `--help`, `--manual`, and `--version`. `validate_safe_path` now rejects leading `-`, so a path cannot select launcher options; `REG-044` and `REG-044b` lock the behavior.

## CLI diagnostic output

`auro doctor` prints the pinned toolchain, selected environment variables (`BLOOD_CC`, `WAYLAND_DISPLAY`, `DISPLAY`), and managed GPU SDK status to stdout.

**2027-01-01 finding fixed:** Environment values, `HOME`-derived GPU SDK paths, compiler/host diagnostics, and user-supplied path/argument diagnostics were interpolated verbatim, so control characters, terminal escape sequences, Unicode separators, and bidi controls could forge output lines or manipulate the terminal. `format_env_status` escapes environment values, doctor/setup guidance uses fixed `~/.cache/auro/wgpu-native` text and a copyable `$HOME`-relative export command, and CLI diagnostics escape untrusted error/tool output across doctor, GPU setup, bundle compiler/inspect/archive diagnostics, Linux and Windows dev builds, and watcher paths; `REG-042`, `REG-046`, `REG-051`, `REG-052`, `REG-056`, `scripts/test-bundle.sh`, `scripts/test-gpu-bundle.sh`, `scripts/test-hot-reload.sh`, and `scripts/test-windows.ps1` lock the behavior.

## Bundle manifest decoding

`auro_bundle.decode_manifest` parses `bundle-manifest.json` from distributed archives; the manifest is data crossing an artifact boundary.

**2027-01-01 finding fixed:** The decoder previously checked only a nonzero `schema_version`, `app_name`, `version`, and `entry`. It accepted future schema versions, arbitrary `target`/`rpath` values, path traversal in `binary_rel`, and malformed `binary_blake3` digests. It now requires the exact `BUNDLE_MANIFEST_VERSION`, valid app/version/entry fields, a 64-character lowercase hex digest, and a known target with its exact `rpath` and `binary_rel` layout; Windows manifests also reject `includes_wgpu`; `REG-043` locks the behavior.

## Windows desktop backend and autostart

`auro_desktop_windows.DesktopHost.Windows` implements the shared `DesktopHost` service by invoking `powershell.exe` directly with `-NoProfile -NonInteractive -STA -EncodedCommand <base64 UTF-16LE>`. It never calls `cmd.exe`, `win_shell`, or a raw shell command string. User-supplied titles, paths, URLs, and notification bodies are validated and embedded as PowerShell single-quoted literals (`powershell_quote`), which doubles literal `'` characters and rejects ASCII controls, DEL, and Unicode line/paragraph separators (`U+2028`, `U+2029`); URLs also pass the shared `http`/`https`/`mailto` allowlist. File paths reject empty values, leading `-`, control bytes, and `"`. Dialog stdout strips trailing CR/LF only, and process failures map to `Unsupported`, `Cancelled`, or `BackendFailed`.

`enable_windows_autostart`, `disable_windows_autostart`, and `is_windows_autostart_enabled` write, remove, or query a `REG_SZ` UTF-16LE value under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` via `windows_sys_core.win32.system.registry`. `format_windows_autostart_command` validates `app_id` (no traversal/control bytes) and `exec_path` (no controls, leading `-`, `"`, or `%`) and quotes the executable path. No shell or batch script is generated. `REG-073`–`REG-075` lock the escaping/format and fake-`Process` behavior; `REG-076` is the Windows-only real-registry lifecycle test. Real GUI dialogs and balloon notifications require an interactive desktop session; headless/CI coverage uses fake `std.sys.Process`.

## Updater security boundary (`auro-update`)

`auro-update` treats release manifests, update feeds, artifacts, and on-disk install state as untrusted input. The package itself grants no `.Net` or `.Process`: network access is a caller-provided `UpdateTransport` service seam (the CLI supplies a `curl`/`curl.exe` transport restricted to HTTPS), and archive extraction is a pure-Blood routine in the package. The package verifies and stages manifests and artifacts, checks/downloads updates through the transport seam, and extracts ZIPs safely.

**Trust model.**

- **Detached Ed25519 over exact manifest bytes.** `verify_release_manifest` requires a 128-character lowercase hex signature decoding to 64 bytes and verifies it over the **exact raw manifest bytes before any JSON parsing**; malformed UTF-8/JSON or schema violations fail closed. The manifest must use schema version `1`, app name `[A-Za-z0-9][A-Za-z0-9_-]{0,63}`, a SemVer version, `linux-x86_64`/`windows-x86_64` target, `signature_algorithm == "ed25519"`, `1..=16` uniquely named artifacts with ASCII-safe names (no leading `.`/`-`, no `..`, <=128 bytes), lowercase 64-hex BLAKE3 digests, and `1..=256 MiB` sizes.
- **Key rotation.** `verify_release_manifest_with_keyring` resolves the caller-supplied `key_id` against `TrustedKey[]` and fails closed with `UnknownKeyId` when absent (including revoked or old rings); a matching id with the wrong key yields `SignatureInvalid`. The keyring is trusted caller configuration; duplicate ids resolve to the first entry.
- **HTTPS-only feed/artifact URLs.** `UpdateFeed` validation requires `schema_version == 1`, channel `stable`/`beta`/`nightly`, validated `key_id`/`pub_date`/bounded `notes`, `1..=16` unique targets, and `https://` artifact URLs (<=2048 bytes, no controls or spaces); non-HTTPS URLs fail with `InvalidUrl`. Transport implementations must enforce HTTPS; the CLI `curl` transport pins `--proto =https --proto-redir =https`, bounds file size and time, and never follows HTTPS→HTTP downgrades.
- **Bounded transport and verified download.** `check_remote_update` fetches `latest.json` through `UpdateTransport` with a byte cap and validates the feed; `download_and_verify_update` downloads the selected artifact into the destination directory with a byte cap, then checks exact size, BLAKE3 digest, and the detached Ed25519 artifact signature through the keyring before publishing the final path atomically.
- **Safe ZIP extraction.** `extract_zip_safe` validates every entry path (rejecting absolute, drive-letter/ADS colon, backslash-escape, and `.`/`..` traversal components), entry type (no symlinks), supported methods (STORE/raw DEFLATE), per-entry and aggregate uncompressed sizes, entry count, and CRC32, bounding DEFLATE expansion before writing under `dest_dir`.
- **BLAKE3 digest + exact byte size before staging.** `verify_artifact_bytes`/`verify_artifact_fields` check exact byte length (`ArtifactSizeMismatch`) and compare BLAKE3 digests constant-time with `std.crypto.ct_eq_fixed` (`ArtifactDigestMismatch`) before any staging. Manifest, signature, state, and artifact reads use `std.sys.Fs.read_regular_bounded_nofollow` with byte caps (64 KiB manifest/state, 256 MiB artifact) to reject symlinks and unbounded reads.
- **Atomic staging, pointer switch, and rollback.** `install_release` verifies signature, artifact-name membership, size, and digest, blocks downgrades by SemVer precedence (`DowngradeBlocked` for lower; `AlreadyCurrent` for equal), rejects app/target drift (`AppMismatch`/`TargetMismatch`), writes `<root>/versions/.stage-<version>` (manifest, signature, artifact), renames it to `<root>/versions/<version>`, and commits the `<root>/state.json` active pointer with `std.sys.Fs.write_atomic`. Staging failure cleans the stage directory and leaves prior state untouched; a failed state write removes the new version directory. `rollback_release` re-verifies the retained version directory's recorded manifest hash, schema, version match, and artifact size/digest (digests come from `state.json`; rollback takes no key and does not re-run Ed25519 verification), then atomically rewrites the active pointer—callers should run `verify_installed_release` after rollback. `verify_installed_release` re-verifies the active manifest signature, recorded manifest digest, artifact size/digest, and state consistency.

**Pre-alpha cryptographic caveat.** Blood `0.0.28` `std.crypto` Ed25519, `std.hash` BLAKE3, constant-time helpers, and TLS (for any future fetcher) are pre-alpha and unaudited. Signature authenticity, digest collision resistance, and key handling are therefore **not a production-grade security boundary** until those primitives are independently audited; do not treat these checks as hardened against implementation flaws or side channels.

### Threat matrix

| Threat | Mitigation in code | Locked by |
|---|---|---|
| Tampered manifest after signing | Ed25519 over exact raw bytes before parsing; malformed/uppercase/wrong-length signatures and schema drift rejected | `REG-077`, `REG-080` |
| Downgraded version / replay of older signed release | `resolve_update`/`resolve_feed_update` SemVer precedence; `install_release` rejects lower (`DowngradeBlocked`) and equal (`AlreadyCurrent`) | `REG-078`, `REG-079` |
| Unknown/revoked key ID or wrong key | `verify_release_manifest_with_keyring` fails closed with `UnknownKeyId`; matching id with wrong key gives `SignatureInvalid`; 64-lowercase-hex key parsing | `REG-077`, `REG-090`, `REG-093` |
| Truncated, extended, or modified artifact | Exact size check (`ArtifactSizeMismatch`) + constant-time BLAKE3 (`ArtifactDigestMismatch`) before staging; bounded nofollow read; `verify_installed_release` re-checks | `REG-077`, `REG-079`, `REG-080`, `REG-091` |
| Path traversal in artifact name, version, or install root | Manifest artifact names reject `.`/`-` prefixes, `..`, and out-of-set bytes; app/version/target/state validated before path joins; corrupt state fails closed; root rejects empty/control bytes | `REG-077`, `REG-079`, `REG-091` |
| Non-HTTPS URL / redirect downgrade | Feed platform URLs require `https://`, <=2048 bytes, no controls/spaces (`InvalidUrl` on render/parse/select). Live CLI `curl` transport enforces `--proto =https --proto-redir =https`; any custom transport must enforce HTTPS and refuse downgrade redirects | `REG-090`, `REG-110`, `REG-114` |
| Oversized or unverified download | Transport byte caps; downloaded artifact checked for exact size, BLAKE3, and Ed25519 signature before atomic publish | `REG-110`, `REG-114` |
| Malicious archive (Zip Slip, symlink, bomb, bad CRC) | `extract_zip_safe` rejects absolute/drive/ADS/traversal paths, symlinks, unsupported methods, oversized/too-many entries, CRC mismatches, and bounds DEFLATE expansion | `REG-111` |

Residual limits: `latest.json` itself has no detached signature verified by this package (per-platform `signature`/`key_id`/`blake3`/`size` are validated as data; callers must verify the fetched manifest/signature with `verify_release_manifest`/`verify_release_manifest_with_keyring`); the package grants no network capability itself and relies on the CLI `curl` transport or a caller-supplied `UpdateTransport`; no revocation list, expiry, or concurrent-install lock; staging/state atomicity relies on `std.sys.Fs.rename`/`write_atomic` and the filesystem rather than fsync or power-loss guarantees; the install root is assumed owned and writable only by the local user. `REG-077`–`REG-080`, `REG-081`, `REG-082`, `REG-090`, `REG-091`, `REG-093`, `REG-110`–`REG-114`, and `scripts/test-windows.ps1` cover the library and CLI flows.

## Bundle packaging tool boundaries

`auro bundle` treats app names, display names, versions, and entry symbols as validated data and stages only the bundled ZIP's verified executable and manifest for Windows installer formats. Generated NSIS values reject ASCII controls, newlines, `"`, `$`, and `\`; NSIS paths normalize separators before escaping. WiX source applies XML escaping (`&`, `<`, `>`, `"`, `'`) and rejects control bytes, uses strict `Major.Minor.Patch` MSI numeric versions, and derives a deterministic UUIDv5-formatted `UpgradeCode` from BLAKE3. Staging directories are removed after both successful and failed NSIS/MSI/AppImage builds. External packaging tools (`appimagetool`, `makensis`, `candle.exe`/`light.exe`) are trusted builder-host dependencies invoked with fixed argument vectors (no shell); generated `.blake3` sidecars hash the resulting artifact. `REG-094`–`REG-099` lock helper escaping, gating, and Windows E2E lifecycle checks.

## GPU SDK download

`auro doctor --setup-gpu` downloads the pinned wgpu-native release over HTTPS and verifies its fixed SHA-256 before extracting with `unzip`. `auro-update` performs network access only through a caller-provided `UpdateTransport` (the CLI supplies a bounded HTTPS `curl` transport); its verification, download, and safe extraction flow is described above.

## Verification

- `blood test -k REG-039`
- `blood test -k REG-040`
- `blood test -k REG-041`
- `blood test -k REG-042`
- `blood test -k REG-043`
- `blood test -k REG-044`
- `blood test -k REG-045`
- `blood test -k REG-046`
- `blood test -k REG-047`
- `blood test -k REG-048`
- `blood test -k REG-049`
- `blood test -k REG-050`
- `blood test -k REG-051`
- `blood test -k REG-052`
- `blood test -k REG-053`
- `blood test -k REG-054`
- `blood test -k REG-055`
- `blood test -k REG-056`
- `blood test -k REG-057`
- `blood test -k REG-058`
- `blood test -k REG-059`
- `blood test -k REG-060`
- `blood test -k REG-061`
- `blood test -k REG-062`
- `blood test -k REG-063`
- `blood test -k REG-073`
- `blood test -k REG-074`
- `blood test -k REG-075`
- `blood test -k REG-076`
- `blood test -k REG-077`
- `blood test -k REG-078`
- `blood test -k REG-079`
- `blood test -k REG-080`
- `blood test -k REG-081`
- `blood test -k REG-090`
- `blood test -k REG-091`
- `blood test -k REG-092`
- `blood test -k REG-093`
- `blood test -k REG-094`
- `blood test -k REG-095`
- `blood test -k REG-096`
- `blood test -k REG-097`
- `blood test -k REG-102`
- `blood test -k REG-103`
- `blood test -k REG-104`
- `blood test -k REG-105`
- `blood test -k REG-106`
- `blood test -k REG-110`
- `blood test -k REG-111`
- `blood test -k REG-112`
- `blood test -k REG-113`
- `blood test -k REG-114`
- `scripts/test-windows.ps1` (`REG-098`, `REG-099`)
- `scripts/test-bundle.sh`
- `scripts/test-windows.ps1` (`REG-082`)
- `scripts/test-desktop-autostart.sh`
- `scripts/test-gpu-bundle.sh`
- `scripts/test-hot-reload.sh`
- `blood test -k REG-118`
- `blood test -k REG-119`
- `blood test -k REG-120`
- `blood test -k REG-121`
- `scripts/test-plugin-rpc.sh`
- `scripts/test-plugin-native.sh`
- `scripts/test-webview-docs.sh`
- `scripts/test-windows.ps1`
