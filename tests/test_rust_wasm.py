# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import hashlib
import io
import tarfile

import httpx
import pytest

from servidor import rust_wasm, wasm_assets


def archive(files):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz") as bundle:
        for name, contents in files.items():
            entry = tarfile.TarInfo(name)
            if contents is None:
                entry.type = tarfile.SYMTYPE
                entry.linkname = "elsewhere"
                bundle.addfile(entry)
            else:
                entry.size = len(contents)
                bundle.addfile(entry, io.BytesIO(contents))
    return buffer.getvalue()


@pytest.fixture
def rust_assets(tmp_path, monkeypatch):
    fake_rustc = {
        rust_wasm.RUSTC + "/rustc/" + path: b"fixture" for path in (
            "bin/rustc.exe", "bin/rustc_driver-test.dll",
            (rust_wasm.LINKER / "rust-lld.exe").as_posix(),
            (rust_wasm.LINKER / "gcc-ld/wasm-ld.exe").as_posix(),
        )
    }
    fake_rustc[rust_wasm.RUSTC + "/LICENSE-MIT"] = b"MIT"
    files = {
        rust_wasm.RUSTC + ".tar.xz": archive(fake_rustc),
        rust_wasm.RUST_STD + ".tar.xz": archive({
            f"{rust_wasm.RUST_STD}/rust-std-{rust_wasm.TARGET}/{rust_wasm.TARGET_LIB.as_posix()}/{item}": b"std"
            for item in ("self-contained/libc.a", "libstd-test.rlib")
        }),
    }
    requests = []

    def serve(request):
        requests.append(request)
        return httpx.Response(200, content=files[request.url.path.rsplit("/", 1)[-1]])

    client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: client(transport=httpx.MockTransport(serve), **kwargs))
    monkeypatch.setattr(rust_wasm, "data_dir", lambda: tmp_path)
    monkeypatch.setattr(rust_wasm, "allow_compiler_reads", lambda root: None)
    monkeypatch.setattr(rust_wasm, "ASSETS", {
        name: (len(data), hashlib.sha256(data).hexdigest()) for name, data in files.items()
    })
    return files, requests


@pytest.mark.parametrize("mismatch", ["size", "hash"])
def test_download_rejects_a_bad_receipt(rust_assets, mismatch):
    files, _ = rust_assets
    name = rust_wasm.RUST_STD + ".tar.xz"
    original = files[name]
    files[name] = original + b"x" if mismatch == "size" else bytes([original[0] ^ 1]) + original[1:]
    with pytest.raises(wasm_assets.InvalidAsset):
        rust_wasm.download()
    assert not rust_wasm.cache_dir().exists()


@pytest.mark.parametrize("name, contents", [
    ("/absolute", b"file"),
    ("C:/absolute", b"file"),
    (f"{rust_wasm.RUSTC}/rustc/../escape", b"file"),
    (f"{rust_wasm.RUSTC}/rustc/bin/rustc.exe", None),
    (f"{rust_wasm.RUSTC}/rustc/bin/alt:stream", b"file"),
])
def test_extract_rejects_unsafe_members(tmp_path, name, contents):
    tar = tmp_path / (rust_wasm.RUSTC + ".tar.xz")
    tar.write_bytes(archive({name: contents}))
    with pytest.raises(wasm_assets.InvalidAsset):
        rust_wasm.extract(tar, "rustc", tmp_path / "toolchain")
    assert not (tmp_path / "toolchain").exists()


def test_download_reuses_the_complete_cache(rust_assets):
    _, requests = rust_assets
    assert not rust_wasm.cached()
    rust_wasm.download()
    assert rust_wasm.cached()
    root = rust_wasm.cache_dir()
    assert (root / "licenses/rustc/LICENSE-MIT").read_bytes() == b"MIT"
    rust_wasm.download()
    assert [str(request.url) for request in requests] == [
        rust_wasm.BASE_URL + name for name in rust_wasm.ASSETS
    ]


def test_rust_download_replaces_incomplete_cache_after_verification(rust_assets):
    files, _ = rust_assets
    rust_wasm.download()
    root = rust_wasm.cache_dir()
    driver = root / "bin/rustc_driver-test.dll"
    driver.unlink()
    assert not rust_wasm.cached()
    notice = root / "licenses/rustc/LICENSE-MIT"
    notice.write_bytes(b"old installation")

    name = rust_wasm.RUST_STD + ".tar.xz"
    valid = files[name]
    files[name] += b"bad"
    with pytest.raises(wasm_assets.InvalidAsset):
        rust_wasm.download()
    assert notice.read_bytes() == b"old installation"

    files[name] = valid
    rust_wasm.download()
    assert rust_wasm.cached()
    assert driver.is_file()
    assert notice.read_bytes() == b"MIT"


def test_rust_cache_can_be_removed_from_settings(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from servidor import app
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    cache = rust_wasm.cache_dir() / "bin"
    cache.mkdir(parents=True)
    (cache / "rustc.exe").write_bytes(b"MZ")
    client = TestClient(app.app, base_url=app.APP_ORIGIN)
    assert client.post("/api/lenguajes/rust/eliminar").status_code == 403
    assert client.post("/api/lenguajes/rust/eliminar", headers={"Origin": app.APP_ORIGIN}).json() == {"ok": True}
    assert not rust_wasm.cache_dir().parent.exists()


def link_fixture(tmp_path):
    workspace = tmp_path / "workspace"
    toolchain = tmp_path / "toolchain"
    library = toolchain / rust_wasm.TARGET_LIB
    (library / "self-contained").mkdir(parents=True)
    workspace.mkdir()
    (library / "self-contained" / "crt1-command.o").write_bytes(b"o")
    (library / "libstd-1.rlib").write_bytes(b"r")
    (workspace / "main.main.0.rcgu.o").write_bytes(b"o")

    def listing(*arguments, prefix='PATH="C:\\\\Windows" '):
        quoted = " ".join('"' + a.replace("\\", "\\\\").replace('"', '\\"') + '"' for a in arguments)
        path = workspace / rust_wasm.LINK_ARGS
        path.write_text(prefix + quoted, encoding="utf-8")
        return path

    return workspace, toolchain, library, listing


def test_link_command_rebuilds_rustc_arguments(tmp_path):
    workspace, toolchain, library, listing = link_fixture(tmp_path)
    path = listing("rust-lld", "-flavor", "wasm", "--export", "__main_void", "-z", "stack-size=1048576",
                   "--stack-first", str(library / "self-contained" / "crt1-command.o"),
                   "main.main.0.rcgu.o", str(library / "libstd-1.rlib"), "-l", "c",
                   "-L", str(library / "self-contained"), "-o", "main.wasm", "--gc-sections",
                   "-O1", "--max-memory=67108864")
    command = rust_wasm.link_command(path, workspace, toolchain)
    assert command[:2] == ["-flavor", "wasm"]
    assert str((workspace / "main.main.0.rcgu.o").resolve()) in command
    assert command[command.index("-o") + 1] == str(workspace / "main.wasm")


@pytest.mark.parametrize("extra", [
    ["--export-dynamic"],
    ["-o", "other.wasm"],
    ["-L", "/"],
    ["-l", "kernel32"],
    ["@response.txt"],
    ["../outside.o"],
    ["main.rs"],
])
def test_link_command_rejects_unknown_arguments(tmp_path, extra):
    workspace, toolchain, library, listing = link_fixture(tmp_path)
    (tmp_path / "outside.o").write_bytes(b"o")
    (workspace / "main.rs").write_text("fn main() {}")
    path = listing("rust-lld", "-flavor", "wasm", "main.main.0.rcgu.o", *extra, "-o", "main.wasm")
    assert rust_wasm.link_command(path, workspace, toolchain) is None


def test_link_command_rejects_another_program(tmp_path):
    workspace, toolchain, _library, listing = link_fixture(tmp_path)
    path = listing("cmd", "-flavor", "wasm", "-o", "main.wasm")
    assert rust_wasm.link_command(path, workspace, toolchain) is None
