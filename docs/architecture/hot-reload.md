# Hot Reload Architecture (`auro-hot`)

## Goal

Edit-to-see in **< 1 s** (target **< 500 ms** for logic/style tweaks) for **both** application logic and `ui.View` layout/widgets, inside the same process, with honest fallback to a state-preserving restart when state schemas change.

## Mechanism

Auro-Blood uses Blood's native runtime-export and dynamic-library pipeline:

1. **Host executable (`--dev --export-rt`)** owns:
   - The Blood runtime symbols exported to guest dylibs.
   - The OS window and GPU surface (`ui.Window`), plus the `ui.Scene<Msg>` and app `State` stored behind generation-tagged `std.hot.box_new<T>` handles (`u64`).
   - The file watcher (`pkg/watch`) and generation table (`auro-hot`).
2. **Guest library (`--dev --emit dylib --state-type <State>`)** exports `@export` entry points (allowlisted in `ffi.symbols`) containing `draw(s, mut v: ui.View<Msg>)` and `on(mut s, move msg, mut cmds)`.
3. **Swap & ABI guard:**
   - On save, `auro dev` rebuilds only the guest `.so`/`.dylib`.
   - The guest accesses host-owned state via `std.hot.try_with_box_mut<State, R>`.
   - If the structural ABI hash of `State` matches, the new generation renders immediately on the existing `ui.Scene`.
   - If `State` changed layout/fields, `try_with_box_mut` returns `.None` (no UB, no crash). `auro-hot` classifies the outcome as `SchemaMismatch` and triggers a labelled restart (`restarted (state restored)` or `restarted (state reset: <reason>)`).

## Critical Safety Rule: Never `dlclose` Old Generations in Dev

During hands-on verification on Blood `0.0.28`, unloading an older guest `.so` via `dlclose` unmapped its `.rodata` segment, invalidating static `str` slices stored in host-owned state by that generation.

**Contract:** `auro-hot` keeps prior guest library handles mapped for the duration of a dev session (reclaiming memory only on full host restart).

## Observed Baseline (Linux x86_64 · Blood `0.0.28`)

- Logic-only warm `--dev --emit dylib` rebuild: **196–231 ms**
- Full `ui.View` warm rebuild (text/style tweak): **693 ms**
- Full `ui.View` warm rebuild (adding a new `ui.kit.switch` + card layout): **1.76 s**
