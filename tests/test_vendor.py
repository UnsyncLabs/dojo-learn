# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import base64
from hashlib import sha256, sha512
from io import BytesIO
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
from zipfile import ZipFile

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "herramientas/descargar_vendor.sh"


def make_tar(path, files):
    with tarfile.open(path, "w:gz") as archive:
        for name, content in files.items():
            entry = tarfile.TarInfo(f"package/{name}")
            entry.size = len(content)
            archive.addfile(entry, BytesIO(content))
    return base64.b64encode(sha512(path.read_bytes()).digest()).decode("ascii")


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("bash") or not shutil.which("openssl"),
                    reason="the offline downloader fixture needs POSIX Bash and OpenSSL")
@pytest.mark.parametrize("npm_pyodide_license", (True, False))
def test_vendor_download_keeps_license_texts(tmp_path, monkeypatch, npm_pyodide_license):
    downloads = tmp_path / "downloads"
    downloads.mkdir()
    source = SCRIPT.read_text(encoding="utf-8")
    pyodide_version = re.search(r'PYODIDE_VER="([^"]+)"', source)[1]
    cm_version = re.search(r'CM_VER="([^"]+)"', source)[1]
    katex_version = re.search(r'KATEX_VER="([^"]+)"', source)[1]
    licenses = {name: f"{name} test license\n".encode()
                for name in ("Pyodide", "CodeMirror", "KaTeX", "jedi", "parso")}
    wheels = {}
    for package, member in (("jedi", "LICENSE.txt"), ("parso", "licenses/LICENSE.txt")):
        wheel = downloads / f"{package}-1-py3-none-any.whl"
        with ZipFile(wheel, "w") as archive:
            archive.writestr(f"{package}-1.dist-info/{member}", licenses[package])
            archive.writestr(f"{package}/vendor/LICENSE.txt", "A different license.")
        wheels[package] = {"file_name": wheel.name, "sha256": sha256(wheel.read_bytes()).hexdigest()}

    pyodide = dict.fromkeys(
        ("pyodide.js", "pyodide.mjs", "pyodide.asm.wasm", "python_stdlib.zip"), b"asset",
    )
    pyodide["pyodide-lock.json"] = json.dumps({"packages": wheels}).encode()
    if npm_pyodide_license:
        pyodide["LICENSE"] = licenses["Pyodide"]
    else:
        (downloads / "LICENSE").write_bytes(licenses["Pyodide"])
    cm = dict.fromkeys(
        ("lib/codemirror.js", "lib/codemirror.css", "mode/python/python.js", "mode/rust/rust.js",
         "mode/clike/clike.js", "addon/mode/simple.js", "addon/edit/matchbrackets.js", "addon/hint/show-hint.js",
         "addon/hint/show-hint.css", "theme/material-darker.css"), b"asset",
    )
    cm["LICENSE"] = licenses["CodeMirror"]
    katex = dict.fromkeys(("dist/katex.min.js", "dist/katex.min.css", "dist/contrib/mhchem.min.js",
                           "dist/fonts/KaTeX_Main-Regular.woff2"), b"asset")
    katex["LICENSE"] = licenses["KaTeX"]
    for name, digest in (
        ("PYODIDE", make_tar(downloads / f"pyodide-{pyodide_version}.tgz", pyodide)),
        ("CM", make_tar(downloads / f"codemirror-{cm_version}.tgz", cm)),
        ("KATEX", make_tar(downloads / f"katex-{katex_version}.tgz", katex)),
    ):
        source = re.sub(rf'{name}_SHA="[^"]+"', f'{name}_SHA="{digest}"', source)

    script = tmp_path / "herramientas" / SCRIPT.name
    script.parent.mkdir()
    script.write_text(source, encoding="utf-8")
    (tmp_path / "web").mkdir()
    curl = downloads / "curl"
    curl.write_text('#!/usr/bin/env bash\ncp "$DOJO_TEST_DOWNLOADS/${2##*/}" "$4"\n', encoding="utf-8")
    curl.chmod(0o700)
    monkeypatch.setenv("PATH", str(downloads), prepend=os.pathsep)
    monkeypatch.setenv("DOJO_TEST_DOWNLOADS", str(downloads))
    monkeypatch.setenv("DOJO_VENDOR_PYTHON", sys.executable)

    subprocess.run(["bash", str(script)], check=True, timeout=20)
    assert (tmp_path / "web/vendor/codemirror/clike.js").is_file()
    assert (tmp_path / "web/vendor/katex/mhchem.min.js").is_file()
    assert (tmp_path / "web/vendor/katex/fonts/KaTeX_Main-Regular.woff2").is_file()
    dest = tmp_path / "web/vendor/LICENSES"
    assert {file.stem: file.read_bytes() for file in dest.iterdir()} == licenses
