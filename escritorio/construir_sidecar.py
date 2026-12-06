# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Build the native, target-suffixed PyInstaller sidecar for Tauri."""

import argparse
import os
import platform
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

DESKTOP = Path(__file__).resolve().parent
ROOT = DESKTOP.parent
NAME = "dojo-servidor"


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-keyring", action="store_true", help="report the frozen backend after building")
    args = parser.parse_args()

    web = ROOT / "web"
    if not (web / "dist/app.js").is_file():
        raise SystemExit("Missing web/dist. Run npm ci && npm run build from the project root.")
    required = (
        ROOT / "web/vendor/codemirror/codemirror.js",
        ROOT / "web/vendor/LICENSES/CodeMirror.txt",
        ROOT / "ejemplos/rutas/python-start/ruta.yaml",
    )
    for file in required:
        if not file.is_file():
            raise SystemExit(f"Missing {file.relative_to(ROOT)}. See the desktop build instructions.")

    target = native_target()
    extension = ".exe" if sys.platform == "win32" else ""
    output = DESKTOP / "src-tauri/binaries" / f"{NAME}-{target}{extension}"
    output.parent.mkdir(parents=True, exist_ok=True)
    keyring_args = ["--copy-metadata", "keyring", "--collect-submodules", "keyring.backends"]
    if sys.platform == "win32":
        keyring_args += ["--collect-submodules", "win32ctypes"]
    with TemporaryDirectory(prefix="build-", dir=output.parent) as directory:
        build = Path(directory)
        # Keeps the executable and data together for Tauri on every platform.
        subprocess.run(
            [
                sys.executable, "-m", "PyInstaller", "--onefile", "--console", "--noupx",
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
                "--add-data", f"{web / 'dist'}:servidor/web_assets/dist",
                "--add-data", f"{web / 'vendor/codemirror'}:servidor/web_assets/vendor/codemirror",
                "--add-data", f"{web / 'vendor/LICENSES/CodeMirror.txt'}:servidor/web_assets/vendor/LICENSES",
                "--add-data", f"{ROOT / 'ejemplos'}:servidor/examples",
                "--add-data", f"{ROOT / 'LICENSE'}:.",
                "--add-data", f"{ROOT / 'THIRD_PARTY.md'}:.",
                str(DESKTOP / "sidecar.py"),
            ],
            cwd=ROOT,
            check=True,
        )
        built = build / "dist" / f"{NAME}{extension}"
        if args.check_keyring:
            report = subprocess.check_output([str(built), "--keyring-backend"], text=True, timeout=60).strip()
            print(report)
            expected = {
                "win32": {"keyring backend: keyring.backends.Windows.WinVaultKeyring; storage: keyring"},
                "darwin": {"keyring backend: keyring.backends.macOS.Keyring; storage: file"},
                "linux": {
                    "keyring backend: keyring.backends.SecretService.Keyring; storage: keyring",
                    "keyring backend: keyring.backends.libsecret.Keyring; storage: keyring",
                    "keyring backend: keyring.backends.chainer.ChainerBackend; storage: keyring",
                    "keyring backend: keyring.backends.fail.Keyring; storage: file",
                },
            }
            if report not in expected[sys.platform]:
                raise SystemExit("Unexpected packaged keyring backend or storage policy.")
        # Keep the last complete sidecar if the build fails.
        os.replace(built, output)
    print(output.relative_to(ROOT))


if __name__ == "__main__":
    main()
