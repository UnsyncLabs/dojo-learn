# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Offline transport, schema and subprocess coverage for the AI providers."""

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
import yaml

from servidor import ia, perfil
from servidor.ia import cli, rest, secrets
from servidor.ia.secrets import KEY_NAMES

SECRET = "private-test-credential-never-log"
SCHEMA = {
    "type": "object", "required": ["answer"], "additionalProperties": False,
    "properties": {"answer": {"type": "string", "maxLength": 10}},
}
RESULT = {"answer": "OK"}
API = {
    "anthropic_api": ("https://api.anthropic.com/v1/messages", "x-api-key", SECRET),
    "openai_api": ("https://api.openai.com/v1/responses", "Authorization", "Bearer " + SECRET),
    "gemini_api": (
        "https://generativelanguage.googleapis.com/v1beta/models/test-model:generateContent",
        "x-goog-api-key", SECRET,
    ),
}
CHAT_URLS = {
    "groq_api": "https://api.groq.com/openai/v1/chat/completions",
    "openrouter_api": "https://openrouter.ai/api/v1/chat/completions",
}


@pytest.fixture
def profile(tmp_path, monkeypatch):
    monkeypatch.setattr(secrets, "_keyring_backend", lambda: None)
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path / "data"))
    data = tmp_path / "data"
    data.mkdir()
    for name in KEY_NAMES.values():
        monkeypatch.delenv(name, raising=False)

    def choose(provider, model=None):
        options = {"proveedor": provider}
        if model:
            options["modelos"] = {"rapido": model, "listo": model}
        (data / "perfil.yaml").write_text(yaml.safe_dump({"ia": options}))
        return data

    return choose


def complete(schema=SCHEMA, timeout=2):
    return ia.completar("Prompt", "System", esquema=schema, nivel="rapido", idioma="en", timeout_s=timeout)


def test_antigravity_windows_settings_accept_keyring_session(profile, monkeypatch):
    profile("antigravity_cli")
    monkeypatch.setattr(cli, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(cli, "appcontainer_works", lambda: True)
    monkeypatch.setattr(cli, "executable", lambda _: "agy.exe")
    monkeypatch.setattr(cli, "agy_token_file", lambda: None)
    monkeypatch.setattr(cli, "read_agy_session", lambda: b"validated session")
    assert ia.status()["disponible"]


def mock_transport(monkeypatch, handler):
    client_type = httpx.AsyncClient
    monkeypatch.setattr(rest.httpx, "AsyncClient", lambda **kwargs: client_type(
        transport=httpx.MockTransport(handler), **kwargs))


def test_slow_retry_leaves_time_for_next_provider(profile, monkeypatch):
    data = profile("anthropic_api", "test-model")
    config = yaml.safe_load((data / "perfil.yaml").read_text())
    config["ia"]["prioridad"] = [
        {"proveedor": "anthropic_api", "activo": True},
        {"proveedor": "groq_api", "activo": True},
    ]
    (data / "perfil.yaml").write_text(yaml.safe_dump(config))
    monkeypatch.setenv(KEY_NAMES["anthropic_api"], SECRET)
    monkeypatch.setenv(KEY_NAMES["groq_api"], SECRET)

    budgets = []
    first_host = "api.anthropic.com"

    async def respond(request):
        budgets.append((request.url.host, request.extensions["timeout"]["read"]))
        if request.url.host == first_host:
            if len(budgets) == 1:
                await asyncio.sleep(0.05)
                return httpx.Response(503)
            await asyncio.sleep(60)
            pytest.fail("The stalled retry was not cancelled")
        return httpx.Response(200, json=api_payload("groq_api", "OK", None))

    mock_transport(monkeypatch, respond)
    assert complete(schema=None, timeout=1.2) == "OK"
    assert [host for host, _ in budgets] == [first_host, first_host, "api.groq.com"]
    # Windows timers tick about every 15 ms, so allow a small overshoot.
    assert 0.4 < budgets[-1][1] <= 0.65


def api_payload(provider, result, schema):
    text = json.dumps(result) if schema else result
    if provider == "anthropic_api":
        return {"stop_reason": "end_turn", "content": [
            {"type": "thinking"}, {"type": "text", "text": text}]}
    if provider == "openai_api":
        return {"status": "completed", "output": [
            {"type": "reasoning"}, {"type": "message", "content": [{"type": "output_text", "text": text}]}]}
    if provider in CHAT_URLS:
        return {"choices": [{"finish_reason": "stop", "message": {"content": text, "reasoning": "private"}}]}
    return {"candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": text}]}}]}


@pytest.mark.parametrize("provider", API)
@pytest.mark.parametrize("schema", [None, SCHEMA], ids=["text", "structured"])
def test_api_request_and_response(provider, schema, profile, monkeypatch):
    profile(provider, "test-model")
    monkeypatch.setenv(KEY_NAMES[provider], SECRET)
    result = RESULT if schema else "OK"
    requests = []

    def respond(request):
        requests.append(request)
        assert request.method == "POST"
        url, header, expected = API[provider]
        assert str(request.url) == url and request.headers[header] == expected
        assert SECRET.encode() not in request.content
        body = json.loads(request.content)
        assert "Write all prose in English" in request.content.decode()
        assert "Prompt" in request.content.decode()
        # Windows clocks can round the remaining time a hair above 2 s.
        assert 1.9 < request.extensions["timeout"]["read"] <= 2 + 1e-6
        if provider == "anthropic_api":
            assert request.headers["anthropic-version"] == "2023-06-01"
            assert body["model"] == "test-model"
            if schema:
                output = body["output_config"]["format"]
                assert output["type"] == "json_schema"
                assert output["schema"]["properties"]["answer"] == {
                    "type": "string", "description": "At most 10 characters.",
                }
                assert output["schema"]["additionalProperties"] is False
            else:
                assert "output_config" not in body
        elif provider == "openai_api":
            assert body["model"] == "test-model" and body["store"] is False
            if schema:
                assert body["text"]["format"] == {"type": "json_schema", "name": "dojo_response",
                                                  "strict": True, "schema": SCHEMA}
            else:
                assert "text" not in body
        elif schema:
            config = body["generationConfig"]
            assert config["responseMimeType"] == "application/json"
            assert config["responseSchema"]["properties"] == {"answer": {"type": "STRING", "description": "At most 10 characters."}}
        else:
            assert "generationConfig" not in body
        return httpx.Response(200, json=api_payload(provider, result, schema))

    mock_transport(monkeypatch, respond)
    assert complete(schema) == result
    assert len(requests) == 1


@pytest.mark.parametrize("provider,model", [
    ("groq_api", "openai/gpt-oss-120b"),
    ("openrouter_api", "openrouter/free"),
    ("openrouter_api", "vendor/custom-model:free"),
])
@pytest.mark.parametrize("schema", [None, SCHEMA], ids=["text", "structured"])
def test_chat_adapter_contract(provider, model, schema, profile, monkeypatch):
    data = profile(None)
    ia.configure(provider, SECRET, model=model)
    result = RESULT if schema else "OK"
    seen = []

    def respond(request):
        seen.append(request)
        assert str(request.url) == CHAT_URLS[provider] and request.method == "POST"
        assert request.headers["Authorization"] == "Bearer " + SECRET
        assert SECRET.encode() not in request.content
        body = json.loads(request.content)
        assert body["model"] == model
        system, user = body["messages"]
        assert system["role"] == "system" and "Write all prose in English" in system["content"]
        assert user == {"role": "user", "content": "Prompt"}
        if schema:
            assert body["response_format"] == {"type": "json_object"}
            assert json.loads(system["content"].splitlines()[-1]) == schema
        else:
            assert "response_format" not in body
        return httpx.Response(200, json=api_payload(provider, result, schema))

    mock_transport(monkeypatch, respond)
    assert complete(schema) == result
    assert len(seen) == 1
    stored = data / "claves.env"
    assert stored.read_text().splitlines() == [f"{KEY_NAMES[provider]}={SECRET}"]
    if os.name != "nt":
        assert stored.stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("provider", CHAT_URLS)
@pytest.mark.parametrize("status,message,code,count", [
    (401, "invalid key", "sin_clave", 1),
    (429, "Rate limit reached for requests per day (RPD)", "cupo_diario", 1),
    (429, "Rate limit exceeded: free-models-per-day", "cupo_diario", 1),
    (429, "The model is overloaded", "proveedor_saturado", 1),
    (429, "Requests per minute", "limite", 2),
    (503, "Service unavailable", "proveedor_saturado", 1),
    (500, "Internal server error", "proveedor", 2),
])
def test_chat_adapter_sanitizes_errors(provider, status, message, code, count, profile, monkeypatch, caplog):
    profile(provider)
    with pytest.raises(ia.ErrorIA, match="sin_clave"):
        complete()
    monkeypatch.setenv(KEY_NAMES[provider], SECRET)
    seen = []

    def respond(request):
        seen.append(request)
        return httpx.Response(status, json={"error": {"message": f"{message} ({SECRET})"}})

    mock_transport(monkeypatch, respond)
    with pytest.raises(ia.ErrorIA, match=f"^{code}$"):
        complete()
    assert len(seen) == count
    assert SECRET not in caplog.text


@pytest.mark.parametrize("alternate,configured_model,backup_model,success", [
    ("groq_api", "openai/gpt-oss-20b", "openai/gpt-oss-20b", True),
    ("openrouter_api", "vendor/paid-model", "openrouter/free", True),
    ("groq_api", None, "openai/gpt-oss-120b", False),
    ("openai_api", "paid-model", None, False),
    ("anthropic_api", None, None, False),
    (None, None, None, False),
])
def test_free_provider_fallback_is_single_and_uses_only_free_models(
    alternate, configured_model, backup_model, success, profile, monkeypatch
):
    profile(None)
    perfil.save_preferences(free_fallback=True)
    if alternate:
        ia.configure(alternate, "backup-key", model=configured_model)
    if alternate == "groq_api":
        ia.configure("openrouter_api", "unused-router-key")
    ia.configure("gemini_api", "original-key")
    seen = []

    def respond(request):
        seen.append(request.url.host)
        if request.url.host == "generativelanguage.googleapis.com":
            assert request.headers["x-goog-api-key"] == "original-key"
            return httpx.Response(429, json={"error": {"message": "Daily quota exceeded."}})
        assert str(request.url) == CHAT_URLS[alternate]
        assert request.headers["Authorization"] == "Bearer backup-key"
        assert json.loads(request.content)["model"] == backup_model
        if success:
            return httpx.Response(200, json=api_payload(alternate, RESULT, SCHEMA))
        return httpx.Response(429, json={"error": {"message": "Requests per minute"}})

    mock_transport(monkeypatch, respond)
    if success:
        assert complete() == RESULT
    else:
        with pytest.raises(ia.ErrorIA, match="gemini_cupo_diario"):
            complete()
    assert seen == ["generativelanguage.googleapis.com"] + (
        [httpx.URL(CHAT_URLS[alternate]).host] if backup_model else [])
    assert ia.status()["proveedor"] == "gemini_api"


@pytest.mark.parametrize("provider", API)
@pytest.mark.parametrize("statuses, code", [
    ([401], "sin_clave"), ([429, 429], "limite"), ([500, 503], "proveedor"),
    ([503, 200], None), ([200], "respuesta_invalida"),
])
def test_api_error_retry_and_no_key_leaks(provider, statuses, code, profile, monkeypatch, caplog):
    profile(provider, "test-model")
    monkeypatch.setenv(KEY_NAMES[provider], SECRET)
    if provider == "gemini_api" and 503 in statuses:
        statuses = statuses[:statuses.index(503) + 1]
        code = "gemini_saturado"
    seen = []

    def respond(request):
        status = statuses[len(seen)]
        seen.append(status)
        result = RESULT if code is None else {"answer": SECRET}
        return httpx.Response(status, json=api_payload(provider, result, SCHEMA))

    mock_transport(monkeypatch, respond)
    with caplog.at_level("DEBUG"):
        if code:
            with pytest.raises(ia.ErrorIA, match=code) as error:
                complete()
            assert SECRET not in str(error.value)
        else:
            assert complete() == RESULT
    assert seen == statuses
    assert SECRET not in caplog.text


def test_rest_timeout(profile, monkeypatch):
    profile("anthropic_api")
    monkeypatch.setenv("ANTHROPIC_API_KEY", SECRET)

    def respond(request):
        raise httpx.ReadTimeout("provider text " + SECRET, request=request)

    mock_transport(monkeypatch, respond)
    with pytest.raises(ia.ErrorIA, match="tiempo"):
        complete()


@pytest.mark.parametrize("value", [
    {}, {"answer": True}, {"answer": "too long for this schema"},
    {"answer": "OK", "extra": "ignored?"}, '{"answer":}',
])
def test_schema_validation(value):
    with pytest.raises(ia.ErrorIA, match="respuesta_invalida"):
        ia.validate(value, SCHEMA)


@pytest.mark.skipif(os.name == "nt", reason="requires POSIX file mode bits")
def test_insecure_credentials_are_reported(profile, monkeypatch):
    data = profile("anthropic_api")
    path = data / "claves.env"
    path.write_text(f"ANTHROPIC_API_KEY={SECRET}\n")
    path.chmod(0o644)
    assert ia.status()["motivo"] == "proveedor"
    with pytest.raises(secrets.KeyFileError, match="claves.env"):
        ia.model_preferences()
    with pytest.raises(ia.ErrorIA, match="proveedor"):
        complete()
    path.chmod(0o600)
    assert ia.status()["disponible"]
    monkeypatch.setenv("ANTHROPIC_API_KEY", "environment-first")
    assert ia.get_key("anthropic_api") == "environment-first"


def test_openai_models_have_no_defaults(profile, monkeypatch):
    profile("openai_api")
    monkeypatch.setenv("OPENAI_API_KEY", SECRET)
    assert ia.status()["motivo"] == "configura_modelos"
    assert ia.status()["nivel_modelos"] == {"rapido": None, "listo": None}


FAKE_CLI = r"""
import json
import os
from pathlib import Path
import sys
import time

args = sys.argv[1:]
stdin = sys.stdin.read()
name = Path(sys.argv[0]).name
if args[:2] == ["debug", "prompt-input"]:
    assert stdin == "Report-only local diagnostic."
    assert list(Path(os.environ["CODEX_HOME"]).iterdir()) == []
    assert not os.listdir()
    manifest = [{"type": "message"}]
    if EXPOSE_TOOLS is True:
        manifest.append({"type": "additional_tools", "tools": [{"name": "example_tool"}]})
    elif EXPOSE_TOOLS is False:
        manifest.append({"type": "additional_tools", "tools": []})
    print(json.dumps(manifest))
    sys.exit(0)
event = {"args": args, "stdin": stdin, "files": os.listdir(), "env": list(os.environ),
         "workspace": str(Path.cwd())}
if name == "codex" and "--output-schema" in args:
    event["schema"] = json.loads(Path(args[args.index("--output-schema") + 1]).read_text())
elif "--json-schema" in args:
    event["schema"] = json.loads(args[args.index("--json-schema") + 1])
if name == "agy":
    agent = args[args.index("--agent") + 1]
    root = Path(args[args.index("--add-dir") + 1])
    event["agent"] = (root / ".agents" / "agents" / (agent + ".md")).read_text()
Path(LOG).write_text(json.dumps(event))
if SLOW:
    time.sleep(5)
if name == "codex":
    Path(args[args.index("--output-last-message") + 1]).write_text('{"answer":"OK"}')
elif name == "agy":
    print(json.dumps({"event": "result", "result": {"status": "SUCCESS", "structured_output": {"answer": "OK"}}}))
else:
    print(json.dumps({"status": "SUCCESS", "is_error": False, "structured_output": {"answer": "OK"}}))
"""


@pytest.fixture
def fake_cli(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ.get("PATH", ""))
    monkeypatch.setattr(cli, "unavailable_reason", lambda _: None)
    monkeypatch.setattr(cli, "codex_auth_file", lambda: tmp_path / "auth.json")
    monkeypatch.setattr(cli, "agy_token_file", lambda: tmp_path / "antigravity-oauth-token")
    monkeypatch.setattr(cli, "sandbox_command", lambda _, binary, flags, env, root: [binary, *flags])
    # The fake CLIs are Python scripts, which the real sandbox would skip.
    monkeypatch.setattr(cli, "native", lambda _: True)

    if os.name == "nt":
        # A Windows Python process does not dispatch a script by its shebang.
        # The real Windows launcher is exercised by test_appcontainer.py.
        popen = cli.subprocess.Popen
        monkeypatch.setattr(cli, "ISOLATED_CLIS", set())
        monkeypatch.setattr(cli, "executable", lambda provider: str(tmp_path / cli.BINARIES[provider]))
        monkeypatch.setattr(cli, "codex_answer", lambda path: path.read_text(encoding="utf-8"))

        def run_script(argv, **options):
            return popen([sys.executable, *argv], **options)

        monkeypatch.setattr(cli, "subprocess", SimpleNamespace(
            Popen=run_script, PIPE=subprocess.PIPE, DEVNULL=subprocess.DEVNULL,
            CalledProcessError=subprocess.CalledProcessError,
            TimeoutExpired=subprocess.TimeoutExpired, CREATE_NO_WINDOW=subprocess.CREATE_NO_WINDOW,
        ))

    def make(provider, slow=False, expose_tools=False):
        log = tmp_path / "cli.json"
        executable = tmp_path / cli.BINARIES[provider]
        executable.write_text(f"#!{sys.executable}\nLOG = {str(log)!r}\nSLOW = {slow!r}\nEXPOSE_TOOLS = {expose_tools!r}\n" + FAKE_CLI)
        executable.chmod(0o700)
        for variable in (*KEY_NAMES.values(), "AWS_SECRET_ACCESS_KEY", "ANTHROPIC_AUTH_TOKEN"):
            monkeypatch.setenv(variable, SECRET)
        return log

    return make


@pytest.mark.parametrize("provider", cli.BINARIES)
def test_cli_flags_private_environment_and_empty_workspace(provider, profile, fake_cli):
    profile(provider, "test-model")
    log = fake_cli(provider)
    assert complete() == RESULT
    event = json.loads(log.read_text())
    assert not event["files"]
    assert not Path(event["workspace"]).exists()
    assert not any(name.endswith(("_KEY", "_TOKEN")) for name in event["env"])
    assert event["schema"] == SCHEMA
    args = event["args"]
    if provider == "codex_cli":
        assert args[:4] == ["exec", "--sandbox", "read-only", "--skip-git-repo-check"]
        assert {"--ignore-user-config", "--output-schema", "--ephemeral", "test-model",
                "features.shell_tool=false", "features.plugins=false", 'web_search="disabled"',
                "mcp_servers={}", 'cli_auth_credentials_store="file"'} <= set(args)
        assert args[args.index("-C") + 1] == event["workspace"]
        assert event["stdin"] == "Prompt"
        assert any(arg.startswith("developer_instructions=") and "System" in arg for arg in args)
    elif provider == "claude_cli":
        assert {"-p", "test-model", "--strict-mcp-config", "--safe-mode", "--no-session-persistence"} <= set(args)
        assert args[args.index("--tools") + 1] == ""
        assert args[args.index("--system-prompt") + 1].startswith("System\n")
        assert event["stdin"] == "Prompt"
    else:
        assert {"--input-format", "stream-json", "test-model", "--sandbox", "--disable-slash-commands",
                "--json-schema", "--mode", "plan"} <= set(args)
        assert "Prompt" not in args
        assert json.loads(event["stdin"])["message"]["content"].endswith("Prompt")
        assert "tools: []" in event["agent"] and "mcpServers: []" in event["agent"]
        assert "System\nWrite all prose in English" in event["agent"]


@pytest.mark.parametrize("provider", cli.BINARIES)
def test_cli_timeout(provider, profile, fake_cli):
    profile(provider)
    log = fake_cli(provider, slow=True)
    with pytest.raises(ia.ErrorIA, match="tiempo"):
        complete(timeout=0.5)
    event = json.loads(log.read_text())
    assert "-m" not in event["args"] and "--model" not in event["args"]
    assert not Path(event["workspace"]).exists()


def test_cli_missing(profile, monkeypatch, tmp_path):
    profile("codex_cli")
    monkeypatch.setattr(cli, "unavailable_reason", lambda _: None)
    monkeypatch.setenv("PATH", "")
    monkeypatch.setattr(cli.Path, "home", staticmethod(lambda: tmp_path))
    monkeypatch.setenv("MISE_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert ia.status()["motivo"] == "sin_proveedor"
    with pytest.raises(ia.ErrorIA, match="sin_proveedor"):
        complete()


def test_gemini_invalid_key_400_maps_to_sin_clave(profile, monkeypatch):
    profile("gemini_api", "test-model")
    monkeypatch.setenv(KEY_NAMES["gemini_api"], SECRET)
    mock_transport(monkeypatch, lambda request: httpx.Response(
        400, json={"error": {"code": 400, "status": "INVALID_ARGUMENT",
                             "details": [{"reason": "API_KEY_INVALID"}]}}))
    with pytest.raises(ia.ErrorIA, match="sin_clave"):
        complete()


@pytest.mark.skipif(sys.platform != "linux", reason="The Linux sandbox mounts a single binary")
def test_sandboxed_cli_skips_wrapper_scripts(tmp_path, monkeypatch):
    from servidor.ia import cli

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path / "empty"))
    monkeypatch.delenv("MISE_DATA_DIR", raising=False)
    wrapper = tmp_path / ".local/bin/codex"
    real = tmp_path / ".local/share/mise/installs/codex/global/bin/codex"
    for path, content in ((wrapper, b"#!/bin/sh\nexec mise x -- codex \"$@\"\n"),
                          (real, b"\x7fELF fake binary")):
        path.parent.mkdir(parents=True)
        path.write_bytes(content)
        path.chmod(0o755)
    assert cli.executable("codex_cli") == str(real)


@pytest.mark.skipif(sys.platform != "linux", reason="The Linux sandbox mounts a single binary")
@pytest.mark.parametrize("vendor_path,machine", [
    ("codex/node_modules/@openai/codex-linux-x64/vendor/x86_64-unknown-linux-musl/bin/codex", "x86_64"),
    ("codex-linux-arm64/vendor/aarch64-unknown-linux-musl/bin/codex", "aarch64"),
    ("codex/vendor/x86_64-unknown-linux-musl/codex/codex", "x86_64"),
])
def test_sandboxed_codex_finds_the_native_npm_binary(tmp_path, monkeypatch, vendor_path, machine):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path / "bin"))
    monkeypatch.setenv("MISE_DATA_DIR", str(tmp_path / "mise"))
    monkeypatch.setattr(cli.platform, "machine", lambda: machine)
    scope = tmp_path / "lib/node_modules/@openai"
    launcher = scope / "codex/bin/codex.js"
    launcher.parent.mkdir(parents=True)
    launcher.write_bytes(b"#!/usr/bin/env node\n")
    launcher.chmod(0o755)
    link = tmp_path / "bin/codex"
    link.parent.mkdir()
    link.symlink_to("../lib/node_modules/@openai/codex/bin/codex.js")
    assert cli.executable("codex_cli") is None

    binary = scope / vendor_path
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"\x7fELF fake binary")
    assert cli.executable("codex_cli") is None
    binary.chmod(0o755)
    assert cli.executable("codex_cli") == str(binary)

    binary.write_bytes(b"#!/bin/sh\n")
    assert cli.executable("codex_cli") is None
