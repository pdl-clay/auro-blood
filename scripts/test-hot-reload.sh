#!/usr/bin/env bash
set -euo pipefail

# Tier-2 headless integration test (REG-001):
# 1. Scaffolds a fresh project via `auro new demo` using a RELATIVE path (regression for double-prefix cwd bug)
# 2. Runs `auro dev demo` using a RELATIVE path and verifies JSON ReloadTrace (including swap_ms & total_ms)
# 3. Builds gen2 setting a 60-byte static string literal (> 23B SSO threshold, guaranteed .rodata!)
# 4. Builds gen3 (valid Applied) that mutates count WITHOUT touching label (proves gen2 .rodata survives promotion)
# 5. Builds gen4_mismatch (mutated AppState, host NOT rebuilt) and verifies exit code 3 + intact 60-byte label
# 6. Runs a single host across generations and verifies exit 3 on ABI mismatch
# 7. Rebuilds the host and verifies labelled snapshot restore
# 8. Verifies dev host/guest build failures escape control bytes in compiler diagnostics
# 9. Verifies examples/hot-ui uses staged auro_hot tokens across two generations

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"
WORK_DIR=$(mktemp -d "${TMPDIR:-/tmp}/auro-hot-e2e.XXXXXX")
trap 'rm -rf "$WORK_DIR"' EXIT

# Build auro-cli once so we can invoke it from $WORK_DIR with a relative `demo` path!
CLI_BIN="$WORK_DIR/auro-cli"
blood build --dev auro_cli.main -o "$CLI_BIN"

LONG_RODATA="v2-hot-rodata-literal-exceeding-23-byte-inline-sso-threshold"

cd "$WORK_DIR"

echo "=== 1. Scaffold project via relative path: auro new demo ==="
"$CLI_BIN" new demo

echo "=== 1b. Verify non-clobber: second auro new demo must fail ==="
if "$CLI_BIN" new demo >/dev/null 2>&1; then
  echo "ERROR: auro new demo should have refused to overwrite existing workspace" >&2
  exit 1
fi

echo "=== 2. Run auro dev demo (relative path, gen1 build + run + JSON trace) ==="
DEV_OUT=$("$CLI_BIN" dev demo)
echo "$DEV_OUT"
echo "$DEV_OUT" | grep -q 'gen=1 outcome=applied count=1 label=v1'
TRACE_LINE=$(echo "$DEV_OUT" | tail -n 1)
python3 -c '
import json, sys
t = json.loads(sys.argv[1])
assert t["generation"] == 1, t
assert t["outcome"] == "applied", t
assert isinstance(t["build_ms"], int) and isinstance(t["swap_ms"], int) and isinstance(t["total_ms"], int), t
assert t["total_ms"] == t["build_ms"] + t["swap_ms"], t
print("JSON ReloadTrace verified:", t)
' "$TRACE_LINE"
TOTAL_MS=$(python3 -c 'import json, sys; print(json.loads(sys.argv[1])["total_ms"])' "$TRACE_LINE")
python3 "$REPO_ROOT/scripts/check-perf.py" dev_reload_ms "$TOTAL_MS"

echo "=== 3. Edit view/lib.blood -> build gen2 dylib (60-byte .rodata literal, > 23B SSO) ==="
cat > "demo/view/lib.blood" <<EOF
namespace view

@export("step_view")
pub fn step_view(state_handle: u64) -> u64 {
    match std.hot.try_with_box_mut<shared.AppState, u64>(state_handle, |mut s| {
        s.count += 10
        s.label = "${LONG_RODATA}"
        1u64
    }) {
        .Some(ok) => ok
        .None => 0u64
    }
}
EOF
(cd demo && blood build --dev --emit dylib --state-type shared.AppState view.step_view -o .auro-dev/libview_gen2.so)

echo "=== 4. Edit view/lib.blood -> build gen3 dylib (valid Applied, keeps gen2 60B .rodata label) ==="
cat > "demo/view/lib.blood" <<'EOF'
namespace view

@export("step_view")
pub fn step_view(state_handle: u64) -> u64 {
    match std.hot.try_with_box_mut<shared.AppState, u64>(state_handle, |mut s| {
        s.count += 100
        1u64
    }) {
        .Some(ok) => ok
        .None => 0u64
    }
}
EOF
(cd demo && blood build --dev --emit dylib --state-type shared.AppState view.step_view -o .auro-dev/libview_gen3.so)

echo "=== 5. Mutate shared.AppState -> build gen4_mismatch dylib (host NOT rebuilt) ==="
cat > "demo/shared/lib.blood" <<'EOF'
namespace shared

pub const SCHEMA_VERSION: u32 = 1u32

@derive(std.Json, Eq)
pub struct AppState {
    pub count: u64 = 0
    pub label: str = "boot"
    pub extra_field: u64 = 99
}

@derive(std.Json, Eq)
pub struct SnapshotEnvelope {
    pub schema_version: u32
    pub payload_json: str
}
EOF
(cd demo && blood build --dev --emit dylib --state-type shared.AppState view.step_view -o .auro-dev/libview_gen4_mismatch.so)

echo "=== 6. Execute single --export-rt host across gen1 -> gen2 -> gen3 -> gen4_mismatch ==="
set +e
RUN_OUT=$(cd demo && ./.auro-dev/host \
  .auro-dev/libview_gen1.so \
  .auro-dev/libview_gen2.so \
  .auro-dev/libview_gen3.so \
  .auro-dev/libview_gen4_mismatch.so 2>&1)
RC=$?
set -e
echo "$RUN_OUT"
echo "host_exit_code=$RC"

[ "$RC" -eq 3 ] || { echo "Expected exit code 3 on ABI mismatch, got $RC" >&2; exit 1; }
echo "$RUN_OUT" | grep -q 'gen=1 outcome=applied count=1 label=v1'
echo "$RUN_OUT" | grep -q "gen=2 outcome=applied count=11 label=${LONG_RODATA}"
echo "$RUN_OUT" | grep -q "gen=3 outcome=applied count=111 label=${LONG_RODATA}"
echo "$RUN_OUT" | grep -q "gen=4 outcome=abi_mismatch count=111 label=${LONG_RODATA}"
[ -f "demo/.auro-dev/snapshot.json" ] || { echo "Expected .auro-dev/snapshot.json after abi_mismatch" >&2; exit 1; }

echo "=== 7. Rebuild host for new AppState schema and verify labelled snapshot restore ==="
(cd demo && blood build --dev --export-rt host.main -o .auro-dev/host)
RESTART_OUT=$(cd demo && ./.auro-dev/host .auro-dev/libview_gen4_mismatch.so 2>&1)
echo "$RESTART_OUT"
echo "$RESTART_OUT" | grep -q 'restarted (state restored)'
echo "$RESTART_OUT" | grep -q "gen=1 outcome=applied count=211 label=${LONG_RODATA}"

echo "=== 8. Dev build failures escape compiler diagnostics ==="
cp demo/host/main.blood "$WORK_DIR/host-valid.blood"
cp demo/view/lib.blood "$WORK_DIR/view-valid.blood"
printf 'namespace host\n\npub fn main() -> u8 {\n    let x = "\033[31mbad\n    missing_brace(\n}\n' > demo/host/main.blood
set +e
"$CLI_BIN" dev demo >"$WORK_DIR/dev-host.out" 2>"$WORK_DIR/dev-host.err"
DEV_HOST_RC=$?
set -e
[ "$DEV_HOST_RC" -ne 0 ] || { echo "Expected host build failure, got exit $DEV_HOST_RC" >&2; exit 1; }
grep -q 'host build failed' "$WORK_DIR/dev-host.err"
grep -qF '\u001b' "$WORK_DIR/dev-host.err"
if grep -q $'\033' "$WORK_DIR/dev-host.err"; then
    echo 'Host build error leaked a raw ESC byte' >&2
    exit 1
fi
cp "$WORK_DIR/host-valid.blood" demo/host/main.blood
printf 'namespace view\n\npub fn step_view(state_handle: u64) -> u64 {\n    let bad: u64 = "\033[31mtype_error"\n    let _ = bad\n    1u64\n}\n' > demo/view/lib.blood
set +e
"$CLI_BIN" dev demo >"$WORK_DIR/dev-guest.out" 2>"$WORK_DIR/dev-guest.err"
DEV_GUEST_RC=$?
set -e
[ "$DEV_GUEST_RC" -ne 0 ] || { echo "Expected guest build failure, got exit $DEV_GUEST_RC" >&2; exit 1; }
grep -q 'guest dylib build failed' "$WORK_DIR/dev-guest.err"
grep -qF '\u001b' "$WORK_DIR/dev-guest.err"
if grep -q $'\033' "$WORK_DIR/dev-guest.err"; then
    echo 'Guest build error leaked a raw ESC byte' >&2
    exit 1
fi
cp "$WORK_DIR/view-valid.blood" demo/view/lib.blood

echo "=== 9. examples/hot-ui uses staged auro_hot tokens ==="
cp -R "$REPO_ROOT/examples/hot-ui" "$WORK_DIR/hot-ui"
grep -q 'auro_hot.GenerationTable.new()' "$WORK_DIR/hot-ui/host/main.blood"
grep -q 'table.stage_load(lib)' "$WORK_DIR/hot-ui/host/main.blood"
grep -q 'table.commit_active(staged)' "$WORK_DIR/hot-ui/host/main.blood"
(cd "$WORK_DIR/hot-ui" && blood build --dev --export-rt host.main -o "$WORK_DIR/hot-ui-host")
(cd "$WORK_DIR/hot-ui" && blood build --dev --emit dylib --state-type shared.Session view.draw_step -o "$WORK_DIR/hot-ui-view.so")
HOT_OUT=$("$WORK_DIR/hot-ui-host" "$WORK_DIR/hot-ui-view.so" "$WORK_DIR/hot-ui-view.so")
printf '%s\n' "$HOT_OUT"
printf '%s\n' "$HOT_OUT" | grep -q 'gen=1 outcome=applied count=1 gpu=false'
printf '%s\n' "$HOT_OUT" | grep -q 'gen=2 outcome=applied count=2 gpu=false'

echo "=== PASS: REG-001 Tier-2 4-gen .so hot-reload, 60B .rodata & snapshot restore test ==="
