# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import shutil
import gzip
import hashlib
import io
from pathlib import Path
import tarfile

import httpx
import pytest
from fastapi.testclient import TestClient

from servidor import app, cpp_wasm, java_wasm, lenguajes, python_wasm, wasm_assets


@pytest.mark.parametrize("language, toolchain", [("cpp", cpp_wasm), ("java", java_wasm), ("python", python_wasm)])
def test_download_integrity_retry_and_origin(tmp_path, monkeypatch, language, toolchain):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.setattr(lenguajes.runner_compiled, "cpp_compiler", lambda: None)
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda _: {"ok": False})
    monkeypatch.setattr(python_wasm, "DEV_VENDOR", None)
    manifest, binary = "engine.mjs", "assets/toolchain.wasm"
    files = {manifest: b'{"manifestVersion": 1}', binary: b"compiler bytes"}
    monkeypatch.setattr(toolchain, "ASSETS", {
        name: (len(body), hashlib.sha256(body).hexdigest()) for name, body in files.items()
    })
    requests = []
    corrupt = True

    def upstream(request):
        assert str(request.url).startswith(toolchain.BASE_URL)
        name = str(request.url).removeprefix(toolchain.BASE_URL)
        requests.append(name)
        body = files[name]
        return httpx.Response(200, content=b"x" * len(body) if corrupt and name == binary else body)

    client_type = httpx.Client
    monkeypatch.setattr(wasm_assets.httpx, "Client", lambda **kwargs: client_type(
        transport=httpx.MockTransport(upstream), **kwargs))
    editor = TestClient(app.app, base_url=app.APP_ORIGIN)
    runner = TestClient(app.app, base_url=app.RUNNER_ORIGIN)
    api = f"/api/{language}-wasm"
    asset = toolchain.RUNNER_PREFIX + binary
    origin = {"Origin": app.APP_ORIGIN}

    assert editor.get(api).json()["estado"] == "downloadable"
    metadata = next(item for item in editor.get("/api/lenguajes").json() if item["id"] == language)
    runner_web = "python" if language == "python" else "local-wasm"
    assert metadata["runner_web"] == runner_web and not metadata["disponible"]
    assert metadata["download_bytes"] == sum(map(len, files.values()))
    assert editor.post(api).status_code == 403
    assert runner.post(api, headers=origin).status_code == 403
    assert editor.get(asset).status_code == 403
    assert runner.get(asset).status_code == 404
    assert requests == []

    response = editor.post(api, headers=origin)
    assert response.status_code == 502 and response.json()["codigo"] == f"{language}_wasm_download"
    assert not (toolchain.cache_dir() / manifest).exists()
    assert editor.get(api).json()["estado"] == "downloadable"

    corrupt = False
    assert editor.post(api, headers=origin).json() == {"ok": True}
    assert editor.get(api).json()["estado"] == "available"
    response = runner.get(asset)
    assert response.content == files[binary]
    assert runner.get(toolchain.RUNNER_PREFIX + manifest).headers["Content-Type"].startswith("text/javascript")
    assert response.headers["Content-Security-Policy"] == app.RUNNER_CSP
    assert runner.get(toolchain.RUNNER_PREFIX + "unknown.js").status_code == 404
    assert editor.post(api, headers=origin).json() == {"ok": True}
    assert requests == [manifest, binary, manifest, binary]

    (toolchain.cache_dir() / binary).write_bytes(b"x" * len(files[binary]))
    assert runner.get(asset).status_code == 404
    assert editor.get(api).json()["estado"] == "downloadable"
    assert editor.post(api, headers=origin).json() == {"ok": True}
    assert requests[-2:] == [binary, binary]

    remove = f"/api/lenguajes/{language}/eliminar"
    assert editor.get(api).json()["cached_bytes"] == sum(map(len, files.values()))
    assert editor.post(remove).status_code == 403
    assert editor.post(remove, headers={"Origin": "https://example.com"}).status_code == 403
    assert runner.post(remove, headers=origin).status_code == 403
    assert editor.post(remove, headers=origin).json() == {"ok": True}
    assert editor.post(remove, headers=origin).json() == {"ok": True}
    assert editor.get(api).json()["cached_bytes"] == 0
    assert runner.get(asset).status_code == 404



@pytest.mark.parametrize("language, toolchain", [("cpp", cpp_wasm), ("java", java_wasm)])
def test_native_is_preferred_even_with_cached_wasm(monkeypatch, language, toolchain):
    monkeypatch.setattr(lenguajes.runner_compiled, "cpp_compiler", lambda: "/usr/bin/g++")
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda language: {"ok": True})
    monkeypatch.setattr(toolchain, "cached", lambda: True)
    native = lenguajes.info(language)
    assert native["runner_web"] == language and native["estado"] == "native" and native["disponible"]
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda language: {"ok": False})
    wasm = lenguajes.info(language)
    assert wasm["runner_web"] == "local-wasm" and wasm["estado"] == "available" and wasm["disponible"]


@pytest.mark.parametrize("exnref", [False, True])
def test_asset_requests_reuse_verification_until_the_file_changes(tmp_path, monkeypatch, exnref):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    name = cpp_wasm.SYSROOT
    original = b"sysroot"
    changed = b"corrupt"
    receipt = (len(original), hashlib.sha256(original).hexdigest())
    if exnref:
        root, prefix = cpp_wasm.exnref_cache_dir(), cpp_wasm.EXNREF_RUNNER_PREFIX
        monkeypatch.setattr(cpp_wasm, "EXNREF_SYSROOT_RECEIPT", receipt)
        original, changed = gzip.compress(original), gzip.compress(changed)
        digest_method = "sha256"
    else:
        root, prefix = cpp_wasm.cache_dir(), cpp_wasm.RUNNER_PREFIX
        monkeypatch.setattr(cpp_wasm, "ASSETS", {name: receipt})
        digest_method = "file_digest"

    digest = getattr(hashlib, digest_method)
    hashes = []

    def count_digest(*args, **kwargs):
        hashes.append(1)
        return digest(*args, **kwargs)

    monkeypatch.setattr(hashlib, digest_method, count_digest)
    path = root / name
    path.parent.mkdir(parents=True)
    path.write_bytes(original)
    runner = TestClient(app.app, base_url=app.RUNNER_ORIGIN)
    assert runner.get(prefix + name).content == original
    assert runner.get(prefix + name).content == original
    assert len(hashes) == 1

    # Keep the file size and change only its contents and timestamps.
    assert len(changed) == len(original)
    path.write_bytes(changed)
    assert runner.get(prefix + name).status_code == 404
    assert runner.get(prefix + name).status_code == 404
    assert len(hashes) == 2

    path.unlink()
    assert runner.get(prefix + name).status_code == 404
    path.write_bytes(original)
    assert runner.get(prefix + name).content == original
    assert len(hashes) == 3


def test_cpp_exception_profile_reuses_cache_and_verifies_both_archives(tmp_path, monkeypatch):
    def archive(files):
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:gz") as target:
            for name, content in files.items():
                entry = tarfile.TarInfo(name)
                entry.size = len(content)
                target.addfile(entry, io.BytesIO(content))
        return buffer.getvalue()

    def receipt(content):
        return len(content), hashlib.sha256(content).hexdigest()

    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.setattr(lenguajes.runner_compiled, "cpp_compiler", lambda: None)
    header = "include/c++/v1/iostream"
    compiler = "assets/bin/clang.wasm.gz"
    base = archive({header: b"no EH", "lib/wasm32-wasi/libc.a": b"C runtime"})
    sdk = archive({
        "README.txt": b"provenance",
        "licenses/LLVM-LICENSE.TXT": b"Apache-2.0 WITH LLVM-exception",
        header: b"EH headers",
        **{f"lib/wasm32-wasi/{name}": name.encode() for name in ("libc++.a", "libc++abi.a", "libunwind.a")},
    })
    files = {cpp_wasm.SYSROOT: base, compiler: b"shared compiler"}
    monkeypatch.setattr(cpp_wasm, "ASSETS", {name: receipt(body) for name, body in files.items()})
    monkeypatch.setattr(cpp_wasm, "SDK_RECEIPT", receipt(sdk))
    for name, body in files.items():
        asset = cpp_wasm.cache_dir() / name
        asset.parent.mkdir(parents=True, exist_ok=True)
        asset.write_bytes(body)
    sdk_path = tmp_path / "sdk.tar.gz"
    sdk_path.write_bytes(sdk)
    repacked = io.BytesIO()
    cpp_wasm._pack_exnref_sysroot(cpp_wasm.cache_dir() / cpp_wasm.SYSROOT, sdk_path, repacked)
    monkeypatch.setattr(cpp_wasm, "EXNREF_SYSROOT_RECEIPT", receipt(gzip.decompress(repacked.getvalue())))

    requests = []
    corrupt = True

    def upstream(request):
        requests.append(str(request.url))
        assert str(request.url) == cpp_wasm.SDK_URL + cpp_wasm.SDK_ARCHIVE
        return httpx.Response(200, content=b"x" * len(sdk) if corrupt else sdk)

    client_type = httpx.Client
    monkeypatch.setattr(wasm_assets.httpx, "Client", lambda **kwargs: client_type(
        transport=httpx.MockTransport(upstream), **kwargs))
    editor = TestClient(app.app, base_url=app.APP_ORIGIN)
    runner = TestClient(app.app, base_url=app.RUNNER_ORIGIN)
    api = "/api/cpp-wasm"
    exnref = api + "?exnref=true"
    origins = {"Origin": app.APP_ORIGIN}
    sysroot_url = cpp_wasm.EXNREF_RUNNER_PREFIX + cpp_wasm.SYSROOT
    assert editor.get(api).json()["estado"] == "available"
    assert editor.get(exnref).json()["estado"] == "downloadable"
    assert editor.post(exnref).status_code == 403
    assert runner.post(exnref, headers=origins).status_code == 403
    assert requests == []
    assert editor.post(exnref, headers=origins).status_code == 502
    assert runner.get(sysroot_url).status_code == 404
    assert runner.get(cpp_wasm.RUNNER_PREFIX + cpp_wasm.SYSROOT).content == base

    corrupt = False
    assert editor.post(exnref, headers=origins).status_code == 200
    status = editor.get(exnref).json()
    assert status["estado"] == "available" and status["assets"] == cpp_wasm.EXNREF_RUNNER_PREFIX + "assets/"
    assert runner.get(cpp_wasm.EXNREF_RUNNER_PREFIX + compiler).content == files[compiler]
    assert editor.get(sysroot_url).status_code == 403
    with tarfile.open(fileobj=io.BytesIO(runner.get(sysroot_url).content), mode="r:gz") as bundle:
        assert bundle.getnames() == [
            "lib/wasm32-wasi/libc.a", header, "lib/wasm32-wasi/libc++.a",
            "lib/wasm32-wasi/libc++abi.a", "lib/wasm32-wasi/libunwind.a",
        ]
        assert bundle.extractfile(header).read() == b"EH headers"
    notices = cpp_wasm.exnref_cache_dir()
    assert (notices / "README.txt").read_bytes() == b"provenance"
    assert (notices / "LLVM-LICENSE.TXT").read_bytes() == b"Apache-2.0 WITH LLVM-exception"
    assert editor.post(exnref, headers=origins).status_code == 200
    assert len(requests) == 2

    expanded = gzip.decompress(repacked.getvalue()).replace(b"EH headers", b"-- headers")
    (cpp_wasm.exnref_cache_dir() / cpp_wasm.SYSROOT).write_bytes(gzip.compress(expanded))
    assert runner.get(sysroot_url).status_code == 404
    assert editor.get(exnref).json()["estado"] == "downloadable"
    assert editor.get(api).json()["estado"] == "available"
    assert editor.post(exnref, headers=origins).status_code == 200
    assert len(requests) == 3


def test_java_uses_eval_only_in_the_compiler_worker():
    editor = TestClient(app.app, base_url=app.APP_ORIGIN)
    runner = TestClient(app.app, base_url=app.RUNNER_ORIGIN)
    compiler = "/dist/runner/java.compile.worker.js"
    assert editor.get(compiler).status_code == 403
    assert runner.get(compiler).headers["Content-Security-Policy"] == app.WORKER_CSP
    assert runner.get("/dist/runner/java.execute.worker.js").headers["Content-Security-Policy"] == app.RUNNER_CSP


def test_pdf_reader_download_rejects_a_hash_mismatch(tmp_path, monkeypatch):
    from servidor import pdf_reader

    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    name = "pdf.min.mjs"
    expected = b"verified PDF reader"
    monkeypatch.setattr(pdf_reader, "ASSETS", {name: (len(expected), hashlib.sha256(expected).hexdigest())})
    client_type = httpx.Client
    payload = b"x" * len(expected)

    def upstream(request):
        assert str(request.url) == pdf_reader.BASE_URL + name
        return httpx.Response(200, content=payload)

    monkeypatch.setattr(wasm_assets.httpx, "Client", lambda **kwargs: client_type(
        transport=httpx.MockTransport(upstream), **kwargs))
    editor = TestClient(app.app, base_url=app.APP_ORIGIN)
    runner = TestClient(app.app, base_url=app.RUNNER_ORIGIN)
    asset = pdf_reader.RUNNER_PREFIX + name
    origin = {"Origin": app.APP_ORIGIN}
    assert all(item["id"] != "pdf" for item in editor.get("/api/lenguajes").json())
    component = editor.get("/api/lenguajes?componentes=true").json()[-1]
    assert component["id"] == "pdf" and component["nombre"] == "Lector de PDF"
    assert component["estado"] == "downloadable"
    assert editor.post("/api/pdf-reader").status_code == 403
    assert editor.post("/api/pdf-reader", headers=origin).status_code == 502
    assert runner.get(asset).status_code == 404
    payload = expected
    assert editor.post("/api/pdf-reader", headers=origin).is_success
    assert editor.get("/api/lenguajes?componentes=true").json()[-1]["disponible"]
    assert editor.get(asset).status_code == 403
    response = runner.get(asset)
    assert response.content == expected
    assert response.headers["Content-Security-Policy"] == app.PDF_WORKER_CSP
    assert editor.post("/api/lenguajes/pdf/eliminar", headers=origin).is_success
    assert runner.get(asset).status_code == 404


def test_pdf_reader_license_link_matches_the_downloaded_version():
    from servidor import pdf_reader

    inventory = (Path(__file__).resolve().parents[1] / "THIRD_PARTY.md").read_text(encoding="utf-8")
    assert f"[Apache-2.0](https://github.com/mozilla/pdf.js/blob/v{pdf_reader.VERSION}/LICENSE)" in inventory
    assert f"`pdf-reader/{pdf_reader.VERSION}/`" in inventory


def test_cache_size_survives_a_folder_removed_mid_walk(tmp_path, monkeypatch):
    (tmp_path / "keep").mkdir()
    (tmp_path / "keep" / "a.bin").write_bytes(b"abc")
    (tmp_path / "gone").mkdir()
    (tmp_path / "gone" / "b.bin").write_bytes(b"defg")
    real_walk = wasm_assets.os.walk

    def walk_and_remove(root):
        for folder, dirs, files in real_walk(root):
            yield folder, dirs, files
            if folder == str(tmp_path):
                shutil.rmtree(tmp_path / "gone")

    monkeypatch.setattr(wasm_assets.os, "walk", walk_and_remove)
    assert wasm_assets.cache_size(tmp_path) == 3
    assert wasm_assets.cache_size(tmp_path / "missing") == 0
