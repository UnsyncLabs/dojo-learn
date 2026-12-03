# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""Temporary diagnostics for the AppContainer launcher on Windows CI."""

import sys
import tempfile
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Requires Windows AppContainer")


def attempt(appcontainer, binary, flags, lpac):
    appcontainer.PROCESS_CREATION_ALL_APPLICATION_PACKAGES_OPT_OUT = 1 if lpac else 0
    with tempfile.TemporaryDirectory() as session_dir, \
            tempfile.TemporaryDirectory(prefix="dojo-debug-") as scratch:
        source = Path(session_dir) / "session"
        source.write_bytes(b"x")
        root = Path(scratch).resolve()
        workspace = root / "workspace"
        workspace.mkdir()
        (workspace / "hello.cmd").write_text("@echo from-script\n", encoding="ascii")
        try:
            return repr(appcontainer.run("codex_cli", root, binary, flags, None, 10, source,
                                         merge_errors=True))
        except Exception as error:  # noqa: BLE001
            return f"{type(error).__name__}: {error} {getattr(error, 'output', b'')!r}"


def test_appcontainer_debug():
    from servidor.ia import appcontainer

    system = appcontainer.system_directory()
    where = Path(sys.executable)
    lines = []
    for lpac in (True, False):
        for label, binary, flags in (
            ("cmd echo", system / "cmd.exe", ["/d", "/c", "echo hi"]),
            ("cmd script", system / "cmd.exe", ["/d", "/c", "hello.cmd"]),
            ("cmd ver", system / "cmd.exe", ["/d", "/c", "ver"]),
            ("whoami", system / "whoami.exe", []),
            ("python", where, ["-c", "print(42)"]),
        ):
            lines.append(f"lpac={lpac} {label}: {attempt(appcontainer, binary, flags, lpac)}")
    appcontainer.PROCESS_CREATION_ALL_APPLICATION_PACKAGES_OPT_OUT = 1
    pytest.fail("\n".join(lines))
