# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import json
import os
import select
import shutil
import socket
import stat
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from pathlib import Path
from time import monotonic, sleep

import httpx
import pytest
from fastapi.testclient import TestClient

from servidor import app, ejecutor, practice_cli, terminal, terminal_command

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = {"Origin": app.APP_ORIGIN}
CHALLENGE = "py-00-hello-dojo"


def test_terminal_auth_and_attempt(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.setattr(ejecutor, "hay_aislamiento", lambda: True)
    with TestClient(app.app, base_url=app.APP_ORIGIN, client=("127.0.0.1", 50000)) as client:
        assert client.post("/api/terminal").status_code == 403
        paired = client.post("/api/terminal", headers=ORIGIN)
        token = paired.json()["token"]
        assert paired.headers["Cache-Control"] == "no-store"
        saved = tmp_path / terminal.PAIRING_FILE
        if os.name == "posix":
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


CHECK = terminal.TERMINAL_PATH + "/comprobar"
BROWSER = terminal.BROWSER_PATH + "/comprobar"


@pytest.mark.parametrize("argument", ["", CHALLENGE, "child"])
def test_cli_check_from_challenge_directory(tmp_path, monkeypatch, argument):
    from servidor.launcher import main

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(ejecutor, "hay_aislamiento", lambda: False)
    folder = Path(argument) if argument == "child" else Path(".")
    if folder != Path("."):
        folder.mkdir()
    record = {"id": CHALLENGE, "lenguaje": "python",
              "casos": [{"entrada": [], "salida_esperada": "Hello"}]}
    (folder / practice_cli.METADATA).write_text(json.dumps(record), encoding="utf-8")
    (folder / "main.py").write_text("print('Hello')", encoding="utf-8")
    checked = []
    monkeypatch.setattr(practice_cli, "check_in_app",
                        lambda challenge, language, code, message: checked.append((challenge, language, code)) or 0)
    monkeypatch.setattr(sys, "argv", ["dojo", "probar", *([argument] if argument else [])])

    assert main() == 0
    assert checked == [(CHALLENGE, "python", "print('Hello')")]


@pytest.mark.parametrize("language, error", [
    ("es", "No se encontró el archivo o la carpeta:"),
    ("en", "File or folder not found:"),
])
@pytest.mark.parametrize("missing", [".dojo.json", "main.py"])
def test_cli_check_localizes_missing_files(tmp_path, monkeypatch, capsys, language, error, missing):
    from servidor.launcher import main

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(practice_cli.perfil, "language", lambda: language)
    if missing == "main.py":
        record = {"id": CHALLENGE, "lenguaje": "python", "casos": [{"entrada": [], "salida_esperada": ""}]}
        Path(practice_cli.METADATA).write_text(json.dumps(record), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["dojo", "probar"])
    assert main() == 1
    assert capsys.readouterr().err.strip() == f"{error} {missing}"


@pytest.fixture
def browser_cli(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.setattr(ejecutor, "hay_aislamiento", lambda: False)
    (tmp_path / "perfil.yaml").write_text("idioma: en\n", encoding="utf-8")
    with TestClient(app.app, base_url=app.APP_ORIGIN, client=("127.0.0.1", 50000)) as client:
        token = client.post(terminal.TERMINAL_PATH, headers=ORIGIN).json()["token"]
        monkeypatch.setattr(practice_cli.httpx, "Client", lambda **_: nullcontext(client))
        yield client, {terminal.TOKEN_HEADER: token}


def claim_job(client):
    deadline = monotonic() + 3
    while monotonic() < deadline:
        response = client.post(BROWSER, headers=ORIGIN)
        if response.status_code != 204:
            assert response.status_code == 200
            return response.json()
        sleep(0.01)
    pytest.fail("No terminal job arrived")


def browser_result(output="", *, error="", compile=False):
    return {"salida": output, "error": error, "compilacion": compile}


def test_browser_endpoint_auth_validation_and_timeout(browser_cli, monkeypatch):
    client, auth = browser_cli
    source = {"reto_id": CHALLENGE, "lenguaje": "python", "codigo": 'print("Hello")'}
    assert client.post(CHECK, json=source).status_code == 401
    assert client.post(CHECK, json=source, headers={**auth, **ORIGIN}).status_code == 403
    assert client.post(BROWSER).status_code == 403
    assert client.post(CHECK, json={**source, "reto_id": "missing"}, headers=auth).status_code == 404
    assert client.post(CHECK, json={**source, "lenguaje": "java"}, headers=auth).status_code == 422
    # The limit counts UTF-8 bytes, even when the length in characters fits.
    high = {**source, "codigo": "é" * 20_001}
    assert client.post(CHECK, content=json.dumps(high, ensure_ascii=False).encode(), headers=auth).status_code == 422
    assert client.post(terminal.TERMINAL_PATH + "/intentos", headers=auth,
                       json={"reto_id": CHALLENGE, "fingerprint": "a" * 64}).status_code == 409
    with ThreadPoolExecutor() as pool:
        waiting = pool.submit(client.post, CHECK, headers=auth, json=source)
        job = claim_job(client)
        assert client.post(BROWSER, headers=ORIGIN).status_code == 204
        assert client.post(CHECK, json=source, headers=auth).status_code == 409
        endpoint = BROWSER + "/" + job["id"]
        assert client.post(endpoint, json={}).status_code == 403
        assert client.post(endpoint, headers=ORIGIN, json={"resultados": []}).status_code == 422
        for invalid in ({"salida": "Hello", "error": "", "compilacion": 1},
                        browser_result("a" * (terminal.MAX_OUTPUT + 1)),
                        browser_result("", error="compiler", compile=True)):
            results = [invalid] * len(job["casos"])
            assert client.post(endpoint, headers=ORIGIN, json={"resultados": results}).status_code == 422
        results = [browser_result("Hello")] * len(job["casos"])
        assert client.post(endpoint, headers=ORIGIN, json={"resultados": results}).status_code == 200
        assert waiting.result(timeout=5).json()["guardado"] is True
        assert client.post(endpoint, headers=ORIGIN, json={"resultados": results}).status_code == 404
    monkeypatch.setattr(terminal, "CLAIM_TIMEOUT", 0.02)
    expired = client.post(CHECK, json=source, headers=auth)
    assert expired.status_code == 504 and expired.json()["codigo"] == "terminal_open_app"
    monkeypatch.setattr(terminal, "CHECK_TIMEOUT", 0.25)
    monkeypatch.setattr(terminal, "CLAIM_TIMEOUT", 1)
    with ThreadPoolExecutor() as pool:
        waiting = pool.submit(client.post, CHECK, headers=auth, json=source)
        job = claim_job(client)
        assert waiting.result(timeout=5).status_code == 504
        assert client.post(BROWSER + "/" + job["id"], headers=ORIGIN,
                           json={"resultados": results}).status_code == 404


def test_browser_check_rejects_results_for_changed_cases(browser_cli, monkeypatch):
    client, auth = browser_cli
    source = {"reto_id": CHALLENGE, "lenguaje": "python", "codigo": 'print("Hello")'}
    with ThreadPoolExecutor() as pool:
        waiting = pool.submit(client.post, CHECK, headers=auth, json=source)
        job = claim_job(client)
        monkeypatch.setitem(app.RETOS[CHALLENGE]["casos"][0], "salida_esperada", "new expected output")
        results = [browser_result("Hello")] * len(job["casos"])
        assert client.post(BROWSER + "/" + job["id"], headers=ORIGIN,
                           json={"resultados": results}).status_code == 200
        assert waiting.result(timeout=5).json()["codigo"] == "terminal_changed"
    assert CHALLENGE not in app.PROGRESO.aprobados()


@pytest.mark.parametrize("outcome", ["pass", "fail", "compile", "closed"])
def test_cli_via_browser(browser_cli, tmp_path, monkeypatch, capsys, outcome):
    from escritorio.sidecar import main

    client, _ = browser_cli
    language = "java" if outcome == "compile" else "python"
    challenge = "java-00-first-line" if language == "java" else CHALLENGE
    parent = tmp_path / "My editor ñ"
    monkeypatch.setattr(sys, "argv", ["dojo-servidor", "bajar", challenge, str(parent)])
    assert main() == 0
    folder = parent / challenge
    name = "Main.java" if language == "java" else "main.py"
    code = (folder / name).read_text(encoding="utf-8")
    assert b"\r\n" not in (folder / name).read_bytes()
    metadata = folder / ".dojo.json"
    record = json.loads(metadata.read_text(encoding="utf-8"))
    record["casos"] = [{"entrada": ["forged"], "salida_esperada": "forged"}]
    metadata.write_text(json.dumps(record), encoding="utf-8")
    capsys.readouterr()
    monkeypatch.setattr(sys, "argv", ["dojo-servidor", "probar", str(folder)])

    if outcome == "closed":
        terminal_file = tmp_path / terminal.PAIRING_FILE
        terminal_file.unlink()
        assert main() == 1
        assert "Open Dojo to check the challenge" in capsys.readouterr().err
        return

    expected = client.get(f"/api/retos/{challenge}").json()["casos"]
    with ThreadPoolExecutor() as pool:
        process = pool.submit(main)
        job = claim_job(client)
        assert job["codigo"] == code
        assert job["casos"] == [{"entrada": case["entrada"]} for case in expected]
        results = [browser_result(case["salida_esperada"]) for case in expected]
        if outcome == "fail":
            results[0] = browser_result("forged")
        if outcome == "compile":
            results = [browser_result(error="missing semicolon", compile=True)] * len(expected)
        response = client.post(BROWSER + "/" + job["id"], headers=ORIGIN, json={"resultados": results})
        assert response.status_code == 200
        assert process.result(timeout=5) == (0 if outcome == "pass" else 1)

    stdout, stderr = capsys.readouterr()
    assert (challenge in app.PROGRESO.aprobados()) == (outcome == "pass")
    if outcome == "pass":
        assert "Case 3: passed" in stdout and "Progress saved" in stdout
    else:
        assert "Progress was not saved" in stderr
        assert ("Compilation failed" if outcome == "compile" else "Case 1: failed") in stdout


def test_windows_command_install_and_remove(tmp_path):
    local = tmp_path / "Local Data"
    executable = local / "Dojo 100%" / "dojo-servidor.exe"
    command = terminal_command.TerminalCommand.windows(executable, local, encoding="ascii")
    command.install()
    assert command.owned
    assert command.path == local / "Microsoft" / "WindowsApps" / "dojo.cmd"
    assert b'%LOCALAPPDATA%\\Dojo 100%%' in command.path.read_bytes()
    command.install()
    command.remove()
    assert not command.path.exists()
    command.path.write_bytes(b"@echo foreign\r\n")
    with pytest.raises(terminal_command.CommandConflict):
        command.install()
    with pytest.raises(terminal_command.CommandConflict):
        command.remove()
    assert command.path.read_bytes() == b"@echo foreign\r\n"


def test_windows_command_refresh_follows_a_moved_executable(tmp_path):
    local = tmp_path / "Local"
    old = terminal_command.TerminalCommand.windows(local / "Dojo" / "dojo-servidor.exe", local, encoding="ascii")
    old.install()
    new = terminal_command.TerminalCommand.windows(
        local / "Dojo" / "servidor" / "dojo-servidor.exe", local, encoding="ascii")
    assert new.owned
    assert new.refresh()
    assert new.path.read_bytes() == new.batch and b"servidor" in new.batch
    assert not new.refresh()
    assert not new.path.with_name("dojo.cmd.new").exists()
    new.path.write_bytes(b"@echo foreign\r\n")
    assert not new.refresh()
    assert new.path.read_bytes() == b"@echo foreign\r\n"


def test_windows_command_resolution_and_copyable_path(tmp_path, monkeypatch):
    local = tmp_path / "Local Data"
    command = terminal_command.TerminalCommand.windows(local / "dojo-servidor.exe", local, encoding="ascii")
    command.install()
    monkeypatch.setattr(terminal_command, "sys", type("Windows", (), {"platform": "win32"}))
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.setattr(terminal_command, "windows_user_path", lambda: str(command.path.parent))

    def resolve(name, *, path):
        assert name == "dojo"
        return str(command.path) if str(command.path.parent) in path.split(os.pathsep) else None

    monkeypatch.setattr(terminal_command.shutil, "which", resolve)
    assert command.status()["comando"] == ""
    monkeypatch.setattr(terminal_command, "windows_user_path", lambda: "")
    assert command.status()["comando"] == str(command.path)
    monkeypatch.setenv("PATH", str(command.path.parent))
    assert command.status()["comando"] == ""
    monkeypatch.setattr(terminal_command.shutil, "which", lambda *args, **kwargs: str(local / "other/dojo.exe"))
    assert command.status()["comando"] == str(command.path)


@pytest.mark.skipif(sys.platform != "win32", reason="Requires the Windows command interpreter")
def test_windows_command_executes_with_spaces_and_preserves_exit_code(tmp_path, monkeypatch):
    local = tmp_path / "Local Data"
    executable = local / "Dojo 100%" / "dojo-servidor.exe"
    executable.parent.mkdir(parents=True)
    shutil.copyfile(Path(os.environ["SystemRoot"]) / "System32/findstr.exe", executable)
    command = terminal_command.TerminalCommand.windows(executable, local)
    command.install()
    monkeypatch.setenv("LOCALAPPDATA", str(local))
    monkeypatch.setenv("PATH", str(command.path.parent) + os.pathsep + os.environ["PATH"])
    assert command.status()["comando"] == ""
    sample = tmp_path / "input with spaces.txt"
    sample.write_text("present\n", encoding="ascii")

    for query, exit_code in (("present", 0), ("missing", 1)):
        result = subprocess.run(
            [os.environ["COMSPEC"], "/d", "/c", "dojo", "/L", query, str(sample)],
            capture_output=True, text=True, timeout=10, cwd=tmp_path,
        )
        assert result.returncode == exit_code, (result.stdout, result.stderr)
        assert result.stdout.strip() == ("present" if exit_code == 0 else "")


def test_macos_command_path_and_fallback(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    executable = tmp_path / "Dojo Test.app" / "Contents" / "MacOS" / "dojo-servidor"
    monkeypatch.setattr(sys, "executable", str(executable))
    monkeypatch.setenv("DOJO_DESKTOP", "1")
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PATH", "/usr/bin")
    command = terminal_command.installed_command()
    assert command.status()["comando"] == f"'{executable}'"
    folder = tmp_path / ".local" / "bin"
    monkeypatch.setenv("PATH", os.pathsep.join((str(folder), "/usr/bin")))
    command = terminal_command.installed_command()
    if os.name == "posix":
        command.install()
        assert command.path.readlink() == executable
        command.remove()
        assert not command.path.is_symlink()


@pytest.mark.parametrize(("paired", "expected"), [
    (False, "Open Dojo and choose Settings > Connect terminal."),
    (True, "Dojo is not open. Open it and run the command again."),
])
def test_cli_tells_closed_app_from_missing_pairing(monkeypatch, paired, expected):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    pairing = terminal.Pairing.create(port) if paired else None
    monkeypatch.setattr(terminal.Pairing, "read", classmethod(lambda cls: pairing))
    with pytest.raises(ConnectionError) as error:
        practice_cli.app_request("GET", "/ping")
    message = lambda key, **values: practice_cli.MESSAGES[key][1].format(**values)
    assert practice_cli.connection_detail(error.value, message) == expected
