#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.blood/bin:$PATH"

work=$(mktemp -d /tmp/auro-native-plugin.XXXXXX)
trap 'rm -rf "$work"' EXIT
host="$work/host"
plugin="$work/format.so"
fixture=scripts/fixtures/plugin-native/format.c
cflags=(-std=c11 -Wall -Wextra -Werror -fPIC -shared)

blood build auro_plugin_native.main -o "$host"
(cd examples/native-log-format-plugin && blood build --emit cdylib --emit-header "$work/abi.h" -o "$plugin")

expect_rejection() {
    local message=$1
    shift
    local status=0
    "$host" "$@" >"$work/stdout" 2>"$work/stderr" || status=$?
    test "$status" = 1
    test ! -s "$work/stdout"
    grep -qF "$message" "$work/stderr"
}

test "$("$host" "$plugin" 'disco: atenção')" = '[NATIVE] disco: atenção'
test "$("$host" "$plugin" '')" = '[NATIVE] '
line=$(printf '%04087d' 0)
test "$("$host" "$plugin" "$line")" = "[NATIVE] $line"
expect_rejection 'Invalid native plugin result' "$plugin" "${line}0"
expect_rejection 'Usage:' format.so line
expect_rejection 'Could not load' "$work/missing.so" line

"${CC:-cc}" "${cflags[@]}" -DPLUGIN_VERSION=2 "$fixture" -o "$work/v2.so"
# Test the diagnostic and ordering: the v2 formatter would terminate the process if called.
expect_rejection 'Incompatible native plugin ABI' "$work/v2.so" line

"${CC:-cc}" "${cflags[@]}" -DOMIT_FORMAT "$fixture" -o "$work/missing-format.so"
expect_rejection 'Missing native plugin export' "$work/missing-format.so" line
# dlsym searches dependencies; that must not make a missing export valid.
"${CC:-cc}" "${cflags[@]}" "$fixture" -o "$work/provider.so"
"${CC:-cc}" "${cflags[@]}" -DOMIT_FORMAT "$fixture" -Wl,--no-as-needed -L"$work" -l:provider.so -Wl,-rpath,'$ORIGIN' -o "$work/dependent.so"
expect_rejection 'Missing native plugin export' "$work/dependent.so" line

for result in BAD_UTF8 TOO_LONG ZERO_RESULT; do
    "${CC:-cc}" "${cflags[@]}" -D"$result" "$fixture" -o "$work/$result.so"
    expect_rejection 'Invalid native plugin result' "$work/$result.so" line
done
printf 'Linux native plugin: ABI, formatting, and failure paths passed\n'
