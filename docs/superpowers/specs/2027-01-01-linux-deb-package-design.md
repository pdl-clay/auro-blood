# Linux Debian package from a bundle

Extend the Linux x86_64 bundler with an opt-in `--deb` flag on `auro bundle`. It keeps the existing AppDir + `.tar.gz` + `.blake3` output unchanged and adds a standard Debian binary package (`<app>_<version>_amd64.deb`) with its own BLAKE3 sidecar.

The package installs `/usr/bin/<app>`, the optional `/usr/lib/libwgpu_native.so`, and `/usr/share/applications/<app>.desktop`. The control file is rendered only from validated `BundleSpec` fields: Debian package names are 2–64 lowercase alphanumeric/`+`/`-`/`.` characters starting alphanumeric, versions start with a digit and use only Debian characters, and descriptions reject control bytes/newlines. Architecture is `amd64` because the existing Linux bundle target is `linux-x86_64`; Section is `utils`, Priority `optional`, Maintainer `Auro-Blood <noreply@auro.bloodpkgs.org>`, and Installed-Size is a KiB estimate from the packaged files.

The `.deb` is built from staged `control.tar.gz` and `data.tar.gz` archives plus a deterministic `ar` archive written in Blood, so no `dpkg-deb` build dependency is added. `--deb` is rejected on Windows before creating output; the existing Windows zip path is untouched. Temporary Debian staging is removed on both success and failure. AppImage, RPM, macOS packages, and Windows MSI/NSIS remain deferred.
