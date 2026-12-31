# `examples/hot-ui` — View-Level Hot Reload with `pkg/ui`

Standalone Blood `0.0.28` workspace demonstrating Auro-Blood's Phase 1 architecture:

- **`shared/`**: defines `State`, `Msg`, and the composite `Session` struct (holding both `State` and `ui.Scene<Msg>`). Boxing `Session` in `std.hot.box_new<shared.Session>` ensures that **both** `State` field changes **and** `enum Msg` variant changes are ABI-guarded automatically.
- **`view/`**: compiled with `--dev --emit dylib --state-type shared.Session`. Contains the full `draw(s, mut v: ui.View<Msg>)` tree (`ui.kit.switch`, `ui.kit.button`, layout containers) and `on(mut s, move msg, mut cmds)`.
- **`host/`**: compiled with `--dev --export-rt`. Retains all loaded dylib handles (never calls `dlclose` during dev for `.rodata` safety) and steps the same `ui.Scene<Msg>` across reloaded generations.

## Run (headless — works without `wgpu-native` or a display server)

```sh
cd examples/hot-ui
blood pkg lock
blood build --dev --export-rt host.main -o .auro-dev/host
blood build --dev --emit dylib --state-type shared.Session view.draw_step -o .auro-dev/libview_gen1.so
./.auro-dev/host .auro-dev/libview_gen1.so
```

To test live view hot reload: edit `view/lib.blood` (change text, layout, or add a widget), rebuild `.auro-dev/libview_gen2.so`, and run `./.auro-dev/host .auro-dev/libview_gen1.so .auro-dev/libview_gen2.so`.
