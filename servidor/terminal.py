# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Private loopback pairing and portable challenge metadata."""

import asyncio
import hashlib
import json
import os
import re
import secrets
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from servidor.paths import data_dir

TOKEN_HEADER = "X-Dojo-Terminal-Token"
TERMINAL_PATH = "/api/terminal"
BROWSER_PATH = "/api/terminal-ui"
PAIRING_FILE = "terminal.json"
CLAIM_TIMEOUT = 8
CHECK_TIMEOUT = 180
MAX_OUTPUT = 64 * 1024
MAX_DETAIL = 1200
MAX_RESULTS_BODY = 7 * 1024 * 1024


@dataclass
class Check:
    language: str
    code: str
    cases: list
    id: str
    claimed: asyncio.Event
    result: asyncio.Future

    @classmethod
    def create(cls, language, code, cases):
        return cls(language, code, cases, secrets.token_urlsafe(24), asyncio.Event(),
                   asyncio.get_running_loop().create_future())


@dataclass(frozen=True)
class Pairing:
    port: int
    token: str

    @property
    def fingerprint(self):
        return hashlib.sha256(self.token.encode("ascii")).hexdigest()

    @classmethod
    def create(cls, port):
        return cls(port, secrets.token_urlsafe(32))

    @classmethod
    def read(cls):
        file = data_dir() / PAIRING_FILE
        try:
            with file.open(encoding="utf-8") as stream:
                if os.name == "posix" and os.fstat(stream.fileno()).st_mode & 0o777 != 0o600:
                    return None
                record = json.load(stream)
            port, token = record["port"], record["token"]
            if type(port) is int and 0 < port <= 65535 and re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
                return cls(port, token)
        except (OSError, ValueError, KeyError, TypeError):
            pass
        return None

    def save(self):
        folder = data_dir()
        folder.mkdir(parents=True, exist_ok=True)
        # Creating a private temporary file also keeps parallel readers from
        # seeing a partially written token or the old file's permissions.
        stream = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder,
                                             prefix=".terminal-", delete=False)
        temporary = Path(stream.name)
        try:
            with stream:
                if os.name == "posix":
                    os.fchmod(stream.fileno(), 0o600)
                json.dump(asdict(self), stream)
            temporary.replace(folder / PAIRING_FILE)
        finally:
            temporary.unlink(missing_ok=True)


def case_fingerprint(language, cases):
    inputs_and_outputs = [(case["entrada"], case["salida_esperada"]) for case in cases]
    payload = json.dumps([language, inputs_and_outputs], ensure_ascii=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("ascii")).hexdigest()
