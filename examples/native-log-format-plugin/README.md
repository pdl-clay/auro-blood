# Trusted native log formatter

This example is a standalone Blood `cdylib`. The Linux host loads a library by explicit absolute path, checks its C ABI version, and calls it with one log line. The host does not export the Blood runtime to the plugin.

**Trust requirement:** only load libraries from sources you trust, with trusted dependencies and paths. Loading a library may run its constructors before the ABI check. Native plugins have the privileges of the application, regardless of their Blood manifest. Use the [isolated RPC host](../log-format-plugin/README.md) for plugins you do not trust.

## Run on Linux with glibc

Use Blood 0.0.28 and a C toolchain. From the repository root:

```sh
out=$(mktemp -d)
blood build auro_plugin_native.main -o "$out/auro-plugin-native"
(cd examples/native-log-format-plugin && blood build --emit cdylib --emit-header "$out/abi.h" -o "$out/formatter.so")
"$out/auro-plugin-native" "$out/formatter.so" 'disk warming'
# [NATIVE] disk warming
```

## C ABI v1

```c
uint32_t auro_plugin_abi_version(void);
int32_t auro_plugin_format_v1(const uint8_t *input, size_t size,
                              uint8_t *output, size_t capacity);
```

The selected shared object must export both functions itself. The version probe returns `1`. The formatter borrows read-only UTF-8 input and writes into the provided output buffer (4096 bytes in the example host), returning the number of UTF-8 bytes written or zero on failure. A nonpositive result, an oversized byte count, or malformed UTF-8 yields no formatted output. Input and output do not overlap; neither pointer may be retained after the call. No host services or callbacks are passed to the library. The host keeps the image mapped until process exit and does not hot reload it.

Run `bash scripts/test-plugin-native.sh` to exercise the loader with the Blood example and independently built C fixtures.
