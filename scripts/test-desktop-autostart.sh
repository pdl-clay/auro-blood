#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"

command -v blood >/dev/null 2>&1 || { echo 'blood toolchain not found in PATH' >&2; exit 1; }
command -v desktop-file-validate >/dev/null 2>&1 || { echo 'desktop-file-validate is required' >&2; exit 1; }
python3 - <<'PY'
import gi
gi.require_version("Gio", "2.0")
from gi.repository import Gio
assert Gio.DesktopAppInfo is not None
PY

work=$(mktemp -d /tmp/auro-autostart.XXXXXX)
trap 'rm -rf "$work"' EXIT

cp -R packages/auro-desktop "$work/auro_desktop"
mkdir -p "$work/app"
cat > "$work/workspace.blood" <<'EOF'
Workspace {
    toolchain: "0.0.28"
    members: ["auro_desktop", "app"]
}
EOF
cat > "$work/app/package.blood" <<'EOF'
Package {
    name: "app"
    version: "0.1.0"
    entry: "app.main"
    deps: [Dep { name: "auro_desktop", caps: [.Fs, .Process] }]
    caps: [.Env, .Fs, .Process, .Stdio]
}
EOF
cat > "$work/app/main.blood" <<'EOF'
namespace app

pub fn main() -> u8 needs { std.sys.Env, std.sys.Stdio } {
    let args = std.os.args()
    if args.len() != 1u64 { return 2u8 }
    let text = match auro_desktop.format_linux_desktop_entry(auro_desktop.AutostartEntry {
        app_id: "com.example.demo"
        name: "Auro Demo"
        exec_path: args[0].clone()
    }) {
        .Ok(value) => value
        .Err(_) => return 1u8
    }
    std.sys.Stdio.write_out(text) catch { std.sys.IoError { .. } => return 1u8 }
    0u8
}
EOF

(cd "$work" && blood build app.main -o "$work/gen")
if "$work/gen" "$work/bad%path" >/dev/null 2>&1; then
    echo 'Expected an executable path containing % to be rejected' >&2
    exit 1
fi

exe="$work/My App \"q\" \$d \\b \`t\`/run"
mkdir -p "$(dirname "$exe")"
marker="$work/marker.txt"
cat > "$exe" <<EOF
#!/bin/sh
printf '%s' "\$0" > "$marker"
EOF
chmod +x "$exe"
"$work/gen" "$exe" > "$work/entry.desktop"
desktop-file-validate "$work/entry.desktop"
python3 - "$work/entry.desktop" "$exe" "$marker" <<'PY'
import sys
import time

import gi

gi.require_version("Gio", "2.0")
from gi.repository import Gio

entry, expected, marker = sys.argv[1:]
info = Gio.DesktopAppInfo.new_from_filename(entry)
assert info is not None
assert info.get_name() == "Auro Demo"
info.launch([], None)
for _ in range(200):
    try:
        actual = open(marker, encoding="utf-8").read()
        break
    except FileNotFoundError:
        time.sleep(0.01)
else:
    raise AssertionError("autostart entry did not launch the executable")
assert actual == expected, (actual, expected)
print("Autostart desktop entry: validator and GLib launch parsed the escaped path")
PY
