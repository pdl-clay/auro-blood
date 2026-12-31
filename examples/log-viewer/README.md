# `examples/log-viewer` — Phase 2 Two-Window Reference App

Demonstrates a two-window desktop application (**Main Log Viewer** + **Settings Window**) combining:

- `auro_core`: validated `AppConfig` JSON persistence (`decode_config`)
- `auro_desktop`: capability-scoped `DesktopHost` (`open_file`, `notify`), XDG autostart (`enable_linux_autostart` / `disable_linux_autostart`), and deterministic `DesktopHost.Memory` testing
- `pkg/ui`: two independent `ui.Scene<Msg>` views (`draw_main` + `draw_settings`) with `ui.kit.button` and `ui.kit.switch`

## Check & Test (headless)

```sh
cd examples/log-viewer
blood pkg lock
blood check
blood test
blood run
```
