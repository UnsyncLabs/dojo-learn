# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Download the pinned C++ toolchain into the local data directory."""

import gzip
import hashlib
import os
import tarfile
import threading
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO

from servidor import wasm_assets
from servidor.paths import data_dir

VERSION = "0.3.0"
BASE_URL = f"https://cdn.jsdelivr.net/npm/@live-codes/clang-wasm@{VERSION}/"
RUNNER_PREFIX = f"/runner/cpp-wasm/{VERSION}/"
EXNREF_VERSION = f"{VERSION}-eh.1"
EXNREF_RUNNER_PREFIX = f"/runner/cpp-wasm/{EXNREF_VERSION}/"
SYSROOT = "assets/bin/sysroot.tar.gz"
SDK_URL = "https://github.com/WebAssembly/wasi-sdk/releases/download/wasi-sdk-33/"
SDK_ARCHIVE = "wasi-sysroot-33.0%2Bm.tar.gz"
SDK_RECEIPT = (124253494, "063bc1b56582b9923e08ac9b89e58789618d851763f01530b3ff20b9e5df0ca3")
# Hash the canonical tar so the gzip encoder version does not affect verification.
EXNREF_SYSROOT_RECEIPT = (28211200, "17ffb24dc5ef8ff2ab7e88bc72bcaea06ee1265e65e2b920993f77b950266344")
CXX_HEADERS = "include/c++/v1"
CXX_LIBRARIES = ("libc++.a", "libc++abi.a", "libunwind.a")
# The receipts are for the exact files in the 0.3.0 npm tarball.
ASSETS = {
    "assets/runtime-manifest.v1.json": (876, "1420808d0391ff2d8a2fdf2a9f6bbce8f728e06b1ed1651029ed80b226101444"),
    "assets/bin/clang.wasm.gz": (15721977, "b1174438d9a67b7ff11e623541b9a0572c024a9e798084b9b021dd9da2da0874"),
    "assets/bin/lld.wasm.gz": (7837837, "f842a9b5df3c6d326f0260bfd313c11c2e22bc8b8ae0387deede9a4af55779cd"),
    "assets/bin/memfs.wasm.gz": (38702, "cbca9e27ceafbca840603a39fc71e4f83bfb085237c8eab84fd0401ac76806c7"),
    SYSROOT: (5401380, "195e8083bace1baf86014f134a210db354cd77825988eaac7d262161cf496c4f"),
    "LICENSE": (1505, "cccf6b6fdb3dc9d59be406ad89f05b44aa54a233f75ebc302aee6f6563f2f617"),
    "THIRD-PARTY-NOTICES.md": (6443, "3fcb0bb5521ed2a4e769794a2c27413b62f3f7a2decb11e395a7e484eadb6ae2"),
}
_download_lock = threading.Lock()
_exnref_download_lock = threading.Lock()


def cache_dir():
    return data_dir() / "cpp-wasm" / VERSION


def cached(root: Path | None = None) -> bool:
    root = cache_dir() if root is None else root
    return all(wasm_assets.verified(root / name, receipt) for name, receipt in ASSETS.items())


def exnref_cache_dir():
    return cache_dir().with_name(EXNREF_VERSION)


def verified_exnref_sysroot(path: Path) -> bool:
    size, digest = EXNREF_SYSROOT_RECEIPT
    try:
        with gzip.open(path, "rb") as source:
            remaining = size
            hasher = hashlib.sha256()
            while chunk := source.read(min(remaining + 1, 64 * 1024)):
                remaining -= len(chunk)
                if remaining < 0:
                    return False
                hasher.update(chunk)
            return remaining == 0 and hasher.hexdigest() == digest
    except (OSError, EOFError, zlib.error):
        return False


def exnref_cached() -> bool:
    return cached() and verified_exnref_sysroot(exnref_cache_dir() / SYSROOT)


def _copy_member(source, member, target, name):
    # Both source archives are pinned. Copy contents and keep the tar metadata
    # independent of the host OS and of the packaging timestamps.
    if not (member.isfile() or member.isdir()):
        raise wasm_assets.InvalidAsset(member.name)
    entry = tarfile.TarInfo(name)
    entry.type = member.type
    entry.size = member.size
    if member.isdir():
        entry.mode = 0o755
        target.addfile(entry)
    else:
        with source.extractfile(member) as contents:
            target.addfile(entry, contents)


def _pack_exnref_sysroot(base: Path, sdk: Path, output: BinaryIO):
    upstream = "wasi-sysroot-33.0+m"
    headers = upstream + "/include/wasm32-wasip1/eh/c++/v1"
    libdir = "lib/wasm32-wasi/"
    libraries = {libdir + name for name in CXX_LIBRARIES}
    sdk_libraries = {upstream + "/lib/wasm32-wasip1/eh/" + name: libdir + name for name in CXX_LIBRARIES}

    with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.GNU_FORMAT) as target:
            with tarfile.open(base, "r|gz") as source:
                for member in source:
                    if member.name == CXX_HEADERS or member.name.startswith(CXX_HEADERS + "/") or member.name in libraries:
                        continue
                    _copy_member(source, member, target, member.name)
            with tarfile.open(sdk, "r|gz") as source:
                for member in source:
                    if member.name == headers or member.name.startswith(headers + "/"):
                        _copy_member(source, member, target, CXX_HEADERS + member.name[len(headers):])
                    elif member.name in sdk_libraries:
                        _copy_member(source, member, target, sdk_libraries[member.name])


def download(exnref: bool = False):
    wasm_assets.download(cache_dir(), BASE_URL, ASSETS, _download_lock)
    if not exnref:
        return
    target = exnref_cache_dir() / SYSROOT
    with _exnref_download_lock:
        if verified_exnref_sysroot(target):
            return
        with TemporaryDirectory(dir=cache_dir().parent) as stage:
            stage = Path(stage)
            wasm_assets.download(stage, SDK_URL, {SDK_ARCHIVE: SDK_RECEIPT}, threading.Lock(), follow_redirects=True)
            bundle = stage / "sysroot.tar.gz"
            with bundle.open("wb") as output:
                _pack_exnref_sysroot(cache_dir() / SYSROOT, stage / SDK_ARCHIVE, output)
            if not verified_exnref_sysroot(bundle):
                raise wasm_assets.InvalidAsset(SYSROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(bundle, target)
