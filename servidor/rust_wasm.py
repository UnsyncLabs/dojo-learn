# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Install the pinned Windows Rust compiler and produce WASI modules."""

import ntpath
import platform
import shutil
import stat
import sys
import tarfile
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory
from threading import Lock, RLock

from servidor import ejecutor, runner_rust, wasm_assets
from servidor.ia.errors import ErrorIA
from servidor.paths import data_dir

VERSION = "1.100.1"
BASE_URL = "https://static.rust-lang.org/dist/2026-11-27/"
HOST = "x86_64-pc-windows-msvc"
TARGET = "wasm32-wasip1"
RUSTC = f"rustc-{VERSION}-{HOST}"
RUST_STD = f"rust-std-{VERSION}-{TARGET}"
ASSETS = {
    RUSTC + ".tar.xz": (77_822_808, "89d7f3846c892f5c025dfbb8b9a0291895cf51c80441b9e9e4a1139b7218ea6c"),
    RUST_STD + ".tar.xz": (24_412_436, "e5510b89296c6a546228f5b7355226774cb25591109682249b649215e844760f"),
}
COMPILER = Path("bin/rustc.exe")
LINKER = Path("lib/rustlib") / HOST / "bin"
TARGET_LIB = Path("lib/rustlib") / TARGET / "lib"
NOTICE_FILES = {"LICENSE-APACHE", "LICENSE-MIT", "COPYRIGHT"}
windows_reserved = getattr(ntpath, "isreserved", lambda part: PureWindowsPath(part).is_reserved())
MAX_WASM = 8 * 1024 * 1024
WORKSPACE_RIGHTS = "0x1201ff"  # FILE_WORK plus FILE_DELETE_CHILD.
_install_lock = RLock()
_compile_lock = Lock()


def supported():
    return sys.platform == "win32" and platform.machine().lower() in ("amd64", "x86_64")


def cache_dir():
    return data_dir() / "rust-wasm" / VERSION


def complete(root):
    return (root / COMPILER).is_file() and (root / LINKER / "rust-lld.exe").is_file() and (
        root / LINKER / "gcc-ld" / "wasm-ld.exe").is_file() and (
        root / TARGET_LIB / "self-contained" / "libc.a").is_file() and any(
        (root / TARGET_LIB).glob("libstd-*.rlib")) and any((root / "bin").glob("rustc_driver-*.dll"))


def cached():
    return complete(cache_dir())


def extract(archive, component, destination):
    root = archive.name.removesuffix(".tar.xz")
    with tarfile.open(archive, "r|xz") as source:
        for member in source:
            parts = member.name.split("/")
            if (parts[0] != root or not (member.isfile() or member.isdir())
                    or any(part in ("", ".", "..") or part.endswith((" ", "."))
                           or any(char in part for char in '\\:<>|"*?')
                           or windows_reserved(part) for part in parts)):
                raise wasm_assets.InvalidAsset(archive.name)
            if member.isdir():
                continue
            relative = Path(*parts[2:])
            if len(parts) == 2 and parts[1] in NOTICE_FILES:
                target = destination / "licenses" / component / parts[1]
            elif len(parts) > 2 and parts[1] == component:
                if component == "rustc":
                    notices = Path("share/doc/rust")
                    if relative.is_relative_to(notices):
                        target = destination / "licenses" / component / relative.relative_to(notices)
                    elif (relative == COMPILER or (relative.parent == COMPILER.parent and relative.suffix == ".dll")
                          or (relative.is_relative_to(LINKER) and relative.suffix == ".exe")):
                        target = destination / relative
                    else:
                        continue
                elif relative.is_relative_to(TARGET_LIB):
                    target = destination / relative
                else:
                    continue
            else:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with source.extractfile(member) as data, target.open("xb") as output:
                shutil.copyfileobj(data, output)


def allow_compiler_reads(root):
    if sys.platform == "win32":
        from servidor.ia import appcontainer
        # The version directory contains only verified, publicly distributed files.
        # AppContainer tokens can read and execute them, but cannot change them.
        appcontainer.permissions(root, appcontainer.owner_sid(root), "S-1-15-2-1",
                                 appcontainer.FILE_READ_EXECUTE, inherit=appcontainer.FILE_READ_EXECUTE)


def download():
    with _install_lock:
        root = cache_dir()
        if complete(root):
            return
        root.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=".install-", dir=root.parent) as temporary:
            stage = Path(temporary)
            archives = stage / "archives"
            toolchain = stage / "toolchain"
            wasm_assets.download(archives, BASE_URL, ASSETS, _install_lock)
            extract(archives / (RUSTC + ".tar.xz"), "rustc", toolchain)
            extract(archives / (RUST_STD + ".tar.xz"), "rust-std-" + TARGET, toolchain)
            if not complete(toolchain):
                raise wasm_assets.InvalidAsset("incomplete Rust toolchain")
            allow_compiler_reads(toolchain)
            try:
                toolchain.rename(root)
            except OSError:
                # A separate Dojo process may have published the same version.
                if not complete(root):
                    raise


def remove():
    with _install_lock:
        wasm_assets.remove_cache(cache_dir().parent)


def compile_code(code, *, cancelled=None, timeout=runner_rust.COMPILE_TIME):
    if not supported() or not cached():
        raise runner_rust.Unavailable("Rust WASI toolchain is unavailable")
    if cancelled is not None and cancelled.is_set():
        raise InterruptedError
    if not _compile_lock.acquire(blocking=False):
        raise runner_rust.Busy("Rust compiler is busy")
    try:
        return compile_in_container(code, cache_dir(), timeout, cancelled)
    finally:
        _compile_lock.release()


def compile_in_container(code, toolchain, timeout, cancelled):
    from servidor.ia import appcontainer

    compiler = toolchain / COMPILER
    with (
        TemporaryDirectory(prefix="dojo-rust-wasi-") as temporary,
        appcontainer.container(network=False) as capabilities,
    ):
        root = Path(temporary).resolve()
        workspace = root / "workspace"
        workspace.mkdir()
        source = workspace / "main.rs"
        source.write_text(code, encoding="utf-8", newline="\n")
        sid = appcontainer.sid_text(capabilities.sid)
        owner = appcontainer.owner_sid(root)
        appcontainer.permissions(root, owner, sid, appcontainer.FILE_READ_EXECUTE)
        # rust-lld writes main.wasm through a temporary file that it renames, which
        # needs FILE_DELETE_CHILD on the folder. The workspace is private to this
        # compilation and is removed afterwards.
        appcontainer.permissions(workspace, owner, sid, WORKSPACE_RIGHTS,
                                 inherit=appcontainer.FILE_WORK_AND_DELETE, low=True)
        env = appcontainer.container_environment(root)
        # The WASI worker requires a declared memory maximum before instantiation.
        args = ["--edition", "2021", "--target", TARGET, "-C", "opt-level=1", "-C", "debuginfo=0",
                "-C", "link-arg=--max-memory=67108864", "-C", "link-arg=--verbose", "--remap-path-prefix", f"{workspace}=.", "main.rs", "-o", "main.wasm"]
        try:
            status, stderr = appcontainer.capture(compiler, args, workspace, env, None, timeout,
                                                  capabilities, None, merge_errors=True,
                                                  memory_limit=1024**3, cancelled=cancelled,
                                                  output_limit=ejecutor.OUTPUT_LIMIT)
        except TimeoutError:
            return None, runner_rust.case_result(ejecutor.Result("", "", 1, False, True))
        except ErrorIA:
            return None, runner_rust.case_result(ejecutor.Result("", "", 1, True, False))
        if status in (0xC0000135, 0xC000007B):
            raise runner_rust.Unavailable("Windows could not load a Rust compiler dependency")
        if status:
            return None, runner_rust.case_result(ejecutor.Result("", stderr.decode("utf-8", "replace"),
                                                                 status, False, False))
        # The job has exited. Only accept a regular local file with one link, and
        # never pass a child-controlled path or arbitrary file to the browser.
        output = workspace / "main.wasm"
        try:
            info = output.lstat()
        except FileNotFoundError:
            info = None
        if (info and stat.S_ISREG(info.st_mode)
                and not (info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
                and info.st_nlink == 1 and 8 <= info.st_size <= MAX_WASM):
            module = output.read_bytes()
            if module.startswith(b"\0asm\x01\0\0\0"):
                return module, None
        return None, {"codigo": "rust_compile", "stderr": "", "cortada": False, "agotado": False}
