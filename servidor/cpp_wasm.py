# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Download the pinned C++ toolchain into the local data directory."""

import threading
from pathlib import Path

from servidor import wasm_assets
from servidor.paths import data_dir

VERSION = "0.3.0"
BASE_URL = f"https://cdn.jsdelivr.net/npm/@live-codes/clang-wasm@{VERSION}/"
RUNNER_PREFIX = f"/runner/cpp-wasm/{VERSION}/"
# The receipts are for the exact files in the 0.3.0 npm tarball.
ASSETS = {
    "assets/runtime-manifest.v1.json": (876, "1420808d0391ff2d8a2fdf2a9f6bbce8f728e06b1ed1651029ed80b226101444"),
    "assets/bin/clang.wasm.gz": (15721977, "b1174438d9a67b7ff11e623541b9a0572c024a9e798084b9b021dd9da2da0874"),
    "assets/bin/lld.wasm.gz": (7837837, "f842a9b5df3c6d326f0260bfd313c11c2e22bc8b8ae0387deede9a4af55779cd"),
    "assets/bin/memfs.wasm.gz": (38702, "cbca9e27ceafbca840603a39fc71e4f83bfb085237c8eab84fd0401ac76806c7"),
    "assets/bin/sysroot.tar.gz": (5401380, "195e8083bace1baf86014f134a210db354cd77825988eaac7d262161cf496c4f"),
    "LICENSE": (1505, "cccf6b6fdb3dc9d59be406ad89f05b44aa54a233f75ebc302aee6f6563f2f617"),
    "THIRD-PARTY-NOTICES.md": (6443, "3fcb0bb5521ed2a4e769794a2c27413b62f3f7a2decb11e395a7e484eadb6ae2"),
}
_download_lock = threading.Lock()


def cache_dir():
    return data_dir() / "cpp-wasm" / VERSION


def cached(root: Path | None = None) -> bool:
    root = cache_dir() if root is None else root
    return all(wasm_assets.verified(root / name, receipt) for name, receipt in ASSETS.items())


def download():
    wasm_assets.download(cache_dir(), BASE_URL, ASSETS, _download_lock)
