# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import json
import os
import select
import socket
import stat
import subprocess
import sys
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from servidor import app, ejecutor, terminal

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = {"Origin": app.APP_ORIGIN}
CHALLENGE = "py-00-hello-dojo"


@pytest.mark.skipif(os.name != "posix", reason="requires a POSIX mode-600 pairing file")
def test_terminal_auth_and_attempt(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    with TestClient(app.app, base_url=app.APP_ORIGIN, client=("127.0.0.1", 50000)) as client:
        assert client.post("/api/terminal").status_code == 403
        paired = client.post("/api/terminal", headers=ORIGIN)
        token = paired.json()["token"]
        assert paired.headers["Cache-Control"] == "no-store"
        saved = tmp_path / terminal.PAIRING_FILE
        assert stat.S_IMODE(saved.stat().st_mode) == 0o600
        assert json.loads(saved.read_text()) == {"token": token, "port": app.PUERTO}

        url = f"/api/terminal/retos/{CHALLENGE}"
        auth = {terminal.TOKEN_HEADER: token}
        assert client.get(url).status_code == 401
        assert client.get(url, headers={terminal.TOKEN_HEADER: "wrong"}).status_code == 401
        assert client.get(url, headers={**auth, "Origin": app.RUNNER_ORIGIN}).status_code == 403
        assert client.get(url, headers={**auth, "X-Forwarded-For": "127.0.0.1"}).status_code == 403
        remote = TestClient(app.app, base_url=app.APP_ORIGIN, client=("192.0.2.1", 50000))
        assert remote.get(url, headers=auth).status_code == 403
        reply = client.get(url, headers=auth)
        assert reply.status_code == 200
        challenge = reply.json()
        assert not {"solucion", "trampas"} & challenge.keys()

        digest = terminal.case_fingerprint(challenge["lenguaje"], challenge["casos"])
        attempt = {"reto_id": CHALLENGE, "fingerprint": digest}
        post = "/api/terminal/intentos"
        assert client.post(post, json=attempt).status_code == 401
        assert client.post(post, json=attempt, headers={**auth, "Sec-Fetch-Site": "cross-site"}).status_code == 403
        assert client.post(post, json={**attempt, "fingerprint": "0" * 64}, headers=auth).status_code == 409
        assert client.post(post, json=attempt, headers=auth).json()["aprobado"] is True
        assert client.post("/api/intentos", json={"reto_id": CHALLENGE, "casos_ok": 3, "casos_total": 3},
                           headers=auth).status_code == 403

    with TestClient(app.app, base_url=app.APP_ORIGIN, client=("127.0.0.1", 50000)) as restarted:
        refreshed = terminal.Pairing.read()
        assert refreshed is not None and refreshed.token != token
        assert restarted.get(url, headers=auth).status_code == 401
        assert restarted.get(url, headers={terminal.TOKEN_HEADER: refreshed.token}).status_code == 200


@pytest.mark.skipif(not ejecutor.hay_aislamiento(), reason="requires working Bubblewrap")
def test_cli_download_check_and_check_offline(tmp_path, monkeypatch):
    try:
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
    except OSError:
        pytest.skip("requires loopback sockets")
    if not (ROOT / "web/dist/app.js").is_file():
        pytest.skip("run npm run build first")
    data = tmp_path / "data"
    data.mkdir()
    (data / "perfil.yaml").write_text("idioma: en\n", encoding="utf-8")
    monkeypatch.setenv("DOJO_DATOS", str(data))
    monkeypatch.delenv("DOJO_RETOS", raising=False)
    monkeypatch.delenv("DOJO_RUTAS", raising=False)
    monkeypatch.setenv("PYTHONPATH", str(ROOT))
    entry = [sys.executable, "-c", "from servidor.launcher import main; raise SystemExit(main())"]

    def dojo(*args, cwd=tmp_path):
        return subprocess.run([*entry, *args], cwd=cwd, capture_output=True, text=True, timeout=30)

    with subprocess.Popen([*entry, "--no-browser", "--port", "0"], cwd=tmp_path,
                          stdout=subprocess.PIPE, text=True) as server:
        try:
            # The launcher emits its bound port after completing startup.
            assert select.select([server.stdout], [], [], 15)[0], "Dojo did not announce its port"
            port = server.stdout.readline().strip().removeprefix("DOJO_PORT=")
            origin = f"http://127.0.0.1:{int(port)}"
            with httpx.Client(base_url=origin, trust_env=False) as client:
                client.post("/api/terminal", headers={"Origin": origin}).raise_for_status()
                parent = tmp_path / "editor"
                traversal = dojo("bajar", "../invalid", str(parent))
                assert traversal.returncode == 1 and "Invalid challenge data." in traversal.stderr
                for challenge, source_file in [
                    (CHALLENGE, "main.py"), ("rs-00-hello-dojo", "main.rs"),
                    ("cpp-00-hello-dojo", "main.cpp"), ("java-00-first-line", "Main.java"),
                ]:
                    result = (dojo("bajar", challenge, str(parent)) if challenge == CHALLENGE else
                              dojo("bajar", challenge, cwd=parent))
                    assert result.returncode == 0, result.stderr
                    assert (parent / challenge / source_file).is_file()

                folder = parent / CHALLENGE
                assert "**Goal:**" in (folder / "ENUNCIADO.md").read_text(encoding="utf-8")
                record = json.loads((folder / ".dojo.json").read_text(encoding="utf-8"))
                assert (record["id"], record["lenguaje"]) == (CHALLENGE, "python")
                assert not {"solucion", "trampas"} & record.keys()

                def approved():
                    challenges = client.get("/api/retos", params={"ruta": "python-start"}).json()
                    return next(item["aprobado"] for item in challenges if item["id"] == CHALLENGE)

                failure = dojo("probar", str(folder))
                assert failure.returncode == 1
                assert "Case 1: failed" in failure.stdout
                assert not approved()

                source = folder / "main.py"
                source.write_text('print("Hello")\n', encoding="utf-8")
                assert dojo("bajar", CHALLENGE, str(parent)).returncode != 0
                assert source.read_text() == 'print("Hello")\n'
                success = dojo("probar", cwd=folder)
                assert success.returncode == 0, success.stderr
                assert "Case 3: passed" in success.stdout
                assert "Progress saved in Dojo." in success.stdout
                assert approved()
        finally:
            server.terminate()
            server.wait(timeout=10)

    offline = dojo("probar", str(folder))
    assert offline.returncode == 0
    assert "Case 3: passed" in offline.stdout
    assert "Progress was not saved." in offline.stderr
