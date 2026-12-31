#!/usr/bin/env bash
set -euo pipefail

# Tier-2 headless integration test for Phase 1:
# 1. Scaffolds a fresh project via `auro_cli.main -- new`
# 2. Runs `auro_cli.main -- dev` and verifies valid JSON ReloadTrace output
# 3. Builds gen2 (behavior edit) and gen3 (State ABI mismatch, host NOT rebuilt)
# 4. Runs the single --export-rt host across gen1 -> gen2 -> gen3 verifying:
#    - State preserved across gen1 -> gen2 in the same process
#    - .rodata string literal from gen2 survives without corruption (no dlclose)
#    - gen3 triggers non-trapping abi_mismatch (exit code 3) with previous state intact

WORK_DIR=$(mktemp -d "${TMPDIR:-/tmp}/auro-hot-e2e.XXXXXX")
trap 'rm -rf "$WORK_DIR"' EXIT

APP_DIR="$WORK_DIR/demo"

echo "=== 1. Scaffold project via auro new ==="
blood run auro_cli.main -- new "$APP_DIR"

echo "=== 2. Run auro dev (gen1 build + run + JSON trace) ==="
DEV_OUT=$(blood run auro_cli.main -- dev "$APP_DIR")
echo "$DEV_OUT"
echo "$DEV_OUT" | grep -q 'gen=1 outcome=applied count=1 label=v1'
TRACE_LINE=$(echo "$DEV_OUT" | tail -n 1)
python3 -c '
import json, sys
t = json.loads(sys.argv[1])
assert t["generation"] == 1, t
assert t["outcome"] == "applied", t
assert isinstance(t["build_ms"], int) and isinstance(t["total_ms"], int), t
print("JSON ReloadTrace verified:", t)
' "$TRACE_LINE"

echo "=== 3. Edit view/lib.blood -> build gen2 dylib ==="
cat > "$APP_DIR/view/lib.blood" <<'EOF'
namespace view

@export("step_view")
pub fn step_view(state_handle: u64) -> u64 {
    match std.hot.try_with_box_mut<shared.AppState, u64>(state_handle, |mut s| {
        s.count += 10
        s.label = "v2-hot"
        1u64
    }) {
        .Some(ok) => ok
        .None => 0u64
    }
}
EOF
(cd "$APP_DIR" && blood build --dev --emit dylib --state-type shared.AppState view.step_view -o .auro-dev/libview_gen2.so)

echo "=== 4. Mutate shared.AppState -> build gen3_mismatch dylib (host NOT rebuilt) ==="
cat > "$APP_DIR/shared/lib.blood" <<'EOF'
namespace shared

@derive(std.Json, Eq)
pub struct AppState {
    pub count: u64 = 0
    pub label: str = "boot"
    pub schema_version: u32 = 1
    pub extra_field: u64 = 99
}
EOF
(cd "$APP_DIR" && blood build --dev --emit dylib --state-type shared.AppState view.step_view -o .auro-dev/libview_gen3_mismatch.so)

echo "=== 5. Execute single --export-rt host across gen1 -> gen2 -> gen3_mismatch ==="
set +e
RUN_OUT=$("$APP_DIR/.auro-dev/host" \
  "$APP_DIR/.auro-dev/libview_gen1.so" \
  "$APP_DIR/.auro-dev/libview_gen2.so" \
  "$APP_DIR/.auro-dev/libview_gen3_mismatch.so" 2>&1)
RC=$?
set -e
echo "$RUN_OUT"
echo "host_exit_code=$RC"

[ "$RC" -eq 3 ] || { echo "Expected exit code 3 on ABI mismatch, got $RC" >&2; exit 1; }
echo "$RUN_OUT" | grep -q 'gen=1 outcome=applied count=1 label=v1'
echo "$RUN_OUT" | grep -q 'gen=2 outcome=applied count=11 label=v2-hot'
echo "$RUN_OUT" | grep -q 'gen=3 outcome=abi_mismatch count=11 label=v2-hot'

echo "=== PASS: Tier-2 multi-generation .so hot-reload integration test ==="
