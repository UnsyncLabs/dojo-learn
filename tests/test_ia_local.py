# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Claude (Opus 5.5)
"""Local AI provider against a real OpenAI-compatible server on loopback."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
import yaml

from servidor import ia
from servidor.ia import local_api, secrets
from servidor.ia.secrets import KEY_NAMES


class FakeServer(BaseHTTPRequestHandler):
    reply = "OK."
    seen = []

    def log_message(self, *args):
        pass

    def _send(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/v1/models":
            self._send({"data": [{"id": "qwen2.5-coder:7b"}, {"id": "llama3.2:3b"}, {"bad": 1}]})
        else:
            self._send({}, 404)

    def do_POST(self):
        length = int(self.headers["Content-Length"])
        FakeServer.seen.append((self.path, dict(self.headers), json.loads(self.rfile.read(length))))
        self._send({"choices": [{"finish_reason": "stop", "message": {"content": FakeServer.reply}}]})


@pytest.fixture
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), FakeServer)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    FakeServer.seen = []
    yield f"http://127.0.0.1:{httpd.server_port}/v1"
    httpd.shutdown()


@pytest.fixture
def data(tmp_path, monkeypatch):
    monkeypatch.setattr(secrets, "_keyring_backend", lambda: None)
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    for name in KEY_NAMES.values():
        monkeypatch.delenv(name, raising=False)
    return tmp_path


@pytest.mark.parametrize("url, ok", [
    ("http://127.0.0.1:11434/v1", True), ("https://ia.local/v1", True), ("http://[::1]:1234/v1", True),
    ("ftp://127.0.0.1/v1", False), ("http:///v1", False), ("http://a b/v1", False),
    ("http://127.0.0.1:99999/v1", False), ("http://127.0.0.1/v1?x=1", False), ("", False), (None, False),
])
def test_valid_url(url, ok):
    assert local_api.valid_url(url) is ok


def test_list_models(server):
    assert local_api.list_models(server) == ["llama3.2:3b", "qwen2.5-coder:7b"]
    with pytest.raises(ia.ErrorIA):
        local_api.list_models("http://127.0.0.1:9/v1", timeout_s=1)


def test_configure_probe_and_complete(server, data):
    ia.configure("local_api", model="qwen2.5-coder:7b", url=server, append=True)
    saved = yaml.safe_load((data / "perfil.yaml").read_text())["ia"]
    assert saved["por_proveedor"]["local_api"] == {"modelos": {"rapido": "qwen2.5-coder:7b",
                                                               "listo": "qwen2.5-coder:7b"}, "url": server}
    assert ia.model_preferences()["por_proveedor"]["local_api"]["url"] == server
    assert ia.status()["disponible"] is True

    # A small model's "OK." still passes the connection test.
    model, _ = ia.probe("es", "local_api")
    assert model == "qwen2.5-coder:7b"
    path, headers, body = FakeServer.seen[-1]
    assert path == "/v1/chat/completions" and "Authorization" not in headers
    assert body["model"] == "qwen2.5-coder:7b"

    # Reasoning output and code fences are removed before the JSON is validated.
    FakeServer.reply = '<think>pensando…</think>\n```json\n{"answer": "hola"}\n```'
    schema = {"type": "object", "required": ["answer"], "properties": {"answer": {"type": "string"}}}
    assert ia.completar("hola", "sys", esquema=schema, nivel="listo", idioma="es", timeout_s=5) == {"answer": "hola"}
    FakeServer.reply = "OK."


def test_local_requires_model_and_valid_url(data):
    with pytest.raises(ValueError):
        ia.configure("local_api", model="m", url="ftp://x/v1")
    with pytest.raises(ValueError):
        ia.configure("groq_api", url="http://127.0.0.1:11434/v1")
    ia.configure("local_api", append=True)
    assert ia.status()["motivo"] == "configura_modelos"
    assert ia.model_preferences()["por_proveedor"]["local_api"]["url"] == local_api.DEFAULT_URL
