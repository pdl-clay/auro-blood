# `examples/hot-ui` — View-Level Hot Reload with `pkg/ui`

Standalone Blood `0.0.28` workspace demonstrating Auro-Blood's Phase 1 architecture:

- **`shared/`**: defines `State`, `Msg`, and the composite `Session` struct (holding `State`, `ui.Scene<Msg>`, and `ui.Window`). Boxing `Session` in `std.hot.box_new<shared.Session>` ensures that **both** `State` field changes **and** `enum Msg` variant changes are ABI-guarded automatically.
- **`view/`**: compiled with `--dev --emit dylib --state-type shared.Session`. Contains the full `draw(s, mut v: ui.View<Msg>)` tree (`ui.kit.switch`, `ui.kit.button`, layout containers) and `on(mut s, move msg, mut cmds)`.
- **`hot/`**: local `auro_hot` package with the staged `GenerationTable` contract.
- **`host/`**: compiled with `--dev --export-rt`. Stages each loaded dylib handle in `GenerationTable`, commits only the exact staged token after the structural probe succeeds, never calls `dlclose` during dev (`.rodata` safety), and steps the same `ui.Scene<Msg>` + `ui.Window` across reloaded generations.

## Run (headless — works without `wgpu-native` or a display server)

```sh
cd examples/hot-ui
blood pkg lock
blood build --dev --export-rt host.main -o .auro-dev/host
blood build --dev --emit dylib --state-type shared.Session view.draw_step -o .auro-dev/libview_gen1.so
./.auro-dev/host .auro-dev/libview_gen1.so
```

## Run with live Vulkan GPU window on Linux

First [prepare the Linux GPU SDK and system headers](../../docs/reference/platform-support.md#bundle-a-linux-gpu-app).

```sh
export BLOOD_CC="$HOME/.cache/auro/wgpu-native/bin/wgpu-clang"

cd examples/hot-ui
blood build --dev --export-rt host.main -o .auro-dev/host
blood build --dev --emit dylib --state-type shared.Session view.draw_step -o .auro-dev/libview_gen1.so
./.auro-dev/host --gpu .auro-dev/libview_gen1.so .auro-dev/libview_gen1.so
```
