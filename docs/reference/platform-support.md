# Platform Support Matrix

Auro-Blood tracks upstream Blood (`0.0.28`) and `pkg/ui` honestly from day one.

| Platform | Compiler & Runtime | GPU Renderer (`pkg/ui`) | Hot Reload (`--emit dylib`) | Desktop Services (`ui.desktop` / `auro-desktop`) |
|---|---|---|---|---|
| **Linux x86_64** (Wayland / X11) | Supported (CI, Clang 16+) | Vulkan via `wgpu-native v29` + FreeType/HarfBuzz (requires Clang 19+; no a11y / Wayland IME yet) | **Verified** (~200 ms logic / ~693 ms UI tweak) | Upstream stub (`Unsupported`); Linux XDG Portals planned in Phase 2 |
| **macOS arm64** (15.0+) | Supported (upstream CI) | Metal + CoreText (most mature upstream; Xcode CLT 16.3+) | Supported (`--export-rt` + Mach-O dylib) | File dialogs, notifications, dock badge, Keychain via upstream `ui.desktop` |
| **Windows x86_64** | **Experimental** (`0.x`) | Direct3D 12 + DirectWrite (experimental) | Experimental (recent COFF `dllexport` fixes) | Partial (file dialogs/links; no notifications or keychain yet) |

## Linux Prerequisites

- **Pure Blood workspace (Phase 0, headless tests):** glibc 2.27+, Clang 16+.
- **Native GPU windows (`pkg/ui`, Phase 1+):**
  - Clang 19+
  - Vulkan driver
  - `wgpu-native` v29 (automated via `auro doctor` in Phase 1)
  - Dev headers: `wayland-client`, `xcb`, `xkbcommon`, `freetype2`, `harfbuzz`, `fontconfig`
