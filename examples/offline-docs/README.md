# Optional offline help on Linux

An Auro-Blood app can open bundled HTML help in a separate WebKitGTK window. The Blood package does not link GTK or WebKit; build and distribute the helper only if the app offers this feature.

## Build and open

You need Blood 0.0.28, a C compiler, `pkg-config`, the WebKitGTK 6 development package (including GTK 4 headers), and an active Linux graphical session. From the repository root:

```sh
out=$(mktemp -d)
./examples/offline-docs/build-viewer.sh "$out/auro-docs-viewer"
blood build offline_docs.main -o "$out/auro-help"
"$out/auro-help" "$out/auro-docs-viewer"
```

To integrate, call `auro_webview.show_docs(helper_path, html)` under `std.sys.Process`. Pass an absolute path to the trusted helper executable and a self-contained document packaged with your app. The helper accepts at most 256 KiB of UTF-8 HTML over stdin. The call returns when the window closes or reports launch or rendering failure.

## Scope and trust

The viewer serves one private document URI with an ephemeral WebKit session. Inline CSS is allowed. The content policy blocks external resources; scripts, navigation outside the private document, new windows, downloads, and browser permissions are disabled. The viewer does not expose an app bridge or open arbitrary URLs or local files. It is for trusted bundled documentation and is not a sandbox for untrusted content. For OAuth, open the system browser instead.

Run `bash scripts/test-webview-docs.sh` in a Linux graphical session (or on a headless Weston Wayland compositor) to check the real WebKit renderer and offline policy. Set `AURO_DOCS_SNAPSHOT` to keep the rendered PNG.
