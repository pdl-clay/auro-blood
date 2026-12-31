#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

verify_archive() {
    local archive=$1
    local dest="$WORK/relocated bundle"
    mkdir -p "$dest" "$WORK/home"
    mkdir -m 700 "$WORK/runtime"
    tar -xzf "$archive" -C "$dest"
    local app="$dest/gpu-smoke.AppDir"
    test -x "$app/AppRun"
    test -s "$app/usr/lib/libwgpu_native.so"

    xvfb-run -a -s '-screen 0 640x480x24 -nolisten tcp' bash -euc '
        env -i PATH=/usr/bin:/bin HOME="$2/home" XDG_RUNTIME_DIR="$2/runtime" \
            DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" "$1/AppRun" >"$2/window.log" 2>&1 &
        pid=$!
        trap '\''kill "$pid" 2>/dev/null || :; wait "$pid" 2>/dev/null || : '\'' EXIT
        if ! timeout 15s xdotool search --sync --onlyvisible --name "^Auro GPU bundle smoke$"; then
            cat "$2/window.log" >&2
            exit 1
        fi
        grep -Fm1 -- " $1/usr/lib/libwgpu_native.so" "/proc/$pid/maps"
    ' bash "$app" "$WORK"
    echo 'PASS: REG-026 relocated AppRun opened a window and loaded the bundled wgpu library'
}

# Run only the target-side check, without a compiler or system wgpu-native.
if [[ $# == 1 ]]; then
    verify_archive "$1"
    exit
fi
if [[ $# != 0 ]]; then
    echo "Usage: $0 [gpu-smoke-archive.tar.gz]" >&2
    exit 2
fi

export PATH="$HOME/.blood/bin:$PATH"
cd "$ROOT"

mkdir -p "$WORK/plain"
cat > "$WORK/plain/package.blood" <<'EOF'
Package { name: "plain", entry: "plain.main" }
EOF
cat > "$WORK/plain/main.blood" <<'EOF'
namespace plain
pub fn main() -> u8 { 0u8 }
EOF
if ERROR=$(blood run auro_cli.main -- bundle "$WORK/plain" \
    --entry plain.main --name plain --out "$WORK/plain-output" --wgpu 2>&1); then
    echo 'REG-026: a binary without a renderer must not produce a GPU archive' >&2
    exit 1
fi
printf '%s\n' "$ERROR" | grep -F 'binary does not link libwgpu_native.so'
test ! -e "$WORK/plain-output/plain.AppDir"

# Reuse the pinned UI dependencies of the hot-window example without its dylib host.
mkdir -p "$WORK/project/app"
cp "$ROOT/examples/hot-ui/package.lock" "$WORK/project/package.lock"
cat > "$WORK/project/workspace.blood" <<'EOF'
Workspace { toolchain: "0.0.28", members: ["app"] }
EOF
cat > "$WORK/project/app/package.blood" <<'EOF'
Package {
    name: "gpu_smoke"
    entry: "gpu_smoke.main"
    deps: [Dep { name: "ui", source: .Blood, allow_ffi: true, allow_callbacks: ["blood_ui_live_relayout_cb"] }]
    caps: []
}
EOF
cat > "$WORK/project/app/main.blood" <<'EOF'
namespace gpu_smoke

pub fn main() -> u8 {
    provide { ui.WindowHost } {
        let win = ui.Window.open(360.0, 240.0, "Auro GPU bundle smoke", .Dark, .Standard)
        if !win.is_open() { return 2u8 }
        let scene = ui.Scene.open<bool>(128, 360.0, 240.0)
        let state = 0u8
        win.run_with(
            mut scene, mut state, 4,
            |state, mut v| {
                let _ = state
                v.text("title", "Auro-Blood GPU bundle", ui.StyleId.none())
            },
            |mut state, move msg, move cmds| {
                let _ = state
                let _ = msg
                cmds
            },
        )
        win.close()
        0u8
    }
}
EOF
(cd "$WORK/project" && blood pkg fetch)
out=${AURO_GPU_TEST_OUT:-"$WORK/out"}
BLOOD_CPU=generic blood run auro_cli.main -- bundle "$WORK/project" \
    --entry gpu_smoke.main --name gpu-smoke --out "$out" --wgpu
archives=("$out/"gpu-smoke-*.tar.gz)
test "${#archives[@]}" -eq 1
test -s "${archives[0]}.blake3"
verify_archive "${archives[0]}"
