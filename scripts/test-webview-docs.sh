#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"
work=$(mktemp -d /tmp/auro-webview-test.XXXXXX)
trap 'rm -rf "$work"' EXIT

viewer=examples/offline-docs
blood build offline_docs.main -o "$work/example"
if readelf -d "$work/example" | grep -qiE 'libwebkit|libgtk'; then
    echo "Blood example must not link GTK or WebKit" >&2
    exit 1
fi
"$viewer/build-viewer.sh" "$work/viewer"
"${CC:-cc}" -std=c11 -Wall -Wextra -Werror -I"$viewer" \
    "$viewer/viewer.c" scripts/fixtures/webview-docs/render.c \
    $(pkg-config --cflags --libs webkitgtk-6.0) -o "$work/render"

if "$work/example" "$work/missing" >"$work/stdout" 2>"$work/stderr"; then exit 1; fi
grep -qF 'Could not open the offline help viewer' "$work/stderr"
for input in empty invalid_utf8 too_large; do
    case "$input" in
        empty) : >"$work/input" ;;
        invalid_utf8) printf '\377' >"$work/input" ;;
        too_large) head -c 262145 /dev/zero | tr '\0' x >"$work/input" ;;
    esac
    if "$work/viewer" <"$work/input" >"$work/stdout" 2>"$work/stderr"; then exit 1; fi
    grep -qF 'Expected a UTF-8 HTML document' "$work/stderr"
done
head -c 262144 /dev/zero | tr '\0' x >"$work/input"
if GDK_BACKEND=wayland WAYLAND_DISPLAY="$work/no-display" "$work/viewer" <"$work/input" 2>"$work/stderr"; then exit 1; fi
grep -qF 'Could not open a graphical session' "$work/stderr"

# Launch the real Blood app with a test viewer using the production WebKit
# view constructor. It captures the app's HTML and closes without human input.
cat >"$work/test-viewer" <<'SH'
#!/bin/sh
exec "$AURO_RENDER_FIXTURE" "$AURO_DOCS_TEST_REMOTE" "$AURO_DOCS_TEST_SNAPSHOT"
SH
chmod +x "$work/test-viewer"
python3 - "$work/example" "$work/test-viewer" "$work/render" "${AURO_DOCS_SNAPSHOT:-$work/docs.png}" <<'PY'
import http.server
import os
import subprocess
import sys
import threading

hits = []

class Listener(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        hits.append(self.path)
        self.send_response(200)
        self.end_headers()

with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Listener) as server:
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/must-stay-offline"
        subprocess.run(
            sys.argv[1:3], check=True, timeout=15,
            env=dict(os.environ, AURO_RENDER_FIXTURE=sys.argv[3],
                     AURO_DOCS_TEST_REMOTE=url, AURO_DOCS_TEST_SNAPSHOT=sys.argv[4]),
        )
        assert not hits, hits
    finally:
        server.shutdown()
        thread.join()
PY
printf 'Offline docs: rendered WebKit, blocked navigation and network, rejected invalid input\n'
