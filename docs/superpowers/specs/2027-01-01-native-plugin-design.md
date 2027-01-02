# Trusted Linux native plugin

Extend Phase 4 with a standalone Blood 0.0.28 `cdylib` and a small glibc Linux host. Prefer a C ABI over `--emit dylib` with a shared Blood runtime: a formatter needs only bytes, not state migration or shared runtime symbols. Keep the existing Bubblewrap RPC and the hot-reload paths unchanged.

Only load a library explicitly selected by absolute path. The operator must trust the library, its dependencies, and the directory containing it. Native code runs with the host's privileges; constructors can run before ABI validation. Blood source capabilities and the host API limit what is deliberately handed to the library; they do not sandbox it. Continue to use isolated RPC for untrusted extensions.

The library exports `auro_plugin_abi_version` and `auro_plugin_format_v1`. The host validates ABI version 1 before calling the formatter. The formatter borrows input bytes and writes into a host-owned buffer, returning a positive byte count or failure. No callbacks, borrowed return pointers, shared Blood objects, automatic discovery, or unload/reload. The host keeps the library loaded until the process exits.

Acceptance: run a separately built Blood library, including UTF-8 input, without `--export-rt`. Reject missing or unloadable libraries, missing exports, incompatible ABI, and an invalid result without printing success output. Demonstrate that an incompatible ABI never reaches the formatter, while documenting that loading may already run constructors.
