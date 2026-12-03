# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Run the production AppContainer launcher against a real Windows user profile."""

import sys

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Requires Windows AppContainer")


@pytest.mark.parametrize("provider", ("codex_cli", "antigravity_cli"))
def test_appcontainer_blocks_user_profile_access(provider):
    import subprocess

    from servidor.ia import appcontainer

    try:
        assert appcontainer.isolation_probe(provider)
    except subprocess.CalledProcessError as error:
        pytest.fail(f"probe exit {error.returncode}: {error.output!r}")
