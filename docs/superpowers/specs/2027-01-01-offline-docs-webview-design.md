# Optional offline documentation webview

Provide a Linux-only viewer for documentation packaged by the app. Use a separate helper with GTK 4 and WebKitGTK 6, not an in-process link from Auro. This keeps existing app builds and distributions free of WebKitGTK. Authentication continues in the user's system browser; this viewer is not an OAuth component or a general browser.

The Blood API takes the absolute path to a trusted helper and a nonempty UTF-8 HTML document of at most 256 KiB. It passes the document over a private pipe and waits for the window to close. The helper serves the bytes at one private URI, uses an ephemeral WebKit session, applies a restrictive CSP before parsing, and disables scripting, external navigation, new windows, downloads, and permission requests. There is no web-to-host bridge and no direct loading of file paths or remote pages. The application is responsible for bundling trusted documents and a trusted helper; the webview policy is not an OS sandbox.

The example opens a separate “Auro-Blood Help” window on Linux. It renders an offline guide to the two plugin modes, without external styles, fonts, images, or scripts. The main native app is unchanged. Verify that the real engine renders the supplied document and blocks remote resources and navigation; verify the launcher diagnoses unavailable helpers and invalid documents.
