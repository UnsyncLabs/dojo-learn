# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Build the native, target-suffixed PyInstaller sidecar for Tauri."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tomllib
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from urllib.request import urlopen

DESKTOP = Path(__file__).resolve().parent
ROOT = DESKTOP.parent
NAME = "dojo-servidor"
# Windows installs the server as a folder that the app finds in its resources
# (tauri.windows.conf.json). A one-file build unpacks itself into the user's
# temporary folder on every start, which antivirus heuristics often flag.
WINDOWS_FOLDER = DESKTOP / "src-tauri/binaries/servidor-windows"


def native_target():
    host = next(
        line.split()[1] for line in subprocess.check_output(["rustc", "-vV"], text=True).splitlines()
        if line.startswith("host: ")
    )
    machine = platform.machine().lower()
    arch = {"amd64": "x86_64", "arm64": "aarch64"}.get(machine, machine)
    if host.split("-", 1)[0] != arch:
        raise SystemExit(f"Python is {arch} but Rust targets {host}. Use matching native tools.")
    return host


def windows_version_file(directory):
    """Write PyInstaller version info so the Windows executable names Dojo.

    Code signing checks the product name and version of each signed file.
    """
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    numbers = tuple(int(part) for part in version.split(".")[:3]) + (0,)
    strings = {
        "CompanyName": "UnsyncLabs",
        "FileDescription": "Dojo local server",
        "FileVersion": version,
        "InternalName": NAME,
        "LegalCopyright": "Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r). MIT License.",
        "OriginalFilename": f"{NAME}.exe",
        "ProductName": "Dojo",
        "ProductVersion": version,
    }
    entries = ",\n".join(f"          StringStruct({key!r}, {value!r})" for key, value in strings.items())
    path = directory / "version.txt"
    path.write_text(
        f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}),
  kids=[
    StringFileInfo([
      StringTable('040904B0', [
{entries}
      ])
    ]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
""",
        encoding="utf-8",
    )
    return path


def check_locked_keyring(built):
    import secretstorage
    from servidor.launcher import HOST

    # CI runs this in a disposable Secret Service session.
    with closing(secretstorage.dbus_init()) as connection:
        secretstorage.Collection(connection).lock()

    with TemporaryDirectory() as data:
        output_path = Path(data) / "sidecar.log"
        with output_path.open("wb") as output:
            with subprocess.Popen([str(built), "--no-browser", "--port", "0"],
                                  env={**os.environ, "DOJO_DATOS": data},
                                  stdout=output, stderr=output) as server:
                try:
                    deadline = monotonic() + 25
                    while monotonic() < deadline and server.poll() is None:
                        # Read via a separate file descriptor so the sidecar's
                        # writes do not share this process's seek position.
                        if port := server_port(output_path):
                            with urlopen(f"http://{HOST}:{port}/api/ia", timeout=5) as response:
                                if json.load(response)["llavero_estado"] != "locked":
                                    raise RuntimeError("The sidecar did not report a locked keyring.")
                            print("keyring server check: locked")
                            return
                        sleep(0.05)
                    raise RuntimeError("The sidecar did not start with the keyring locked.")
                finally:
                    if server.poll() is None:
                        server.terminate()
                        try:
                            server.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            server.kill()


def server_port(output_path):
    for line in output_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("DOJO_PORT="):
            port = line.removeprefix("DOJO_PORT=")
            if port.isdecimal():
                return int(port)
    return None


def check_keyring(built):
    result = subprocess.check_output([str(built), "--keyring-selftest"], text=True, timeout=45).strip()
    print(result)
    location = "file" if sys.platform == "darwin" else "keyring"
    if result != f"keyring self-test: {location}":
        raise SystemExit("Unexpected packaged keyring storage policy.")
    if sys.platform == "linux":
        check_locked_keyring(built)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-keyring", action="store_true", help="test the system keyring after building")
    args = parser.parse_args()

    web = ROOT / "web"
    if not (web / "dist/app.js").is_file():
        raise SystemExit("Missing web/dist. Run npm ci && npm run build from the project root.")
    required = (
        ROOT / "web/vendor/codemirror/codemirror.js",
        ROOT / "web/vendor/LICENSES/CodeMirror.txt",
        ROOT / "web/vendor/katex/katex.min.js",
        ROOT / "web/vendor/LICENSES/KaTeX.txt",
        ROOT / "web/runner/pdf-view.html",
        ROOT / "ejemplos/rutas/python-start/ruta.yaml",
    )
    for file in required:
        if not file.is_file():
            raise SystemExit(f"Missing {file.relative_to(ROOT)}. See the desktop build instructions.")

    target = native_target()
    windows = sys.platform == "win32"
    if windows:
        output = WINDOWS_FOLDER
    else:
        output = DESKTOP / "src-tauri/binaries" / f"{NAME}-{target}"
    output.parent.mkdir(parents=True, exist_ok=True)
    keyring_args = ["--copy-metadata", "keyring", "--collect-submodules", "keyring.backends"]
    if windows:
        keyring_args += ["--collect-submodules", "win32ctypes"]
    with TemporaryDirectory(prefix="build-", dir=output.parent) as directory:
        build = Path(directory)
        if windows:
            keyring_args += ["--version-file", str(windows_version_file(build))]
        # One file elsewhere keeps the executable and data together for Tauri.
        layout = ["--onedir"] if windows else ["--onefile"]
        subprocess.run(
            [
                sys.executable, "-m", "PyInstaller", *layout, "--console", "--noupx",
                "--name", NAME, "--paths", str(ROOT),
                "--distpath", str(build / "dist"), "--workpath", str(build / "work"),
                "--specpath", str(build),
                "--copy-metadata", "dojo-learn",
                *keyring_args,
                "--hidden-import", "servidor.app",
                "--hidden-import", "uvicorn.logging",
                "--hidden-import", "uvicorn.lifespan.on",
                "--hidden-import", "uvicorn.loops.auto",
                "--hidden-import", "uvicorn.protocols.http.auto",
                "--hidden-import", "uvicorn.protocols.websockets.auto",
                "--add-data", f"{web / 'index.html'}:servidor/web_assets",
                "--add-data", f"{web / 'styles.css'}:servidor/web_assets",
                "--add-data", f"{web / 'i18n'}:servidor/web_assets/i18n",
                "--add-data", f"{web / 'assets'}:servidor/web_assets/assets",
                "--add-data", f"{web / 'runner' / 'runner.html'}:servidor/web_assets/runner",
                "--add-data", f"{web / 'runner' / 'pdf-view.html'}:servidor/web_assets/runner",
                "--add-data", f"{web / 'runner' / 'pdf-view.css'}:servidor/web_assets/runner",
                "--add-data", f"{web / 'dist'}:servidor/web_assets/dist",
                "--add-data", f"{web / 'vendor/codemirror'}:servidor/web_assets/vendor/codemirror",
                "--add-data", f"{web / 'vendor/LICENSES/CodeMirror.txt'}:servidor/web_assets/vendor/LICENSES",
                "--add-data", f"{web / 'vendor/katex'}:servidor/web_assets/vendor/katex",
                "--add-data", f"{web / 'vendor/LICENSES/KaTeX.txt'}:servidor/web_assets/vendor/LICENSES",
                "--add-data", f"{ROOT / 'ejemplos'}:servidor/examples",
                "--add-data", f"{ROOT / 'LICENSE'}:.",
                "--add-data", f"{ROOT / 'THIRD_PARTY.md'}:.",
                str(DESKTOP / "sidecar.py"),
            ],
            cwd=ROOT,
            check=True,
        )
        built = build / "dist" / NAME / f"{NAME}.exe" if windows else build / "dist" / NAME
        if args.check_keyring:
            check_keyring(built)
        # Keep the last complete sidecar if the build fails.
        if windows:
            shutil.rmtree(output, ignore_errors=True)
            os.replace(built.parent, output)
        else:
            os.replace(built, output)
    print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
