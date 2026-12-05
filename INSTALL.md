<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Install Dojo

[Leer en español](INSTALL.es.md) · [Dojo README](README.md)

Unsent drafts and chat may be lost when you close the desktop app. Your progress is saved.

## Windows

1. Open [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases), expand **Assets** and download either the 64-bit `-setup.exe` or the `.msi`.
2. Double-click the installer. If SmartScreen says **Windows protected your PC**, check that you downloaded it from Dojo Releases. The first installers are unsigned. Select **More info → Run anyway** if Windows offers that option.
3. Finish the installer and open **Dojo** from the Start menu. Choose **Python from Zero** to start.

## macOS

1. Open the Apple menu and choose **About This Mac**. A Mac with an Apple chip such as M1 needs the Apple Silicon build. A Mac with an Intel processor needs the Intel build.
2. Open [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases), expand **Assets** and download the matching `.dmg`.
3. Open the disk image, drag **Dojo** into **Applications** and open it from that folder.
4. If Gatekeeper blocks the unsigned app, check that it came from Dojo Releases. In **Applications**, right-click **Dojo → Open** and confirm if that option appears. If macOS still blocks it, attempt to open it once, then go to **System Settings → Privacy & Security → Open Anyway** beside the Dojo warning and confirm. [Apple's guide](https://support.apple.com/en-us/102445)

## Linux

1. Open [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases), expand **Assets** and download the x86-64 `.AppImage`.
2. In your file manager, right-click the download and open **Properties → Permissions**. Enable **Allow executing file as program** or the equivalent option.
3. Double-click the AppImage. If your system reports a FUSE error, install the FUSE compatibility package recommended by your distribution or use [browser mode](README.md#for-developers).

## Terminal command

Open **Settings → Connect terminal** in the app once.

- **Windows desktop app.** Select **Install the dojo command**. This creates `dojo.cmd` in your user WindowsApps folder. The same settings let you remove it.
- **macOS desktop app.** Install the command if Settings offers that option. Otherwise, copy the command shown in Settings and use it in place of `dojo`.
- **Source checkout or Linux.** Follow the [browser-mode setup](README.md#for-developers) to install `dojo` in a virtual environment. For a server launched directly from a checkout with `./dojo.sh`, set `DOJO_DATOS` to the checkout's `datos` directory in the client terminal, or set both to the same data directory.

Run `dojo bajar <challenge-id>` (the ID is in the exercise URL after `#reto=`), then run `dojo probar <challenge-id>` from the same parent directory. Keep the app open to download exercises. Keep it open while checking on Windows and macOS, where the command uses the available in-app runners. On Linux with Bubblewrap and `prlimit`, checking can run offline. Open Dojo and rerun a passing check to save offline progress.

The app and the command share `terminal.json` in the Dojo data folder. Keep that file private.

## Rust exercises

On Linux, Rust exercises need a Rust compiler that supports edition 2024 (Rust 1.85 or later), a system linker, Bubblewrap and `prlimit` (from util-linux). Dojo shows what's missing on the welcome screen. On Linux, install the missing tools through your distribution. If your distribution's Rust compiler is too old, use the [official Rust installer](https://www.rust-lang.org/tools/install). Reopen Dojo after installing the tools and select **Retry** in the Rust exercise.

On Windows x64, Dojo offers the Rust compiler and WASI standard library as an on-demand download (about 100 MB). Compiling requires working Windows AppContainer isolation. Dojo runs the resulting WASI modules in its browser worker. On macOS, you can read the Rust lessons and save progress. Use Windows x64 or Linux for the Rust exercises.

## C++ and Java exercises

On Windows and macOS, Dojo offers C++ and Java as on-demand downloads. On Linux, Dojo uses the native runners when the tools are available and offers the downloads otherwise. The native runners need Bubblewrap and `prlimit` (util-linux). C++ uses g++ or clang++. Java requires a JDK 17 or newer and runs a public class named `Main`.

- On Arch, run `sudo pacman -S bubblewrap util-linux gcc jdk-openjdk`
- On Debian/Ubuntu, run `sudo apt install bubblewrap util-linux g++ openjdk-17-jdk`
- On Fedora, run `sudo dnf install bubblewrap util-linux gcc-c++ java-17-openjdk-devel`

Dojo also looks for Java through `JAVA_HOME`, the system path, mise, SDKMAN and common Temurin install locations. To see which JDK it found, run `python herramientas/doctor.py --lang en` from a source checkout.

## Importing EPUB, Markdown, and HTML

Dojo imports DRM-free EPUB, Markdown, HTML, and ZIP collections of Markdown or HTML on Windows, macOS, and Linux. These imports need no extra tools or AI provider.

## PDF import and generated challenges

To import a PDF on Windows, macOS or Linux, [connect AI](README.md#connect-ai) and download the PDF reader (about 1.9 MB) when prompted. You can also download or remove it in Settings. Generating challenges requires AI and working isolation on Linux. The included courses are available without these extras.

## Update Dojo

Download the new installer from [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases). Run the installer on Windows, replace the app in **Applications** on macOS or replace the AppImage on Linux. Your progress and books are stored in a separate local data folder.
