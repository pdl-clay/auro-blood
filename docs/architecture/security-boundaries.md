# Security Boundaries

Initial Phase 5 boundary review (2027-01-01), including the adjacent desktop autostart formatter, desktop path launching, CLI diagnostic output, and bundle manifest decoding. This is not a full security audit, sandbox certification, or resource-confinement guarantee; report vulnerabilities through [SECURITY.md](../../SECURITY.md). The updater (`auro-update`) is deferred pending an audited crypto/TLS foundation and has no code to audit yet.

## Hot reload and snapshots

`auro dev` builds and loads guest libraries from the application's own workspace, so local project sources are trusted. The `GenerationTable` library contract stages handles before the structural ABI probe and retains them until process exit so `.rodata` pointers stay valid; generated Linux scaffold hosts vendor `auro_hot`, commit only the exact staged token after a successful probe, never call `dlclose`, and exit 3 on ABI mismatch. Snapshot files are local developer artifacts decoded as JSON with an explicit schema version, and malformed or incompatible data falls back to the labelled reset path. There is no remote input or privilege boundary in this path.

**2027-01-01 finding fixed:** `GenerationTable.commit_active` only checked that a handle existed in the retained set, so forged generation/handle combinations or replayed stale tokens could select an older generation. It now requires the exact staged generation/handle pair and rejects generations at or below the active generation; `REG-040` locks the library invariant. The generated Linux `auro dev` scaffold host now vendors `auro_hot` and wires this staged-token guard into its load/probe/commit path; `REG-050` and `scripts/test-hot-reload.sh` lock the scaffold wiring and runtime behavior.

## Untrusted plugin RPC

`auro-plugin` launches an explicit absolute plugin path under `/usr/bin/bwrap` with private namespaces (`--unshare-all --unshare-user --disable-userns`), `--cap-drop ALL`, `--new-session`, `--die-with-parent`, `--clearenv`, and `--chdir /`. Only `/plugin` and the trusted system runtime directories are bind-mounted read-only; failures to create the sandbox fail closed without running the plugin. The host fences descriptors `>= 3` as close-on-exec before spawning, clears the environment, and exposes only stdio pipes. The session is bounded to 2 seconds, 8 requests, 8 KiB frames, and a 512-byte input line. Versioned JSON RPC grants only `log.input`; every other method returns `permission_denied` without calling a host service. A successful result requires one printable text value, no trailing data, and clean exit code 0.

**2027-01-01 finding fixed:** result validation rejected C0/C1 controls and bidi controls but accepted Unicode line and paragraph separators (`U+2028`, `U+2029`), which could forge output lines. `printable` now rejects both; `REG-039` and the `line_sep` case in `scripts/test-plugin-rpc.sh` lock the behavior.

Limits: this is a Linux reference integration, not a full sandbox security audit and not hard CPU, memory, or process-count confinement.

## Trusted native plugins

`auro-plugin-native` loads an explicit absolute `cdylib` path with `dlopen(RTLD_NOW | RTLD_LOCAL)`, checks the export owner through the library's link map, requires `auro_plugin_abi_version == 1` before calling `auro_plugin_format_v1`, and validates the returned byte count and UTF-8 in the host. Native code is trusted: constructors can run during `dlopen` before ABI validation, the library runs with the host's privileges, and it is never unloaded during the process. Use the isolated RPC host for untrusted extensions.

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

## GPU SDK download and updater

`auro doctor --setup-gpu` downloads the pinned wgpu-native release over HTTPS and verifies its fixed SHA-256 before extracting with `unzip`. The signed updater and atomic rollback remain deferred; no update verification or rollback code exists yet.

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
- `scripts/test-bundle.sh`
- `scripts/test-desktop-autostart.sh`
- `scripts/test-gpu-bundle.sh`
- `scripts/test-hot-reload.sh`
- `scripts/test-plugin-rpc.sh`
- `scripts/test-plugin-native.sh`
- `scripts/test-webview-docs.sh`
- `scripts/test-windows.ps1`
