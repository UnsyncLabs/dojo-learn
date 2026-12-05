# SPDX-License-Identifier: MIT
# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""The pre-publish check flags private data and leaves ordinary text alone."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("check_public", Path(__file__).parents[1] / "herramientas/check_public.py")
check_public = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_public)


def test_flags_private_data():
    for line in ["see /home/alice/project/x.py", "server at 192.168.1.20", "host 10.1.2.3:8000",
                 "https://claude.ai/code/session_abc", "Claude-Session: x", "fixes ABC-012b",
                 "key AIza" + "A" * 35, "-----BEGIN OPENSSH PRIVATE KEY-----"]:
        assert check_public.scan(line), line


def test_ignores_public_text():
    for line in ["UTF-8 text", "SHA-256 hash", "GPL-2.0 with Classpath Exception", "version 0.4.0",
                 "listen on 127.0.0.1", "C++17 and Java 21", "1.10.200.300 is not an address"]:
        assert not check_public.scan(line), line
