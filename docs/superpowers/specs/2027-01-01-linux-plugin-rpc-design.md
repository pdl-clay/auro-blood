# Linux plugin RPC: first Phase 4 slice

## Goal

Run an external log formatter without giving it the host's user files, network, or ungranted app services. Keep the Blood 0.0.28 pin. This is a Linux reference integration, not a cross-platform sandbox, plugin installer, or permission UI.

## Approaches

The approved approach is subprocess RPC under Bubblewrap. It exercises the app's authorization and the OS boundary separately. A trusted in-process dylib would reuse the hot loader but share the host's process privileges; it belongs in a separate delivery. A subprocess without an OS sandbox does not satisfy the goal.

## Contract

The user runs the example host with an explicit plugin executable and one log line. The process gets a clean environment, private namespaces including network and PID, no user directories or host sockets, and read-only access to the named executable and required system runtime. The launcher uses the system Bubblewrap by absolute path with no shell, drops capabilities, and refuses to run the plugin if isolation cannot be set up. The child receives only protocol pipes, not a terminal or host file handles. Repository docs must state runtime mount and kernel prerequisites exactly.

The host owns the grant: the plugin may request `log.input`, which returns only the line selected for this invocation. Other method names are denied without invoking any host service. The plugin returns a formatted line, treated as data, not a terminal command or callback. The protocol uses versioned, bounded JSON messages over standard I/O. Reject malformed, oversized, or incomplete sessions, enforce a total time budget, and clean up the process on both success and failure. Do not expose arbitrary paths, environment variables, or network services over RPC.

## Acceptance

Run the Blood host against a separately built plugin. Demonstrate a successful formatting round trip and distinguish the denial of an ungranted RPC from the kernel blocking direct access to a real temporary host file. Exercise sandbox startup failure, a non-responsive plugin, and invalid or oversized protocol data. Run the tests on Linux with real Bubblewrap; skipped sandbox tests are not proof of isolation.

The first slice makes no availability guarantee against local resource exhaustion and is not a sandbox security audit. The trusted native plugin loader and optional webview are outside this delivery. Do not close Phase 4 based on the reference example alone.
