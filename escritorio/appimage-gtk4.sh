#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Claude (Opus 5.5)
#
# Experimental branch only: package the GTK 4 build as an AppImage.
# The Tauri 2.9.5 bundler of the GTK 4 branch still packs GTK 3 and
# webkit2gtk-4.1, so this script repeats its AppImage steps for GTK 4 and
# WebKitGTK 6.0:
#   1. copy the WebKit helper processes into the AppDir;
#   2. linuxdeploy with the gtk plugin, forced to GTK 4. The plugin rewrites
#      "/usr" to "././" inside libwebkit, and Tauri's AppRun starts from
#      $APPDIR/usr, so WebKit finds the bundled helpers.
#
# Needs: the release build (cargo build --release --features tauri/custom-protocol),
# binaries/dojo-servidor-<target>, webkitgtk-6.0, gtk4 and their pkg-config files.
# NO_STRIP: the strip inside linuxdeploy rejects the RELR sections of newer distros.
# The AppImage runs on systems with the same or a newer glibc than the build machine.

set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
tauri_dir="$here/src-tauri"
work="$tauri_dir/target/appimage-gtk4"
tools="$work/tools"
appdir="$work/Dojo-GTK4.AppDir"
version="$(sed -n 's/^version = "\(.*\)"/\1/p' "$tauri_dir/Cargo.toml" | head -1)"
output="$tauri_dir/target/release/Dojo-GTK4_${version}_amd64.AppImage"
# Pinned to the gtk plugin bundled with the Tauri GTK 4 branch.
tauri_rev="402ebddca9c2"

binary="$tauri_dir/target/release/dojo"
sidecar="$tauri_dir/target/release/dojo-servidor"
[ -x "$binary" ] && [ -x "$sidecar" ] || {
  echo "Build first: cargo build --release --features tauri/custom-protocol" >&2
  exit 1
}

# WebKit looks for its helpers in the directory it was compiled with, so read it from the library.
webkit_lib="$(ldconfig -p | awk '/libwebkitgtk-6\.0\.so\.4 / {lib = $NF} END {print lib}')"
webkit_dir="$(strings "$webkit_lib" | grep -xE '/usr/[a-z0-9_/-]*webkitgtk-6\.0' | sed -n 1p)"
[ -x "$webkit_dir/WebKitWebProcess" ] || { echo "WebKitGTK 6.0 helper processes not found" >&2; exit 1; }

mkdir -p "$tools"
fetch() {
  [ -s "$tools/$1" ] || curl -fsSL -o "$tools/$1" "$2"
  chmod +x "$tools/$1"
}
fetch AppRun-x86_64 https://github.com/tauri-apps/binary-releases/releases/download/apprun-old/AppRun-x86_64
fetch linuxdeploy-x86_64.AppImage https://github.com/tauri-apps/binary-releases/releases/download/linuxdeploy/linuxdeploy-x86_64.AppImage
# The static AppImage runtime of this plugin does not need libfuse2.
fetch linuxdeploy-plugin-appimage.AppImage https://github.com/linuxdeploy/linuxdeploy-plugin-appimage/releases/download/continuous/linuxdeploy-plugin-appimage-x86_64.AppImage
fetch linuxdeploy-plugin-gtk.sh "https://raw.githubusercontent.com/rmakestrash-jpg/tauri/$tauri_rev/crates/tauri-bundler/src/bundle/linux/appimage/linuxdeploy-plugin-gtk.sh"
# Tauri forces GTK 3 in its copy of the plugin.
sed -i 's/^DEPLOY_GTK_VERSION=3 # Force GTK3 for tauri apps/DEPLOY_GTK_VERSION=4/' "$tools/linuxdeploy-plugin-gtk.sh"
# Rewrite only the helper directory, not every "/usr": WebKitGTK 6.0 always runs its
# web process in a Bubblewrap sandbox and needs the system /usr/bin/bwrap and
# /usr/bin/xdg-dbus-proxy. "/usr" and "././" have the same length.
sed -i "s#-exec sed -i -e \"s|/usr|././|g\" '{}'#-exec sed -i -e \"s|$webkit_dir|././${webkit_dir#/usr}|g\" '{}'#" "$tools/linuxdeploy-plugin-gtk.sh"
grep -q "s|$webkit_dir|" "$tools/linuxdeploy-plugin-gtk.sh" || { echo "Could not limit the libwebkit path patch" >&2; exit 1; }
# Run on Wayland when there is one: the point of this build. The plugin copy forces XWayland.
sed -i 's|^export GDK_BACKEND=x11 |# export GDK_BACKEND=x11 |' "$tools/linuxdeploy-plugin-gtk.sh"
# gdk-pixbuf 2.44 and later have no external loaders directory.
sed -i 's|^copy_tree "$gdk_pixbuf_binarydir" "$APPDIR/"$|if [ -d "$gdk_pixbuf_binarydir" ]; then copy_tree "$gdk_pixbuf_binarydir" "$APPDIR/"; else mkdir -p "$APPDIR/$gdk_pixbuf_binarydir"; fi|' "$tools/linuxdeploy-plugin-gtk.sh"

rm -rf "$appdir" "$output"
mkdir -p "$appdir/usr/bin" "$appdir/usr/share/applications" "$appdir/usr/share/icons/hicolor/128x128/apps" \
  "$appdir/usr/share/icons/hicolor/256x256/apps"
install -m 755 "$binary" "$sidecar" "$appdir/usr/bin/"
install -m 644 "$tauri_dir/icons/128x128.png" "$appdir/usr/share/icons/hicolor/128x128/apps/dojo.png"
install -m 644 "$tauri_dir/icons/256x256.png" "$appdir/usr/share/icons/hicolor/256x256/apps/dojo.png"
cat > "$appdir/usr/share/applications/dojo.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Dojo GTK4
Comment=Dojo on GTK 4 and WebKitGTK 6.0 (experimental)
Exec=dojo
Icon=dojo
StartupWMClass=org.unsynclabs.dojo.gtk4
Categories=Education;Development;
Terminal=false
EOF

# The helpers keep their absolute path inside the AppDir, as the Tauri bundler does.
target="$appdir${webkit_dir}"
mkdir -p "$target/injected-bundle"
for helper in WebKitWebProcess WebKitNetworkProcess WebKitGPUProcess; do
  [ -x "$webkit_dir/$helper" ] && install -m 755 "$webkit_dir/$helper" "$target/"
done
install -m 755 "$webkit_dir/injected-bundle/libwebkitgtkinjectedbundle.so" "$target/injected-bundle/"

cp "$tools/AppRun-x86_64" "$appdir/AppRun"
cp "$appdir/usr/share/icons/hicolor/256x256/apps/dojo.png" "$appdir/dojo.png"
ln -sf dojo.png "$appdir/.DirIcon"
ln -sf usr/share/applications/dojo.desktop "$appdir/dojo.desktop"

cd "$work"
NO_STRIP=1 PATH="$tools:$PATH" OUTPUT="$output" ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 DEPLOY_GTK_VERSION=4 \
  "$tools/linuxdeploy-x86_64.AppImage" --appimage-extract-and-run --appdir "$appdir" \
  --executable "$appdir/usr/bin/dojo" \
  --deploy-deps-only "$target" --deploy-deps-only "$target/injected-bundle" \
  --plugin gtk --output appimage

echo "$output"
