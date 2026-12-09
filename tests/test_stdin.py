# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Claude (Opus 5.5)
"""Interactive input() sessions between the page and the Python worker."""

import asyncio

from servidor import stdin


def test_line_reaches_the_waiting_worker():
    async def scenario():
        token = stdin.open_session()
        waiting = asyncio.create_task(stdin.wait_line(token, 2))
        await asyncio.sleep(0.01)
        assert stdin.send(token, "30")
        assert await waiting == "30"
        # Nothing typed yet: the worker is told to ask again.
        assert await stdin.wait_line(token, 0.01) is False
        stdin.close(token)
        assert await stdin.wait_line(token, 1) is None
        assert not stdin.send(token, "late")
    asyncio.run(scenario())


def test_close_wakes_a_waiting_worker_with_eof():
    async def scenario():
        token = stdin.open_session()
        waiting = asyncio.create_task(stdin.wait_line(token, 2))
        await asyncio.sleep(0.01)
        stdin.close(token)
        assert await waiting is None
    asyncio.run(scenario())


def test_rejects_multiline_and_huge_lines_and_limits_sessions():
    token = stdin.open_session()
    assert not stdin.send(token, "a\nb")
    assert not stdin.send(token, "x" * (stdin.MAX_LINE + 1))
    assert not stdin.send("unknown", "1")
    tokens = [stdin.open_session() for _ in range(stdin.MAX_SESSIONS + 2)]
    assert len(stdin._sessions) <= stdin.MAX_SESSIONS
    assert tokens[-1] in stdin._sessions
    for item in tokens:
        stdin.close(item)
