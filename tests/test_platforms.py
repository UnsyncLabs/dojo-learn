# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import subprocess
import sys
from pathlib import Path

import pytest

from servidor import paths


def test_app_import_does_not_require_fcntl():
    script = """
import builtins

original_import = builtins.__import__

def import_without_fcntl(name, globals=None, locals=None, fromlist=(), level=0):
    if name == "fcntl" and (globals or {}).get("__name__", "").startswith("servidor."):
        raise ModuleNotFoundError("fcntl unavailable")
    return original_import(name, globals, locals, fromlist, level)

builtins.__import__ = import_without_fcntl
import servidor.app
"""
    result = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("platform, parts", [
    ("linux", (".local", "share")),
    ("darwin", ("Library", "Application Support")),
    ("win32", ("local-app-data",)),
])
def test_platform_data_directory(platform, parts, monkeypatch, tmp_path):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "local-app-data"))
    assert paths.platform_data_dir(platform) == tmp_path.joinpath(*parts, "dojo-learn")


def test_data_path_prefers_override_and_preserves_checkout(monkeypatch, tmp_path):
    monkeypatch.setattr(paths, "ROOT", tmp_path)
    monkeypatch.setattr(paths, "REPO", True)
    monkeypatch.delenv("DOJO_DATOS", raising=False)
    assert paths.data_dir() == tmp_path / "datos"
    monkeypatch.setattr(paths, "REPO", False)
    assert paths.data_dir() == paths.platform_data_dir(sys.platform).resolve()
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path / "custom"))
    assert paths.data_dir() == tmp_path / "custom"


def test_launcher_uses_an_ephemeral_port_when_8810_is_busy(monkeypatch):
    import errno
    from unittest.mock import Mock, call

    from servidor import launcher

    sock = Mock()
    sock.bind.side_effect = [OSError(errno.EADDRINUSE, "port busy"), None]
    monkeypatch.setattr(launcher.socket, "socket", Mock(return_value=sock))
    assert launcher.listener() is sock
    assert sock.bind.call_args_list == [call(("127.0.0.1", 8810)), call(("127.0.0.1", 0))]
    sock.listen.assert_called_once()
    sock.close.assert_not_called()


def test_launcher_announces_the_bound_port_after_startup(monkeypatch, tmp_path, capsys):
    import asyncio
    import os
    from unittest.mock import Mock

    import uvicorn
    from servidor import launcher

    sock = Mock()
    sock.__enter__ = Mock(return_value=sock)
    sock.__exit__ = Mock(return_value=False)
    sock.getsockname.return_value = ("127.0.0.1", 43123)
    monkeypatch.setattr(launcher, "socket", Mock(wraps=launcher.socket, socket=Mock(return_value=sock)))
    monkeypatch.setattr(launcher, "data_dir", lambda: tmp_path)
    monkeypatch.setattr(sys, "argv", ["dojo", "--no-browser", "--port", "0"])
    monkeypatch.setenv("DOJO_PUERTO", "8810")
    browser = Mock()
    monkeypatch.setattr(launcher.webbrowser, "open", browser)

    class Server:
        def __init__(self, config):
            assert config.port == 43123

        def run(self, sockets):
            asyncio.run(self.startup(sockets=sockets))

        async def startup(self, sockets):
            assert sockets == [sock]
            assert os.environ["DOJO_PUERTO"] == "43123"
            assert capsys.readouterr().out == ""
            self.started = True

    monkeypatch.setattr(uvicorn, "Server", Server)
    assert launcher.main() == 0
    sock.bind.assert_called_once_with(("127.0.0.1", 0))
    sock.listen.assert_called_once()
    assert capsys.readouterr().out == "DOJO_PORT=43123\n"
    browser.assert_not_called()


def test_windows_timeout_targets_the_process_tree(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from servidor import processes

    run = Mock()
    monkeypatch.setattr(processes, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(processes, "subprocess", SimpleNamespace(
        CREATE_NEW_PROCESS_GROUP=512, DEVNULL=subprocess.DEVNULL,
        TimeoutExpired=subprocess.TimeoutExpired, run=run,
    ))
    process = Mock(pid=123)
    process.poll.return_value = None
    assert processes.group_options() == {"creationflags": 512}
    processes.kill_group(process)
    assert run.call_args.args[0][1:] == ["/PID", "123", "/T", "/F"]
    process.kill.assert_called_once()
