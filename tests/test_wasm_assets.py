# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import hashlib

import httpx
import pytest
from fastapi.testclient import TestClient

from servidor import app, cpp_wasm, java_wasm, lenguajes, wasm_assets


@pytest.mark.parametrize("language, toolchain", [("cpp", cpp_wasm), ("java", java_wasm)])
def test_download_integrity_retry_and_origin(tmp_path, monkeypatch, language, toolchain):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.setattr(lenguajes.shutil, "which", lambda *args, **kwargs: None)
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda _: {"ok": False})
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
    assert metadata["runner_web"] == "local-wasm" and not metadata["disponible"]
    assert editor.post(api).status_code == 403
    assert runner.post(api, headers=origin).status_code == 403
    assert editor.get(asset).status_code == 403
    assert runner.get(asset).status_code == 404
    assert requests == []

    response = editor.post(api, headers=origin)
    assert response.status_code == 502 and response.json()["codigo"] == f"{language}_wasm_download"
    assert not (toolchain.cache_dir() / manifest).exists()
    assert not toolchain.cached()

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


@pytest.mark.parametrize("language, toolchain", [("cpp", cpp_wasm), ("java", java_wasm)])
def test_native_is_preferred_even_with_cached_wasm(monkeypatch, language, toolchain):
    monkeypatch.setattr(lenguajes.shutil, "which", lambda *args, **kwargs: "/usr/bin/g++")
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda language: {"ok": True})
    monkeypatch.setattr(toolchain, "cached", lambda: True)
    native = lenguajes.info(language)
    assert native["runner_web"] == language and native["estado"] == "native" and native["disponible"]
    monkeypatch.setattr(lenguajes.compiled_client, "status", lambda language: {"ok": False})
    wasm = lenguajes.info(language)
    assert wasm["runner_web"] == "local-wasm" and wasm["estado"] == "available" and wasm["disponible"]


def test_java_uses_eval_only_in_the_compiler_worker():
    editor = TestClient(app.app, base_url=app.APP_ORIGIN)
    runner = TestClient(app.app, base_url=app.RUNNER_ORIGIN)
    compiler = "/dist/runner/java.compile.worker.js"
    assert editor.get(compiler).status_code == 403
    assert runner.get(compiler).headers["Content-Security-Policy"] == app.WORKER_CSP
    assert runner.get("/dist/runner/java.execute.worker.js").headers["Content-Security-Policy"] == app.RUNNER_CSP
