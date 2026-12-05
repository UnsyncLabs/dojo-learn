# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Download the pinned Pyodide runtime and its offline completion wheels."""

import threading

from servidor import wasm_assets
from servidor.paths import REPO, WEB, data_dir

VERSION = "314.0.8"
BASE_URL = f"https://cdn.jsdelivr.net/pyodide/v{VERSION}/full/"
RUNNER_PREFIX = "/runner/python-wasm/"
DEV_VENDOR = WEB / "vendor" / "pyodide" if REPO else None
ASSETS = {
    "jedi-0.19.2-py2.py3-none-any.whl": (1563101, "14346bd3f7aabb699b9e1223afdfae706f9a391212659d2cbf74c66c715095b4"),
    "parso-0.8.6-py2.py3-none-any.whl": (106894, "6a4e296bc54f0e3489ce61ff9f30e9538dc382bdae10fa6413b34000883385d8"),
    "pyodide-lock.json": (119077, "5dc2fc119108bc148c7457dc86e7675b5c87e1cafd420b9c34c1eaef7b36c010"),
    "pyodide.asm.mjs": (1250259, "22514b8be6980e28a02c8b1d6387ce8dfe666fc4edf8d547cff5dce29ff4d972"),
    "pyodide.asm.wasm": (9597892, "e14d49ceca9b4a0e274ea918f3a898de2d3880b6e5573a6cfe1a2267ecc70329"),
    "pyodide.mjs": (17758, "1bb8cc14f9405aaa7cd4e00c12edd0a8539de9cc026618d6ee5a9663f367dc70"),
    "python_stdlib.zip": (2545550, "2bd3394a145bfbbe5bbc9d9d6ab9136abbb986c6fef6c142b3a2962227aa5c28"),
}
_download_lock = threading.Lock()


def cache_dir():
    return data_dir() / "python-wasm" / VERSION


def available():
    return any(root and all(wasm_assets.verified(root / name, receipt)
                            for name, receipt in ASSETS.items())
               for root in (cache_dir(), DEV_VENDOR))


def download():
    wasm_assets.download(cache_dir(), BASE_URL, ASSETS, _download_lock)


def remove():
    with _download_lock:
        wasm_assets.remove_cache(cache_dir().parent)
