# Offline Documentation Webview Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An app can opt in to displaying a bundled help document on Linux without linking WebKitGTK into the app.

**Architecture:** `auro_webview.show_docs(helper, html)` streams UTF-8 bytes to an explicitly selected helper. The helper serves one URI in a GTK window using an ephemeral WebKitGTK 6 network session and fail-closed navigation policy. The default workspace builds only the Blood package, not the helper.

**Tech Stack:** Blood 0.0.28, GTK 4, WebKitGTK 6, C, Wayland/Weston integration test.

**Spec:** `docs/superpowers/specs/2027-01-01-offline-docs-webview-design.md`

## Global Constraints

- Linux opt-in only. No new native dependency in the normal build; no scripting, web-to-host bridge, remote or file navigation, permissions, or downloads.
- Accept a nonempty UTF-8 document of at most 256 KiB over stdin. Require an absolute path to a trusted helper. Return a failure for missing helper, invalid document, or failed viewer.
- The example uses a native window and a readable single-column help document. Authorization uses the system browser, not this viewer.

### Task 1: Offline viewer and real-engine checks

**Files:** Add `packages/auro-webview/{package.blood,lib.blood}`, `examples/offline-docs/{package.blood,main.blood,README.md,viewer.c,viewer.h,main.c,build-viewer.sh}`, and `scripts/test-webview-docs.sh` with a WebKit fixture under `scripts/fixtures/webview-docs/`. Update workspace and indexes.

- [ ] Write an integration test that builds a Blood example and the C helper, runs an actual WebKit view in an isolated Weston session, checks the loaded title and rendered snapshot, observes blocked remote resource/navigation with a loopback listener, and exercises missing-helper and invalid-input cases. Verify RED before adding the implementation.
- [ ] Implement `show_docs(helper: str, html: str) -> () needs { std.sys.Process }` with typed input/viewer errors and synchronous cleanup. Add the WebKit view and helper, linking GTK/WebKit only in the explicit build script. The fixed URI scheme must send the CSP as a response header; the helper must validate input independently and never execute script or bridge into the host.
- [ ] Run the viewer integration test, scoped Blood check/lint, and repository policy. Inspect a snapshot produced by the real viewer. Document GTK/WebKit build prerequisites, trust limits, invocation, and the system-browser choice for OAuth.
