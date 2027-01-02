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
        sleep 1
        awk "/^Pss:/ { print \$2; exit }" "/proc/$pid/smaps_rollup" > "$2/idle-pss-kb"
        test -s "$2/idle-pss-kb"
    ' bash "$app" "$WORK"
    echo "Idle PSS: $(cat "$WORK/idle-pss-kb") kB"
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

missing=0
for tool in blood xvfb-run xauth xdotool; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "error: missing prerequisite '$tool'; install it before running scripts/test-gpu-bundle.sh" >&2
        missing=1
    fi
done
wgpu_headers_ready=0
for header_dir in /usr/local/include/webgpu /usr/include/webgpu; do
    if [[ -f "$header_dir/webgpu.h" && -s "$header_dir/webgpu.h" && -f "$header_dir/wgpu.h" && -s "$header_dir/wgpu.h" ]]; then
        wgpu_headers_ready=1
    fi
done
if [[ "$wgpu_headers_ready" -eq 0 ]]; then
    echo "error: wgpu-native system headers missing; install webgpu.h and wgpu.h into /usr/local/include/webgpu (or /usr/include/webgpu). Run 'blood run auro_cli.main -- doctor' for details." >&2
    missing=1
fi
if [[ "$missing" -ne 0 ]]; then
    exit 1
fi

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
if ! grep -Fq 'binary does not link libwgpu_native.so' <<<"$ERROR"; then
    printf 'REG-026: unexpected --wgpu bundle error:\n%s\n' "$ERROR" >&2
    exit 1
fi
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
mkdir -p "$WORK/fakebin"
cat > "$WORK/fakebin/readelf" <<'SH'
#!/bin/sh
printf '\033[31mfake readelf failed\n' >&2
exit 1
SH
chmod +x "$WORK/fakebin/readelf"
set +e
PATH="$WORK/fakebin:$PATH" BLOOD_CPU=generic blood run auro_cli.main -- bundle "$WORK/project" \
    --entry gpu_smoke.main --name gpu-inspect --out "$WORK/inspect-out" --wgpu \
    >"$WORK/inspect.out" 2>"$WORK/inspect.err"
INSPECT_RC=$?
set -e
[ "$INSPECT_RC" -ne 0 ] || { echo 'Expected fake readelf failure' >&2; exit 1; }
grep -q 'could not inspect the GPU binary' "$WORK/inspect.err"
grep -qF '\u001b' "$WORK/inspect.err"
if grep -q $'\033' "$WORK/inspect.err"; then
    echo 'Bundle inspect diagnostics leaked a raw ESC byte' >&2
    exit 1
fi
test ! -e "$WORK/inspect-out/.auro-bundle-stage"
out=${AURO_GPU_TEST_OUT:-"$WORK/out"}
BLOOD_CPU=generic blood run auro_cli.main -- bundle "$WORK/project" \
    --entry gpu_smoke.main --name gpu-smoke --out "$out" --wgpu
archives=("$out/"gpu-smoke-*.tar.gz)
test "${#archives[@]}" -eq 1
test -s "${archives[0]}.blake3"
verify_archive "${archives[0]}"
python3 "$ROOT/scripts/check-perf.py" idle_pss_kb "$(cat "$WORK/idle-pss-kb")"

# Two GPU Debian packages must not own the same renderer path.
DEB_A_OUT="$WORK/deb-a"
DEB_B_OUT="$WORK/deb-b"
(
    umask 077
    BLOOD_CPU=generic blood run auro_cli.main -- bundle "$WORK/project" \
        --entry gpu_smoke.main --name gpu-smoke --out "$DEB_A_OUT" --wgpu --deb
)
(
    umask 077
    BLOOD_CPU=generic blood run auro_cli.main -- bundle "$WORK/project" \
        --entry gpu_smoke.main --name gpu-other --out "$DEB_B_OUT" --wgpu --deb
)
deb_a=("$DEB_A_OUT"/gpu-smoke_*_amd64.deb)
deb_b=("$DEB_B_OUT"/gpu-other_*_amd64.deb)
test "${#deb_a[@]}" -eq 1
test "${#deb_b[@]}" -eq 1
python3 - "${deb_a[0]}" "${deb_b[0]}" <<'PY'
import io
import sys
import tarfile


def read_members(path):
    data = open(path, "rb").read()
    assert data.startswith(b"!<arch>\n")
    off = 8
    members = {}
    while off < len(data):
        header = data[off:off + 60]
        assert len(header) == 60 and header[58:60] == b"`\n", header
        name = header[:16].decode("ascii").strip().rstrip("/")
        size = int(header[48:58].decode("ascii").strip())
        body = data[off + 60:off + 60 + size]
        members[name] = body
        off += 60 + size + (size & 1)
    assert off == len(data)
    return members


for path, app in zip(sys.argv[1:], ["gpu-smoke", "gpu-other"]):
    members = read_members(path)
    for archive_name in ("control.tar.gz", "data.tar.gz"):
        archive = tarfile.open(fileobj=io.BytesIO(members[archive_name]), mode="r:gz")
        for member in archive.getmembers():
            if member.isdir():
                assert member.mode & 0o777 == 0o755, (archive_name, member.name, oct(member.mode))
    data_tar = tarfile.open(fileobj=io.BytesIO(members["data.tar.gz"]), mode="r:gz")
    files = {}
    for member in data_tar.getmembers():
        if not member.isfile():
            continue
        name = member.name.lstrip("./")
        files[name] = (member, data_tar.extractfile(member).read())
    payload = f"usr/lib/{app}/bin/{app}"
    library = f"usr/lib/{app}/lib/libwgpu_native.so"
    launcher = f"usr/bin/{app}"
    assert payload in files, files.keys()
    assert library in files, files.keys()
    assert launcher in files, files.keys()
    assert "usr/lib/libwgpu_native.so" not in files
    assert files[launcher][0].mode & 0o111
    assert files[payload][0].mode & 0o111
    assert files[library][0].mode & 0o111 == 0
    text = files[launcher][1].decode("utf-8")
    assert f"exec /usr/lib/{app}/bin/{app} \"$@\"" in text, text
    print(f"GPU Debian layout OK: {app} -> {payload}, {library}")
PY
