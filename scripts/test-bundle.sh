#!/usr/bin/env bash
set -euo pipefail

# REG-023: Tier-2 E2E relocatable Linux bundle verification.
# Verifies that `auro bundle`:
#   1. Builds a release binary with an embedded `$ORIGIN/../lib` RUNPATH/RPATH.
#   2. Produces `<app>.AppDir`, `AppRun`, `<app>.desktop`, `bundle-manifest.json`,
#      `<app>-<ver>-linux-x86_64.tar.gz`, and `<archive>.blake3`.
#   3. Runs cleanly after extracting the `.tar.gz` into a fresh directory with
#      a minimal PATH (without Blood or BLOOD_CC in the environment).

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PATH="$HOME/.blood/bin:$PATH"

WORK_DIR="$(mktemp -d /tmp/auro-bundle-e2e.XXXXXX)"
trap 'rm -rf "$WORK_DIR"' EXIT

OUT_DIR="$WORK_DIR/dist"
EXTRACT_DIR="$WORK_DIR/clean-host"
mkdir -p "$OUT_DIR" "$EXTRACT_DIR"

echo "=== 1. Bundle examples/log-viewer via auro_cli ==="
(
    cd "$ROOT"
    blood run auro_cli.main -- bundle . \
        --entry log_viewer.main \
        --name log-viewer \
        --out "$OUT_DIR"
)

APPDIR="$OUT_DIR/log-viewer.AppDir"
BIN="$APPDIR/usr/bin/log-viewer"
ARCHIVE="$OUT_DIR/log-viewer-0.1.0-alpha.0-linux-x86_64.tar.gz"
CHECKSUM="$ARCHIVE.blake3"

test -x "$APPDIR/AppRun"
test -x "$BIN"
test -f "$APPDIR/log-viewer.desktop"
test -f "$APPDIR/bundle-manifest.json"
test -f "$ARCHIVE"
test -f "$CHECKSUM"
test ! -e "$OUT_DIR/.auro-bundle-stage"
PAYLOAD_BYTES=$(find "$APPDIR" -type f -printf '%s\n' | awk '{sum += $1} END {print sum}')
python3 "$ROOT/scripts/check-perf.py" binary_payload_bytes "$PAYLOAD_BYTES"

echo "=== 2. Verify ELF RUNPATH/RPATH contains \$ORIGIN/../lib ==="
RPATH_OUT="$(readelf -d "$BIN" | grep -E 'RUNPATH|RPATH' || true)"
echo "$RPATH_OUT"
echo "$RPATH_OUT" | grep -F '$ORIGIN/../lib'

echo "=== 3. Verify BLAKE3 sidecar format ==="
cat "$CHECKSUM"
grep -Eq '^[0-9a-f]{64}  log-viewer-0\.1\.0-alpha\.0-linux-x86_64\.tar\.gz$' "$CHECKSUM"

echo "=== 4. Extract archive into clean directory and run without Blood in PATH ==="
tar -xzf "$ARCHIVE" -C "$EXTRACT_DIR"
START_NS=$(date +%s%N)
OUT="$(env -i PATH=/usr/bin:/bin "$EXTRACT_DIR/log-viewer.AppDir/AppRun")"
END_NS=$(date +%s%N)
COLD_MS=$(( (END_NS - START_NS) / 1000000 ))
echo "$OUT"
echo "$OUT" | grep -F 'log-viewer:'
python3 "$ROOT/scripts/check-perf.py" cold_start_ms "$COLD_MS"

echo "=== 5. A failed build exposes Blood's entry diagnostic ==="
if ERROR="$(cd "$ROOT" && blood run auro_cli.main -- bundle . \
    --entry missing_bundle_entry.main --out "$WORK_DIR/bad-output" 2>&1)"; then
    echo "Expected the invalid entry to fail" >&2
    exit 1
fi
printf '%s\n' "$ERROR" | grep -F 'missing_bundle_entry.main'
test ! -e "$WORK_DIR/bad-output/auro-app.AppDir"
test ! -e "$WORK_DIR/bad-output/.auro-bundle-stage"

echo "=== 5b. Bundle compiler diagnostics escape control bytes ==="
mkdir -p "$WORK_DIR/diag"
cat > "$WORK_DIR/diag/package.blood" <<'EOF'
Package { name: "diag", entry: "diag.main" }
EOF
printf 'namespace diag\n\npub fn main() -> u8 {\n    let x = "\033[31mbad\n}\n' > "$WORK_DIR/diag/main.blood"
set +e
(cd "$ROOT" && blood run auro_cli.main -- bundle "$WORK_DIR/diag" \
    --entry diag.main --name diag --out "$WORK_DIR/diag-out") \
    >"$WORK_DIR/diag.out" 2>"$WORK_DIR/diag.err"
DIAG_RC=$?
set -e
[ "$DIAG_RC" -ne 0 ] || { echo "Expected the invalid source bundle to fail" >&2; exit 1; }
test ! -e "$WORK_DIR/diag-out/.auro-bundle-stage"
grep -q 'bundle failed (release build failed)' "$WORK_DIR/diag.err"
grep -qF '\u001b' "$WORK_DIR/diag.err"
if grep -q $'\033' "$WORK_DIR/diag.err"; then
    echo 'Bundle compiler diagnostics leaked a raw ESC byte' >&2
    exit 1
fi

echo "=== 6. Use the app version for the archive, checksum and manifest ==="
APP_VERSION="2.4.1-rc.1+build.7"
(
    cd "$ROOT"
    blood run auro_cli.main -- bundle . \
        --entry log_viewer.main --name log-viewer \
        --app-version "$APP_VERSION" --out "$WORK_DIR/versioned"
)
VERSIONED_ARCHIVE="$WORK_DIR/versioned/log-viewer-$APP_VERSION-linux-x86_64.tar.gz"
test -f "$VERSIONED_ARCHIVE"
test "$(cut -d ' ' -f 3- "$VERSIONED_ARCHIVE.blake3")" = "${VERSIONED_ARCHIVE##*/}"
tar -xOf "$VERSIONED_ARCHIVE" log-viewer.AppDir/bundle-manifest.json |
    python3 -c 'import json, sys; assert json.load(sys.stdin)["version"] == sys.argv[1]' "$APP_VERSION"

echo "=== 7. Reject an unsafe app version before creating output ==="
if ERROR="$(cd "$ROOT" && blood run auro_cli.main -- bundle . \
    --entry log_viewer.main --app-version '../escape' --out "$WORK_DIR/invalid-version" 2>&1)"; then
    echo "Expected the invalid app version to fail" >&2
    exit 1
fi
printf '%s\n' "$ERROR" | grep -F 'invalid version'
test ! -e "$WORK_DIR/invalid-version"

echo "=== 8. Build Debian, RPM, and Arch packages with --deb --rpm --arch-pkg ==="
DEB_OUT="$WORK_DIR/deb"
(
    umask 077
    cd "$ROOT"
    blood run auro_cli.main -- bundle . \
        --entry log_viewer.main --name log-viewer \
        --app-version "$APP_VERSION" --deb --rpm --arch-pkg --out "$DEB_OUT"
)
DEB="$DEB_OUT/log-viewer_${APP_VERSION}_amd64.deb"
test -f "$DEB"
test -f "$DEB.blake3"
if find "$DEB_OUT" -maxdepth 1 -name '.auro-deb-stage-*' | grep -q .; then
    echo 'Debian staging directory was not cleaned up' >&2
    exit 1
fi
python3 - "$DEB" "$WORK_DIR/deb-run" "$APP_VERSION" <<'PY'
import io
import os
import re
import subprocess
import sys
import tarfile

deb_path, run_dir, version = sys.argv[1:]
sidecar = open(deb_path + ".blake3", encoding="utf-8").read()
match = re.fullmatch(r"([0-9a-f]{64})  " + re.escape(os.path.basename(deb_path)) + r"\n", sidecar)
assert match, sidecar
data = open(deb_path, "rb").read()
assert data.startswith(b"!<arch>\n")
off = 8
members = {}
order = []
while off < len(data):
    header = data[off:off + 60]
    assert len(header) == 60 and header[58:60] == b"`\n", header
    name = header[:16].decode("ascii").strip()
    assert name.endswith("/")
    size = int(header[48:58].decode("ascii").strip())
    body = data[off + 60:off + 60 + size]
    assert len(body) == size
    members[name[:-1]] = body
    order.append(name[:-1])
    off += 60 + size + (size & 1)
assert off == len(data)
assert order == ["debian-binary", "control.tar.gz", "data.tar.gz"], order
assert members["debian-binary"] == b"2.0\n"

control_tar = tarfile.open(fileobj=io.BytesIO(members["control.tar.gz"]), mode="r:gz")
data_tar = tarfile.open(fileobj=io.BytesIO(members["data.tar.gz"]), mode="r:gz")
for archive in (control_tar, data_tar):
    for member in archive.getmembers():
        if member.isdir():
            assert member.mode & 0o777 == 0o755, (member.name, oct(member.mode))
control_names = control_tar.getnames()
control_member = next(n for n in control_names if n.lstrip("./") == "control")
control = control_tar.extractfile(control_member).read().decode("utf-8")
assert "Package: log-viewer\n" in control, control
assert f"Version: {version}\n" in control, control
assert "Section: utils\n" in control, control
assert "Priority: optional\n" in control, control
assert "Architecture: amd64\n" in control, control
assert "Maintainer: Auro-Blood <noreply@auro.bloodpkgs.org>\n" in control, control
assert "Description: log-viewer\n" in control, control
assert re.search(r"^Installed-Size: [1-9][0-9]*$", control, re.M), control

binary_name = next(n for n in data_tar.getnames() if n.lstrip("./") == "usr/bin/log-viewer")
desktop_name = next(n for n in data_tar.getnames() if n.lstrip("./") == "usr/share/applications/log-viewer.desktop")
assert data_tar.getmember(binary_name).mode & 0o111
assert data_tar.getmember(desktop_name).mode & 0o111 == 0
desktop = data_tar.extractfile(desktop_name).read().decode("utf-8")
assert "Exec=log-viewer" in desktop, desktop
binary = data_tar.extractfile(binary_name).read()
target = os.path.join(run_dir, "usr", "bin", "log-viewer")
os.makedirs(os.path.dirname(target), exist_ok=True)
with open(target, "wb") as f:
    f.write(binary)
os.chmod(target, 0o755)
output = subprocess.check_output([target], env={"PATH": "/usr/bin:/bin"}, text=True)
assert "log-viewer:" in output, output
PY
if command -v dpkg-deb >/dev/null 2>&1; then
    dpkg-deb --info "$DEB" > "$WORK_DIR/deb-info.txt"
    grep -F 'Package: log-viewer' "$WORK_DIR/deb-info.txt"
    grep -F "Version: $APP_VERSION" "$WORK_DIR/deb-info.txt"
    dpkg-deb --contents "$DEB" > "$WORK_DIR/deb-contents.txt"
    grep -F 'usr/bin/log-viewer' "$WORK_DIR/deb-contents.txt"
    grep -F 'usr/share/applications/log-viewer.desktop' "$WORK_DIR/deb-contents.txt"
else
    echo 'note: dpkg-deb is not installed; skipped distro parser check'
fi

RPM_VERSION="$(printf '%s' "$APP_VERSION" | sed 's/-/~/g')"
ARCH_VERSION="$(printf '%s' "$APP_VERSION" | sed 's/[-~]/_/g; s/+/./g')"
RPM="$DEB_OUT/log-viewer-${RPM_VERSION}-1.x86_64.rpm"
PKG="$DEB_OUT/log-viewer-${ARCH_VERSION}-1-x86_64.pkg.tar.zst"
test -f "$RPM"
test -f "$RPM.blake3"
test "$(cut -d ' ' -f 3- "$RPM.blake3")" = "${RPM##*/}"
test -f "$PKG"
test -f "$PKG.blake3"
test "$(cut -d ' ' -f 3- "$PKG.blake3")" = "${PKG##*/}"

echo "=== 8b. Verify pure-Blood RPM v4 package ==="
RPM_FILE="$(file "$RPM")"
echo "$RPM_FILE"
printf '%s\n' "$RPM_FILE" | grep -F 'RPM'
bsdtar -tf "$RPM" | tee "$WORK_DIR/rpm-list.txt"
grep -F 'usr/bin/log-viewer' "$WORK_DIR/rpm-list.txt"
grep -F 'usr/share/applications/log-viewer.desktop' "$WORK_DIR/rpm-list.txt"
7z t "$RPM" >/dev/null
RPM_EXTRACT="$WORK_DIR/rpm-extract"
mkdir -p "$RPM_EXTRACT"
bsdtar -xf "$RPM" -C "$RPM_EXTRACT"
test -x "$RPM_EXTRACT/usr/bin/log-viewer"
RPM_RUN="$(env -i PATH=/usr/bin:/bin "$RPM_EXTRACT/usr/bin/log-viewer")"
echo "$RPM_RUN"
printf '%s\n' "$RPM_RUN" | grep -F 'log-viewer:'

echo "=== 8c. Verify pure-Blood Arch .pkg.tar.zst package ==="
PKG_INFO="$(pacman -Qip "$PKG")"
printf '%s\n' "$PKG_INFO"
printf '%s\n' "$PKG_INFO" | grep -Eq '^Name[[:space:]]*: log-viewer$'
printf '%s\n' "$PKG_INFO" | grep -F "${ARCH_VERSION}-1"
bsdtar -tf "$PKG" | tee "$WORK_DIR/arch-list.txt"
grep -F '.PKGINFO' "$WORK_DIR/arch-list.txt"
grep -F 'usr/bin/log-viewer' "$WORK_DIR/arch-list.txt"
ARCH_EXTRACT="$WORK_DIR/arch-extract"
mkdir -p "$ARCH_EXTRACT"
bsdtar -xf "$PKG" -C "$ARCH_EXTRACT"
test -f "$ARCH_EXTRACT/.PKGINFO"
grep -F "pkgname = log-viewer" "$ARCH_EXTRACT/.PKGINFO"
grep -F "pkgver = ${ARCH_VERSION}-1" "$ARCH_EXTRACT/.PKGINFO"
test -x "$ARCH_EXTRACT/usr/bin/log-viewer"
ARCH_RUN="$(env -i PATH=/usr/bin:/bin "$ARCH_EXTRACT/usr/bin/log-viewer")"
echo "$ARCH_RUN"
printf '%s\n' "$ARCH_RUN" | grep -F 'log-viewer:'

echo "=== 9. Reject a non-Debian package name before creating output ==="
if ERROR="$(cd "$ROOT" && blood run auro_cli.main -- bundle . \
    --entry log_viewer.main --name Demo_App --deb --out "$WORK_DIR/bad-deb" 2>&1)"; then
    echo "Expected a non-Debian package name to fail" >&2
    exit 1
fi
printf '%s\n' "$ERROR" | grep -F 'invalid app name'
test ! -e "$WORK_DIR/bad-deb"

echo "PASS: REG-023 relocatable Linux bundle E2E verified"
