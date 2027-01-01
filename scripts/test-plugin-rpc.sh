#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"

work=$(mktemp -d /tmp/auro-plugin-rpc.XXXXXX)
trap 'rm -rf "$work"' EXIT
host="$work/host"
probe="$work/probe"
sentinel="$work/sentinel"
printf 'private host data\n' > "$sentinel"

blood build auro_plugin.main -o "$host"
(cd examples/log-format-plugin && blood build log_format_plugin.main -o "$work/formatter")
"${CC:-cc}" -std=c11 -Wall -Wextra -Werror scripts/fixtures/plugin-rpc/probe.c -o "$probe"

expect_failure() {
    if timeout 6 "$@" >"$work/stdout" 2>"$work/stderr"; then
        echo 'unexpected plugin success' >&2
        exit 1
    else
        local status=$?
        test "$status" = 1 || { cat "$work/stderr" >&2; return 1; }
    fi
    test ! -s "$work/stdout"
}

test "$("$host" "$work/formatter" 'disk warming')" = '[PLUGIN] disk warming'
exec 9<"$sentinel"
test "$(AURO_TEST_SECRET=hidden "$host" "$probe" "$sentinel")" = 'file, descriptor, and environment blocked; RPC denied'
exec 9<&-
for mode in malformed oversized timeout nonzero trailing control bidi line_sep too_many; do
    expect_failure "$host" "$probe" "$mode"
done
python3 - "$host" "$probe" <<'PY'
import socket
import subprocess
import sys

with socket.socket() as listener:
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    address = listener.getsockname()
    with socket.create_connection(address, timeout=1), listener.accept()[0]:
        output = subprocess.check_output(
            [*sys.argv[1:], f"network:{address[1]}"], timeout=6, text=True
        )
    assert output == "host network unreachable\n", output
PY
# The outer sandbox prevents nesting user namespaces. The work directory stays
# writable so a probe executed outside the inner sandbox would modify the sentinel.
expect_failure /usr/bin/bwrap --unshare-user --disable-userns --ro-bind / / --bind "$work" "$work" -- "$host" "$probe" "$sentinel"
grep -qF 'Plugin session failed:' "$work/stderr"
test "$(cat "$sentinel")" = 'private host data'
printf 'Linux plugin RPC: formatting, denied RPC, OS isolation, and failure paths passed\n'
