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
# The exception headers and libraries from the WASI SDK 33 sysroot, renamed to the
# LiveCodes layout and packed with their licenses (see README.txt inside). Hosted by
# Dojo so learners download about 5 MB instead of the full 124 MB SDK sysroot.
SDK_URL = "https://github.com/UnsyncLabs/dojo-learn/releases/download/cpp-eh-runtime-1/"
SDK_ARCHIVE = "cpp-eh-runtime-wasi-sdk-33.tar.gz"
SDK_RECEIPT = (4892261, "287e6f7c19bb5f3618a97c88cc8fe97db2c0b460dec089b5e8f15db3beac2e56")
SDK_EXTRAS = ("README.txt", "licenses")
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
_cache_lock = threading.Lock()


def cache_dir():
    return data_dir() / "cpp-wasm" / VERSION


def cached(root: Path | None = None) -> bool:
    root = cache_dir() if root is None else root
    return all(wasm_assets.verified(root / name, receipt) for name, receipt in ASSETS.items())


def exnref_cache_dir():
    return cache_dir().with_name(EXNREF_VERSION)


def verified_exnref_sysroot(path: Path, receipt: tuple[int, str] | None = None) -> bool:
    size, digest = EXNREF_SYSROOT_RECEIPT if receipt is None else receipt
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


def _pack_exnref_sysroot(base: Path, runtime: Path, output: BinaryIO, notices: Path | None = None):
    # The runtime archive already uses the final names: replace the base sysroot's
    # C++ headers and libraries with it, and keep its README and licenses aside.
    libraries = {"lib/wasm32-wasi/" + name for name in CXX_LIBRARIES}

    with gzip.GzipFile(filename="", mode="wb", fileobj=output, mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.GNU_FORMAT) as target:
            with tarfile.open(base, "r|gz") as source:
                for member in source:
                    if member.name == CXX_HEADERS or member.name.startswith(CXX_HEADERS + "/") or member.name in libraries:
                        continue
                    _copy_member(source, member, target, member.name)
            with tarfile.open(runtime, "r|gz") as source:
                for member in source:
                    extra = member.name.split("/", 1)[0] in SDK_EXTRAS
                    if member.name == CXX_HEADERS or member.name.startswith(CXX_HEADERS + "/") or member.name in libraries:
                        _copy_member(source, member, target, member.name)
                    elif extra and notices is not None and member.isfile():
                        path = notices / Path(member.name).name
                        path.parent.mkdir(parents=True, exist_ok=True)
                        with source.extractfile(member) as contents:
                            path.write_bytes(contents.read())
                    elif not extra:
                        raise wasm_assets.InvalidAsset(member.name)


def download(exnref: bool = False):
    with _cache_lock:
        wasm_assets.download(cache_dir(), BASE_URL, ASSETS, _download_lock)
        if not exnref:
            return
        target = exnref_cache_dir() / SYSROOT
        if verified_exnref_sysroot(target):
            return
        with TemporaryDirectory(dir=cache_dir().parent) as stage:
            stage = Path(stage)
            wasm_assets.download(stage, SDK_URL, {SDK_ARCHIVE: SDK_RECEIPT}, threading.Lock(), follow_redirects=True)
            bundle = stage / "sysroot.tar.gz"
            with bundle.open("wb") as output:
                _pack_exnref_sysroot(cache_dir() / SYSROOT, stage / SDK_ARCHIVE, output, stage / "notices")
            if not verified_exnref_sysroot(bundle):
                raise wasm_assets.InvalidAsset(SYSROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            for notice in (stage / "notices").glob("*"):
                os.replace(notice, target.parent.parent.parent / notice.name)
            os.replace(bundle, target)


def remove():
    with _cache_lock:
        wasm_assets.remove_cache(cache_dir().parent)
