<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
Escrito con Claude (Opus 5.5)
-->

# Experimental: Dojo on GTK 4 and WebKitGTK 6.0 (Linux)

> **Do not merge this branch into `main`.** It is an unofficial experiment, kept apart on purpose.

The official desktop app uses Tauri 2, which on Linux runs on GTK 3 and WebKitGTK 4.1
(`webkit2gtk-4.1`). This branch builds the same Dojo on **GTK 4 and WebKitGTK 6.0**
(`webkitgtk-6.0`) to test whether the window behaves better on Wayland, for example on
tiling compositors such as Hyprland where windows are resized and moved all the time.

Only the desktop shell changes. The server, the web app and the lessons are the same as in `main`.

## What changes

| File | Change |
| --- | --- |
| `escritorio/src-tauri/Cargo.toml` | `[patch.crates-io]` swaps Tauri, tao, wry, muda and tray-icon for community GTK 4 ports pinned to commits ([tauri-apps/tauri#14684](https://github.com/tauri-apps/tauri/pull/14684)). Tauri is `=2.9.5`, the version of that branch, and the plugins use their last releases that accept it. |
| `escritorio/src-tauri/Cargo.toml` | `tauri-plugin-dialog` uses its `xdg-portal` backend. GTK 3 and GTK 4 cannot share a process. |
| `escritorio/src-tauri/tauri.conf.json` | Named **Dojo GTK4** (`org.unsynclabs.dojo.gtk4`) so it can run next to the official app. |
| `escritorio/src-tauri/src/main.rs` | Automatic updates are off. The updater would replace this build with the official GTK 3 release. |

## Use

Linux only. Install GTK 4 and WebKitGTK 6.0 with their development files:

- Arch: `sudo pacman -S --needed webkitgtk-6.0 gtk4`
- Debian/Ubuntu (24.04 or later): `sudo apt install libwebkitgtk-6.0-dev libgtk-4-dev`
- Fedora: `sudo dnf install webkitgtk6.0-devel gtk4-devel`

Then prepare the web and the server as in [Compile the desktop app](docs/desarrollo.md#compilar-la-app-de-escritorio)
(`npm ci && npm run build`, `python escritorio/construir_sidecar.py`) and build:

```bash
cd escritorio/src-tauri
cargo build --release --features tauri/custom-protocol
./target/release/dojo
```

To keep its progress apart from the official app, start it with another data folder:
`DOJO_DATOS=~/.local/share/dojo-learn-gtk4 ./target/release/dojo`.

## Known limits

- It depends on personal forks of the GTK 4 ports. If one disappears, the build breaks.
  When Tauri ships GTK 4 upstream, this branch should move to that release.
- Tauri 2.9.5 and older plugins: fixes released for Tauri 2.10 and later are missing.
- The window reports the class `GTK Application` instead of `dojo`, so compositor window
  rules written for `dojo` do not apply.
- Message dialogs go through xdg-desktop-portal or `zenity`.
- GTK 4 dropped some X11-only window features, such as always on top. Wayland is the target.
- No AppImage yet: this build uses the system WebKitGTK 6.0.

## First results (Arch, Hyprland, 2026-12-08)

- Resizing and tiling the window feels much smoother than the official AppImage.
- Binary: 22.0 MB against 19.6 MB. `libwebkitgtk-6.0` is 92.9 MB against 85.8 MB for `libwebkit2gtk-4.1`.
- Memory, measured roughly with both apps open: about 390 MB against 250 MB. WebKitGTK 6.0
  also runs its web process inside a Bubblewrap sandbox.
