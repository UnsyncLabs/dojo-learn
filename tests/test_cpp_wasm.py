# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import hashlib

import httpx
from fastapi.testclient import TestClient

from servidor import app, cpp_wasm, lenguajes


def test_download_integrity_retry_and_origin(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.setattr(lenguajes.shutil, "which", lambda *args, **kwargs: None)
    manifest, binary = "assets/runtime-manifest.v1.json", "assets/bin/clang.wasm.gz"
    files = {manifest: b'{"manifestVersion": 1}', binary: b"compiler bytes"}
    monkeypatch.setattr(cpp_wasm, "ASSETS", {
        name: (len(body), hashlib.sha256(body).hexdigest()) for name, body in files.items()
    })
    requests = []
    corrupt = True

    def upstream(request):
        assert str(request.url).startswith(cpp_wasm.BASE_URL)
        name = str(request.url).removeprefix(cpp_wasm.BASE_URL)
        requests.append(name)
        body = files[name]
        return httpx.Response(200, content=b"x" * len(body) if corrupt and name == binary else body)

    client_type = httpx.Client
    monkeypatch.setattr(cpp_wasm.httpx, "Client", lambda **kwargs: client_type(
        transport=httpx.MockTransport(upstream), **kwargs))
    editor = TestClient(app.app, base_url=app.APP_ORIGIN)
    runner = TestClient(app.app, base_url=app.RUNNER_ORIGIN)
    api = "/api/cpp-wasm"
    asset = cpp_wasm.RUNNER_PREFIX + binary
    origin = {"Origin": app.APP_ORIGIN}

    assert editor.get(api).json()["estado"] == "downloadable"
    metadata = next(item for item in editor.get("/api/lenguajes").json() if item["id"] == "cpp")
    assert metadata["runner_web"] == "local-wasm" and not metadata["disponible"]
    assert editor.post(api).status_code == 403
    assert runner.post(api, headers=origin).status_code == 403
    assert editor.get(asset).status_code == 403
    assert runner.get(asset).status_code == 404
    assert requests == []

    response = editor.post(api, headers=origin)
    assert response.status_code == 502 and response.json()["codigo"] == "cpp_wasm_download"
    assert not (cpp_wasm.cache_dir() / manifest).exists()
    assert not cpp_wasm.cached()

    corrupt = False
    assert editor.post(api, headers=origin).json() == {"ok": True}
    assert editor.get(api).json()["estado"] == "available"
    response = runner.get(asset)
    assert response.content == files[binary]
    assert response.headers["Content-Security-Policy"] == app.RUNNER_CSP
    assert runner.get(cpp_wasm.RUNNER_PREFIX + "unknown.js").status_code == 404
    assert editor.post(api, headers=origin).json() == {"ok": True}
    assert requests == [manifest, binary, manifest, binary]

    (cpp_wasm.cache_dir() / binary).write_bytes(b"x" * len(files[binary]))
    assert runner.get(asset).status_code == 404
    assert editor.get(api).json()["estado"] == "downloadable"
    assert editor.post(api, headers=origin).json() == {"ok": True}
    assert requests[-2:] == [binary, binary]


def test_native_cpp_is_preferred_even_with_cached_wasm(monkeypatch):
    monkeypatch.setattr(lenguajes.shutil, "which", lambda *args, **kwargs: "/usr/bin/g++")
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda language: {"ok": True})
    monkeypatch.setattr(cpp_wasm, "cached", lambda: True)
    native = lenguajes.info("cpp")
    assert native["runner_web"] == "cpp" and native["estado"] == "native" and native["disponible"]
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda language: {"ok": False})
    wasm = lenguajes.info("cpp")
    assert wasm["runner_web"] == "local-wasm" and wasm["estado"] == "available" and wasm["disponible"]
