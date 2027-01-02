# Linux plugin RPC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Format one log line with an external Linux plugin that can request only the input selected by the host.

**Architecture:** Add `auro-plugin` to the Blood workspace and a standalone formatter in `examples/log-format-plugin/`. The host launches the formatter through system Bubblewrap and mediates a short, versioned JSON session over private stdio pipes. Linux kernel isolation and RPC authorization are tested independently.

**Tech Stack:** Blood 0.0.28, `std.sys`, `std.Json`, Bubblewrap, shell integration test.

**Spec:** `docs/superpowers/specs/2027-01-01-linux-plugin-rpc-design.md`

## Global Constraints

- Linux only; use Bubblewrap without a shell, no unsandboxed fallback, no toolchain change, no host desktop capabilities granted to the child.
- Only read-only plugin and necessary trusted system runtime mounts. Do not mount a home directory, checkout, host `/tmp`, `/proc`, or sockets. Clear environment and ensure no inherited host descriptors or terminal are available.
- Bound encoded frames to 8 KiB, requests to eight, and total session to two seconds. Treat plugin output as data; do not present raw terminal control sequences.
- Keep the first delivery independent of hot reload, the webview, and updater work.

## Review Focus

- Sandbox initialization failure must never fall back to launching a plugin.
- A real file known to be readable by the outer user must not be reachable from the child.
- A request for a valid but ungranted method must get a denial, not fall through to a host service.
- Malformed or oversized frames and a child that never responds must fail without printing a success result.
- A result followed by an abnormal exit must not count as a successful session.

### Task 1: Build and exercise the RPC slice

**Files:** Create `packages/auro-plugin/{package.blood,lib.blood}`, `examples/log-format-plugin/{package.blood,main.blood,README.md}`, `scripts/test-plugin-rpc.sh`, and integration fixtures under `scripts/fixtures/plugin-rpc/`. Edit `workspace.blood`, `CHANGELOG.md`, `AGENTS.md`, and `llms.txt` for the new package and support boundary.

**Interface:** `auro_plugin.main() -> u8` exposes `-- <absolute-plugin-path> <line>`. One UTF-8 JSON object per newline, with protocol `version: 1`. Child frames are `request` with integer `id` and `method`, or `result` with `text`; host replies to a request with the same `id` and either the selected input or a stable `permission_denied` error. The host accepts success only after one result and a clean child exit. A successful run prints the formatted line; failure exits nonzero and prints no result.

- [ ] Write `scripts/test-plugin-rpc.sh` to build both artifacts and run the host through real Bubblewrap. Assert `[PLUGIN] disk warming` for input `disk warming`, an explicit denial for `fs.read`, and failure to read an existing sentinel that the outer process can read. Use independent fixture code to probe denied services, not a host-reported flag alone. Cover malformed and oversized frames, timeout, nonzero exit after a result, and sandbox startup failure. Failure cases must produce no success stdout.
- [ ] Run `bash scripts/test-plugin-rpc.sh` before implementing; expect failure because `auro_plugin.main` is absent.
- [ ] Implement the allowlisted dispatcher and bounded session, then wire the standalone formatter and workspace entry. Use no file or desktop services in the dispatcher. Confirm from the launcher/runtime source and a test that only the intended child descriptors survive. Reserve the entire process deadline for the exchange, child termination, and exit validation; do not collect unbounded captured output while waiting. Document the actual Linux prerequisites and demonstrate the CLI in the example README.
- [ ] Run `bash scripts/test-plugin-rpc.sh`, `blood check packages/auro-plugin examples/log-format-plugin`, `blood lint packages/auro-plugin examples/log-format-plugin`, and `python3 scripts/check-policy.py --base origin/main`. Expect exit 0; check that the real sandbox cases ran. Keep the integration test in the repo. Do not publish or merge.
