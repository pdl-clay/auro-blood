# Hot Reload Architecture (`auro-hot`)

## Goal

Edit-to-see in **< 1 s** (target **< 500 ms** for logic/style tweaks) for **both** application logic and `ui.View` layout/widgets, inside the same process, with honest fallback to a state-preserving restart when state or message schemas change.

## Mechanism

Auro-Blood uses Blood's native runtime-export and dynamic-library pipeline:

1. **Host executable (`--dev --export-rt`)** owns:
   - The Blood runtime symbols exported to guest dylibs.
   - The OS window and GPU surface (`ui.Window`), plus the hot-reloadable session state stored behind generation-tagged `std.hot.box_new<T>` handles (`u64`).
   - Loaded guest library handles, retained for the lifetime of the process. The `auro dev` CLI runs the file watcher (`pkg/watch`) and launches the host; the reusable `auro_hot.GenerationTable` provides the staged promotion contract for hosts that embed it.
2. **Guest library (`--dev --emit dylib --state-type <Session>`)** exports `@export` entry points (allowlisted in `ffi.symbols`) containing `draw(s, mut v: ui.View<Msg>)` and `on(mut s, move msg, mut cmds)`.
3. **Composite `State` + `Msg` ABI Guard:**
   - Adding a button, switch, or shortcut in UI code frequently adds or modifies a variant of `enum Msg` even when `struct State` did not change.
   - Because `ui.Scene<Msg>` stores `Msg` payloads inside widget interaction tables, guarding only `State` is insufficient.
   - In Phase 1, the host boxes a composite session carrier covering **both** `State` and `ui.Scene<Msg>` (or keeps `ui.Scene<Msg>` guest-managed over a `Msg`-erased `ui.Window` handle) so any layout change in `State` **or** `Msg` fails the `std.hot.try_with_box_mut` structural ABI check cleanly.
4. **Two-Phase Swap (`stage_load` → ABI probe → `commit_active`):**
   - The reusable `auro_hot.GenerationTable` library contract stages a newly opened handle without replacing `active_handle`, then commits only the exact staged generation/handle token after the structural probe succeeds; `REG-005`, `REG-006`, and `REG-040` verify that library contract.
   - The generated `auro dev` scaffold host currently keeps its own retained `Vec<u64>` and invokes each guest entry directly. It never calls `dlclose`, persists `.auro-dev/snapshot.json` and exits 3 on ABI mismatch, and does not yet route writes through `GenerationTable`'s token-guarded commit path.
   - On a probe failure, `classify_probe` returns `ReloadOutcome.AbiMismatch`; the active state stays intact and the scaffold host saves a snapshot and exits 3 so the CLI performs a clean host restart with snapshot restoration.
5. **In-Memory `AbiMismatch` vs Persisted `SnapshotRestoreOutcome`:**
   - `ReloadOutcome.AbiMismatch` (detected by `std.hot`'s structural hash) is decoupled from `auro_core.SnapshotRestoreOutcome` (`Restored`, `ResetVersionChanged`, `ResetDecodeError`).
   - On restart, the new host attempts actual snapshot deserialization (`std.Json` / `bind.Pack`) and labels the outcome honestly (`restarted (state restored)` or `restarted (state reset: ...)`), never relying solely on a manually bumped `u32`.

## Critical Safety Rule: Never `dlclose` Old Generations in Dev

During hands-on verification on Blood `0.0.28`, unloading an older guest `.so` via `dlclose` unmapped its `.rodata` segment, invalidating static `str` slices stored in host-owned state by that generation.

**Contract:** `auro_hot.GenerationTable` keeps all staged guest library handles mapped for the duration of a dev session (reclaiming memory only on full host restart). The active generation only advances; forged, mismatched, replayed, or regressing staging tokens are rejected.

## Observed Baseline (Linux x86_64 · Blood `0.0.28`)

- Logic-only warm `--dev --emit dylib` rebuild: **196–231 ms**
- Full `ui.View` warm rebuild (text/style tweak): **693 ms**
- Full `ui.View` warm rebuild (adding a new `ui.kit.switch` + card layout): **1.76 s**
- Tier-2 `scripts/test-hot-reload.sh` enforces the 1000 ms first-run `auro dev` cycle budget (`dev_reload_ms`, guest dylib build plus host start) from `scripts/perf-budgets.json`; in-process watch swaps are not part of this measurement.
