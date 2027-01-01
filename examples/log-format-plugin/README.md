# Linux log formatter plugin

This standalone Blood program has no Auro dependency. The example host lets it read one selected log line over RPC. It cannot ask the host to open files, access credentials, or use the network.

## Run

Use Blood 0.0.28 on Linux with glibc and kernel UAPI headers providing `<linux/close_range.h>`. At runtime, the host needs Linux 5.11+ with `close_range(CLOSE_RANGE_CLOEXEC)`, Bubblewrap at `/usr/bin/bwrap` with `--disable-userns` support, and permission to create user and network namespaces. From the repository root:

```sh
out=$(mktemp -d)
blood build auro_plugin.main -o "$out/auro-plugin-host"
(cd examples/log-format-plugin && blood build log_format_plugin.main -o "$out/auro-log-format")
"$out/auro-plugin-host" "$out/auro-log-format" 'disk warming'
# [PLUGIN] disk warming
```

The host starts an executable directly in Bubblewrap, not through a shell. The child sees its executable at `/plugin` and system runtime directories (`/usr/lib` and, if present, `/usr/lib64`, `/lib`, and `/lib64`) read-only. Those directories must be trusted system directories. It gets no home, checkout, host `/tmp`, `/proc`, host sockets, or inherited environment. Network and PID namespaces are separate. If Bubblewrap cannot create the sandbox, the host exits nonzero; it never runs the plugin outside it. This is a Linux reference integration, not an audit or hard CPU, memory, or process-count confinement.

## RPC v1

The plugin writes one UTF-8 JSON object per line to stdout and reads replies on stdin. Every object includes `version: 1`. A request such as `{"version":1,"kind":"request","id":1,"method":"log.input"}` gets a reply with the same `id` and `value` containing the selected input. Any other method gets `error: "permission_denied"`. The plugin sends one final `{"version":1,"kind":"result","text":"[PLUGIN] disk warming"}`, closes stdout and exits successfully. The host rejects trailing data, control/bidi characters, and Unicode line or paragraph separators in the result; it prints the result only after a clean exit.

The host takes an input of up to 512 bytes, accepts at most eight requests and 8 KiB per incoming frame, and budgets two seconds for the session.

Run `bash scripts/test-plugin-rpc.sh` with Blood, a C compiler, Python 3, GNU `timeout`, and working Bubblewrap to verify the real RPC and sandbox boundaries, including access to a listening host loopback socket.
