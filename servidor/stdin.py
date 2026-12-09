# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Claude (Opus 5.5)
"""Interactive input() for the Python worker.

A Web Worker cannot wait for the keyboard, but it can make a synchronous
request. The worker asks the runner origin for the next line and this module
holds that request open until the page sends what the learner typed.
"""

import asyncio
import secrets
from time import monotonic

MAX_SESSIONS = 4
MAX_LINE = 10_000
IDLE_S = 15 * 60
POLL_S = 20  # the worker asks again after an empty answer


class _Session:
    def __init__(self):
        self.lines: asyncio.Queue[str | None] = asyncio.Queue(maxsize=100)
        self.closed = False
        self.used = monotonic()


_sessions: dict[str, _Session] = {}


def _prune():
    now = monotonic()
    for token, session in list(_sessions.items()):
        if session.closed or now - session.used > IDLE_S:
            close(token)
    while len(_sessions) >= MAX_SESSIONS:
        close(min(_sessions, key=lambda token: _sessions[token].used))


def open_session() -> str:
    _prune()
    token = secrets.token_urlsafe(18)
    _sessions[token] = _Session()
    return token


def send(token: str, line: str) -> bool:
    session = _sessions.get(token)
    if session is None or session.closed or len(line) > MAX_LINE or "\n" in line:
        return False
    session.used = monotonic()
    try:
        session.lines.put_nowait(line)
    except asyncio.QueueFull:
        return False
    return True


def close(token: str):
    session = _sessions.pop(token, None)
    if session is not None:
        session.closed = True
        try:
            session.lines.put_nowait(None)  # wakes a waiting worker with EOF
        except asyncio.QueueFull:
            pass


async def wait_line(token: str, timeout_s: float = POLL_S) -> str | None | bool:
    """The next line, None for EOF (session closed), or False to ask again."""
    session = _sessions.get(token)
    if session is None:
        return None
    session.used = monotonic()
    try:
        line = await asyncio.wait_for(session.lines.get(), timeout_s)
    except TimeoutError:
        return False
    return line
