# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Exercise the setup workflow with local fake CLIs and HTTP responses."""

import os
from pathlib import Path
import subprocess
import sys
from threading import Event
from time import monotonic, sleep
from types import SimpleNamespace

import httpx
import pytest

from servidor.ia import cli, conexion, instaladores, llavero_windows

AGY_SESSION = b'{"token":{"access_token":"test-access","refresh_token":"test-refresh"}}'

FAKE_AUTH = """
import json
import os
from pathlib import Path
import sys
from time import sleep
from urllib.parse import unquote

binary = Path(__file__)
allowed = binary.with_suffix(".allow")
if sys.argv[-1] == "status":
    with binary.with_suffix(".checks").open("a") as log:
        log.write("status\\n")
    print("Private CLI output")
    sys.exit(0 if allowed.exists() else 1)
if sys.argv[1:] == ["acp"]:
    assert not list(Path.cwd().iterdir())
    if binary.with_suffix(".check-bus").exists():
        address = os.environ["DBUS_SESSION_BUS_ADDRESS"]
        assert address.startswith("unix:path=")
        socket = Path(unquote(address.removeprefix("unix:path=")))
        assert socket.parent == Path.cwd().parent and not socket.exists()
    init = json.loads(sys.stdin.readline())
    assert init["method"] == "initialize" and init["params"]["protocolVersion"] == 1
    methods = [] if binary.with_suffix(".incompatible").exists() else [{"id": "oauth-personal"}]
    print(json.dumps({"jsonrpc": "2.0", "id": init["id"], "result": {
        "protocolVersion": 1, "authMethods": methods,
    }}), flush=True)
    auth = json.loads(sys.stdin.readline())
    assert auth["method"] == "authenticate" and auth["params"] == {"methodId": "oauth-personal"}
    binary.with_suffix(".started").touch()
    while not allowed.exists():
        sleep(0.02)
    if binary.with_suffix(".rejected").exists():
        print(json.dumps({"jsonrpc": "2.0", "id": auth["id"],
                          "error": {"code": -32000, "message": "private account detail"}}), flush=True)
        sys.exit(1)
    if not binary.with_suffix(".no-token").exists():
        session = Path(os.environ["HOME"]) / ".gemini/antigravity-cli"
        session.mkdir(parents=True)
        (session / "antigravity-oauth-token").touch()
    print(json.dumps({"jsonrpc": "2.0", "id": auth["id"], "result": {}}), flush=True)
    sys.stdin.read()
    sys.exit(0)
if sys.argv[-1] == "login":
    binary.with_suffix(".started").touch()
    while not allowed.exists():
        sleep(0.02)
    if binary.stem == "codex":
        assert sys.argv[1:3] == ["-c", 'cli_auth_credentials_store="file"']
        config = Path(os.environ["CODEX_HOME"])
        config.mkdir()
        (config / "auth.json").write_text("{}")
    sys.exit(0)
sys.exit(2)
"""


@pytest.fixture
def fake_home(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr(Path, "home", staticmethod(lambda: home))
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("PATH", "")
    monkeypatch.setenv("LOCALAPPDATA", str(home / "AppData/Local"))
    monkeypatch.setenv("MISE_DATA_DIR", str(home / ".local/share/mise"))
    return home


@pytest.fixture
def fake_auth(fake_home, monkeypatch):
    popen = subprocess.Popen
    monkeypatch.setattr(cli, "unavailable_reason", lambda _: None)
    monkeypatch.setattr(cli, "read_agy_session", lambda: None)
    monkeypatch.setattr(conexion, "_job", None)
    monkeypatch.setattr(conexion, "POLL_SECONDS", 0.08)
    # The fake CLIs are Python scripts, which the real sandbox would skip.
    monkeypatch.setattr(cli, "native", lambda _: True)
    if os.name == "nt":
        # Windows requires a native executable; use Python to launch the fake.
        monkeypatch.setattr(conexion.subprocess, "Popen", lambda argv, **kw: popen(
            [sys.executable, *argv], **kw
        ))

    def create(provider):
        bin_dir = fake_home / ".local/bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        binary = bin_dir / (cli.BINARIES[provider] + (".exe" if os.name == "nt" else ""))
        binary.write_text(f"#!{sys.executable}\n" + FAKE_AUTH, encoding="utf-8")
        binary.chmod(0o700)
        return binary

    yield create
    conexion.cancel(wait=True)


@pytest.mark.parametrize("provider", ("claude_cli", "codex_cli", "antigravity_cli"))
def test_status_from_native_user_install_path(provider, fake_auth, fake_home):
    assert conexion.describe(provider)["installed"] is False
    binary = fake_auth(provider)
    info = conexion.describe(provider)
    assert info["installed"] is True
    assert info["session"] == "signed_out"
    binary.with_suffix(".allow").touch()
    if provider == "codex_cli":
        (fake_home / ".codex").mkdir()
        (fake_home / ".codex/auth.json").touch()
    if provider == "antigravity_cli":
        # Antigravity is signed in when its token file exists (DOJO, 2026-12-03).
        (fake_home / ".gemini/antigravity-cli").mkdir(parents=True)
        (fake_home / ".gemini/antigravity-cli/antigravity-oauth-token").touch()
    info = conexion.describe(provider)
    assert info["session"] == "signed_in"
    assert str(binary) not in repr(info)
    assert "Private CLI output" not in repr(info)


def wait_for(predicate):
    deadline = monotonic() + 5
    while not predicate():
        if monotonic() >= deadline:
            pytest.fail("AI connection worker did not reach expected state")
        sleep(0.02)


@pytest.mark.parametrize("provider, cancel", (
    ("codex_cli", True), ("codex_cli", False), ("claude_cli", False),
    ("antigravity_cli", False), ("antigravity_cli", True),
))
def test_login_polls_and_can_cancel(provider, cancel, fake_auth):
    binary = fake_auth(provider)
    assert conexion.start(provider, "login")
    assert not conexion.start(provider, "login")
    wait_for(lambda: binary.with_suffix(".started").exists())
    if provider == "claude_cli":
        checks = binary.with_suffix(".checks")
        wait_for(lambda: checks.exists() and checks.read_text().count("status") >= 2)
    if cancel:
        conexion.cancel(wait=True)
        assert conexion.status()["state"] == "cancelled"
    else:
        binary.with_suffix(".allow").touch()
        wait_for(lambda: conexion.status()["state"] == "done")
        assert conexion.session_status(provider) == "signed_in"


def test_login_timeout(fake_auth, monkeypatch):
    fake_auth("codex_cli")
    monkeypatch.setattr(conexion, "JOB_TIMEOUT", 0.25)
    assert conexion.start("codex_cli", "login")
    wait_for(lambda: conexion.status()["state"] == "timeout")


@pytest.mark.parametrize("platform", ("linux", "darwin", "win32"))
def test_installer_sources_use_official_https(platform, monkeypatch):
    monkeypatch.setattr(instaladores.sys, "platform", platform)
    for provider, installer in instaladores.INSTALLERS.items():
        assert instaladores.official_url(instaladores.source(provider))
        assert instaladores.official_url(installer.page)
        command = instaladores.command(provider, Path("script path"))
        assert command.count("script path") == 1
    assert not instaladores.official_url("http://claude.ai/install.sh")
    assert not instaladores.official_url("https://claude.ai@example.com/install.sh")
    assert not instaladores.official_url("https://claude.ai.example.com/install.sh")


def test_reject_installer_redirect_official_host_boundary(tmp_path, monkeypatch):
    requests = []

    def respond(request):
        requests.append(str(request.url))
        return httpx.Response(302, headers={"Location": "https://example.com/install.sh"})

    client = httpx.Client
    monkeypatch.setattr(instaladores.httpx, "Client", lambda **kw: client(
        transport=httpx.MockTransport(respond), **kw
    ))
    with pytest.raises(ValueError, match="Unofficial installer"):
        instaladores.download("claude_cli", tmp_path, Event(), monotonic() + 5)
    assert requests == [instaladores.source("claude_cli")]
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(("platform", "bwrap", "works", "codex_reason", "agy_reason"), (
    ("win32", None, False, "ai_cli_needs_appcontainer", "ai_cli_needs_appcontainer"),
    ("win32", None, True, None, None),
    ("darwin", None, False, "ai_cli_macos_pending", "ai_cli_macos_pending"),
    ("linux", None, False, "ai_cli_needs_bwrap", "ai_cli_needs_bwrap"),
    ("linux", "/usr/bin/bwrap", False, "ai_cli_needs_bwrap", "ai_cli_needs_bwrap"),
    ("linux", "/usr/bin/bwrap", True, None, None),
))
def test_cli_availability(platform, bwrap, works, codex_reason, agy_reason, monkeypatch):
    monkeypatch.setattr(cli, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(cli.shutil, "which", lambda name: bwrap if name == "bwrap" else None)
    monkeypatch.setattr(cli, "bwrap_works", lambda _: works)
    monkeypatch.setattr(cli, "appcontainer_works", lambda: works)
    assert cli.unavailable_reason("claude_cli") is None
    for provider, reason in (("codex_cli", codex_reason), ("antigravity_cli", agy_reason)):
        assert cli.unavailable_reason(provider) == reason
        if reason:
            info = conexion.describe(provider)
            assert info["unavailable"] == reason
            assert not info["installed"]
            assert info["installer"] is info["download_page"] is info["login_command"] is None
            with pytest.raises(cli.ErrorIA, match=reason):
                cli.run(provider, None, "", 1)


@pytest.mark.parametrize("provider", ("codex_cli", "antigravity_cli"))
def test_windows_completion_dispatches_to_appcontainer(provider, monkeypatch):
    def run_windows(name, binary, build, prompt, timeout, output_file):
        assert (name, binary, prompt, timeout, output_file) == (
            provider, "provider.exe", "prompt", 1, "answer.txt",
        )
        return "answer"

    monkeypatch.setattr(cli, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(cli, "executable", lambda _: "provider.exe")
    monkeypatch.setattr(cli, "appcontainer_works", lambda: True)
    monkeypatch.setattr(cli, "run_windows", run_windows)
    assert cli.run(provider, None, "prompt", 1, output_file="answer.txt") == "answer"


@pytest.mark.parametrize("provider", ("codex_cli", "claude_cli"))
def test_linux_bwrap_keeps_network_and_mounts_only_provider_files(provider, fake_home, tmp_path, monkeypatch):
    monkeypatch.setattr(cli.sys, "platform", "linux")
    monkeypatch.setattr(cli.shutil, "which", lambda name: "/usr/bin/bwrap" if name == "bwrap" else None)
    monkeypatch.setattr(cli, "bwrap_works", lambda _: True)
    (fake_home / ".codex").mkdir()
    auth = fake_home / ".codex/auth.json"
    auth.touch()
    for name in (".codex/config.toml", ".codex/history.jsonl", ".claude.json"):
        (fake_home / name).touch()
    for name in (".codex/sessions", ".claude", ".gemini"):
        (fake_home / name).mkdir()
    (fake_home / ".ssh").mkdir()
    root = tmp_path / "request"
    workspace = root / "workspace"
    workspace.mkdir(parents=True)
    binary = str(tmp_path / "binary")
    env = {"HOME": str(fake_home), "CODEX_HOME": "/custom/config"}
    command = cli.sandbox_command(provider, binary, ["mock"], env, root)
    assert command[0] == "/usr/bin/bwrap"
    assert command[-3:] == ["--", binary, "mock"]
    assert command[command.index("--chdir") + 1] == str(root / "workspace")
    assert "--unshare-net" not in command and "--unshare-all" not in command
    binds = [(flag, command[index + 1], command[index + 2])
             for index, flag in enumerate(command) if flag in {"--bind", "--ro-bind", "--ro-bind-try"}]
    user_binds = [mount for mount in binds if Path(mount[1]).is_relative_to(fake_home)]
    if provider == "codex_cli":
        config = workspace / ".codex"
        assert env["HOME"] == str(root / "home")
        assert env["CODEX_HOME"] == str(config)
        assert not list(config.iterdir())
        assert user_binds == [("--ro-bind", str(auth), str(config / "auth.json"))]
    else:
        assert env["HOME"] == str(fake_home) and "CODEX_HOME" not in env
        assert user_binds == [("--bind", str(fake_home / name), str(fake_home / name))
                              for name in (".claude", ".claude.json")]


def test_claude_installer_redirect_host_is_allowed():
    # claude.ai/install.ps1 and install.sh redirect here; v0.1.0 rejected it.
    assert instaladores.official_url("https://downloads.claude.ai/claude-code-releases/bootstrap.ps1")
    assert not instaladores.official_url("https://downloads.claude.ai.evil.example/bootstrap.ps1")


def test_antigravity_sandbox_mounts_only_its_token(tmp_path, monkeypatch):
    home = tmp_path / "home"
    token = home / ".gemini/antigravity-cli/antigravity-oauth-token"
    token.parent.mkdir(parents=True)
    token.write_text("token")
    (home / ".gemini/antigravity-cli/conversation_summaries.db").write_text("private")
    monkeypatch.setattr(cli.Path, "home", lambda: home)
    monkeypatch.setattr(cli, "sys", SimpleNamespace(platform="linux"))
    monkeypatch.setattr(cli, "unavailable_reason", lambda _: None)
    monkeypatch.setattr(cli.shutil, "which", lambda name: "/usr/bin/bwrap" if name == "bwrap" else None)
    root = tmp_path / "job"
    (root / "workspace").mkdir(parents=True)
    env = {}
    command = cli.sandbox_command("antigravity_cli", "/usr/bin/true", ["-p"], env, root)
    mounted = [command[i + 1] for i, arg in enumerate(command) if arg in ("--bind", "--ro-bind")]
    assert str(token.resolve()) in mounted
    assert command[command.index(str(token.resolve())) - 1] == "--ro-bind"
    assert not any("conversation_summaries" in path for path in mounted)
    assert str(home.resolve()) not in mounted
    assert env["HOME"] == str(root / "home")


def test_windows_codex_installer_inherits_platform_marker(monkeypatch):
    monkeypatch.setattr(cli, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setenv("OS", "Windows_NT")
    monkeypatch.setenv("OPENAI_API_KEY", "private-key")
    installer_env = cli.environment(desktop=True)
    assert installer_env["OS"] == "Windows_NT"
    assert "OPENAI_API_KEY" not in installer_env


def test_antigravity_connection_gives_terminal_command(fake_auth):
    fake_auth("antigravity_cli")
    assert conexion.describe("antigravity_cli")["login_command"] == "agy"


def test_antigravity_login_requires_a_usable_token(fake_auth):
    binary = fake_auth("antigravity_cli")
    binary.with_suffix(".no-token").touch()
    binary.with_suffix(".allow").touch()
    assert conexion.start("antigravity_cli", "login")
    wait_for(lambda: conexion.status()["state"] == "failed")
    assert conexion.session_status("antigravity_cli") == "signed_out"
    assert conexion.status()["detail"] == "agy_no_session"


@pytest.mark.skipif(sys.platform != "linux", reason="Linux login uses file storage")
def test_antigravity_login_passes_unavailable_bus_to_process(fake_auth, monkeypatch):
    monkeypatch.setenv("DBUS_SESSION_BUS_ADDRESS", "unix:path=/unused")
    binary = fake_auth("antigravity_cli")
    binary.with_suffix(".check-bus").touch()
    binary.with_suffix(".allow").touch()
    assert conexion.start("antigravity_cli", "login")
    wait_for(lambda: conexion.status()["state"] == "done")
    assert os.environ["DBUS_SESSION_BUS_ADDRESS"] == "unix:path=/unused"


@pytest.mark.parametrize(("blob", "expected"), [
    (AGY_SESSION, AGY_SESSION),
    (b'{"token":{"access_token":"test-access"}}', None),
    (b'{"token":{"access_token":"test-access","refresh_token":" "}}', None),
    (b'\xff\x00', None),
    (AGY_SESSION[:-1] + b',"expires_in":NaN}', None),
    (AGY_SESSION.ljust(llavero_windows.MAX_BLOB_SIZE + 1), None),
])
def test_antigravity_keyring_blob_validation(blob, expected):
    assert llavero_windows.validate_blob(blob) == expected


@pytest.mark.parametrize(("file_present", "blob", "status"), [
    (True, None, "signed_in"),
    (False, AGY_SESSION, "signed_in"),
    (False, None, "signed_out"),
])
def test_antigravity_windows_session_status(tmp_path, monkeypatch, file_present, blob, status):
    token = tmp_path / "antigravity-oauth-token"
    if file_present:
        token.touch()
    reads = []

    def read_session():
        reads.append(True)
        return blob

    monkeypatch.setattr(cli, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(cli, "agy_token_file", lambda: token if token.is_file() else None)
    monkeypatch.setattr(cli, "read_agy_session", read_session)
    assert conexion.session_status("antigravity_cli") == status
    assert bool(reads) is not file_present


@pytest.mark.parametrize("fail", [False, True])
def test_antigravity_windows_stages_keyring_session(tmp_path, monkeypatch, fail):
    sources = []
    secured = []

    def permissions(path, owner):
        assert not list(path.iterdir())
        assert owner == "owner"
        secured.append(path)

    def run(provider, root, binary, flags, stdin, timeout, session_source, *, output_file):
        assert provider == "antigravity_cli"
        assert session_source.parent == secured[0]
        assert not session_source.is_relative_to(root)
        assert session_source.read_bytes() == AGY_SESSION
        sources.append(session_source)
        if fail:
            raise TimeoutError
        return "response"

    appcontainer = SimpleNamespace(run=run, permissions=permissions, owner_sid=lambda _: "owner")
    monkeypatch.setitem(sys.modules, "servidor.ia.appcontainer", appcontainer)
    monkeypatch.setattr("servidor.ia.appcontainer", appcontainer, raising=False)
    monkeypatch.setattr(cli, "agy_token_file", lambda: None)
    monkeypatch.setattr(cli, "read_agy_session", lambda: AGY_SESSION)
    binary = str(tmp_path / "agy.exe")
    build = lambda _root, prompt: ([], prompt)
    if fail:
        with pytest.raises(TimeoutError):
            cli.run_windows("antigravity_cli", binary, build, "prompt", 2, None)
    else:
        assert cli.run_windows("antigravity_cli", binary, build, "prompt", 2, None) == "response"
    assert not sources[0].exists()
    assert not secured[0].exists()


@pytest.mark.parametrize(("flag", "detail"), [
    (".incompatible", "agy_incompatible"), (".rejected", "agy_rejected"),
])
def test_antigravity_distinguishes_incompatible_acp_from_rejected_sign_in(fake_auth, fake_home, flag, detail):
    binary = fake_auth("antigravity_cli")
    token = fake_home / ".gemini/antigravity-cli/antigravity-oauth-token"
    token.parent.mkdir(parents=True)
    token.touch()
    binary.with_suffix(".allow").touch()
    binary.with_suffix(flag).touch()
    assert conexion.describe("antigravity_cli")["session"] == "signed_in"
    assert conexion.start("antigravity_cli", "login")
    wait_for(lambda: conexion.status()["state"] == "failed")
    assert conexion.status() == {"provider": "antigravity_cli", "action": "login",
                                 "state": "failed", "detail": detail}


def test_codex_installer_reports_known_failure_without_disclosing_output(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "unavailable_reason", lambda _: None)
    monkeypatch.setattr(conexion, "_job", None)
    monkeypatch.setattr(conexion, "POLL_SECONDS", 0.08)
    monkeypatch.setattr(instaladores, "download", lambda *args: tmp_path / "unused.ps1")
    monkeypatch.setattr(instaladores, "command", lambda *_: [sys.executable, "-c",
                        "import sys; print('Cannot replace older standalone install without confirmation: private-path'); sys.exit(1)"])
    monkeypatch.setattr(conexion.shutil, "which", lambda *args, **kwargs: str(sys.executable))
    monkeypatch.setattr(cli, "executable", lambda _: None)
    assert conexion.start("codex_cli", "install")
    wait_for(lambda: conexion.status()["state"] == "failed")
    assert conexion.status() == {"provider": "codex_cli", "action": "install", "state": "failed",
                                 "detail": "existing_codex", "exit_code": 1}
