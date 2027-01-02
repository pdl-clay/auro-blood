#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 1 ]]; then
    echo "Usage: $0 <output-executable>" >&2
    exit 1
fi
here=$(cd "$(dirname "$0")" && pwd)
"${CC:-cc}" -std=c11 -Wall -Wextra -Werror "$here/viewer.c" "$here/main.c" \
    $(pkg-config --cflags --libs webkitgtk-6.0) -o "$1"
