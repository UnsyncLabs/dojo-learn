# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Verify and install pinned files for the browser toolchains."""

import hashlib
import os
import shutil
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from time import monotonic

import httpx


_verification_lock = Lock()


class InvalidAsset(ValueError):
    """A download does not match the pinned receipt."""


def verified(path: Path, receipt: tuple[int, str]) -> bool:
    size, digest = receipt
    try:
        if path.stat().st_size != size:
            return False
        with path.open("rb") as source:
            return hashlib.file_digest(source, "sha256").hexdigest() == digest
    except OSError:
        return False


def _file_stamp(path: Path):
    stat = path.stat()
    return stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_dev, stat.st_ino


@lru_cache(maxsize=128)
def _verified_at_stamp(path, receipt, stamp, verify):
    return verify(path, receipt) and stamp == _file_stamp(path)


def verified_for_serving(path, receipt, verify=verified):
    try:
        with _verification_lock:
            return _verified_at_stamp(path, receipt, _file_stamp(path), verify)
    except OSError:
        return False


def cache_size(root):
    # The cache can be removed while the app polls its status. os.walk skips
    # folders that disappear mid-walk; Path.rglob raised and the API answered 500.
    total = 0
    for folder, _, files in os.walk(root):
        for name in files:
            try:
                total += os.stat(os.path.join(folder, name), follow_symlinks=False).st_size
            except FileNotFoundError:
                continue
    return total


def remove_cache(root):
    try:
        shutil.rmtree(root)
    except FileNotFoundError:
        if root.exists():
            raise


def download(root: Path, base_url: str, assets: dict[str, tuple[int, str]], lock, *, follow_redirects=False):
    with lock:
        missing = [name for name, receipt in assets.items() if not verified(root / name, receipt)]
        if not missing:
            return
        root.parent.mkdir(parents=True, exist_ok=True)
        deadline = monotonic() + 120
        with TemporaryDirectory(dir=root.parent) as stage, httpx.Client(timeout=15) as client:
            for name in missing:
                size, digest = assets[name]
                target = Path(stage) / name
                target.parent.mkdir(parents=True, exist_ok=True)
                received = 0
                hasher = hashlib.sha256()
                with client.stream("GET", base_url + name, headers={"Accept-Encoding": "identity"},
                                   follow_redirects=follow_redirects) as response:
                    response.raise_for_status()
                    with target.open("wb") as output:
                        for chunk in response.iter_bytes(chunk_size=64 * 1024):
                            received += len(chunk)
                            if received > size or monotonic() > deadline:
                                raise InvalidAsset(name)
                            hasher.update(chunk)
                            output.write(chunk)
                if received != size or hasher.hexdigest() != digest:
                    raise InvalidAsset(name)
            for name in missing:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                os.replace(Path(stage) / name, target)
