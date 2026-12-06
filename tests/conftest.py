# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""Shared test setup."""

import os

# Tests must never read or write the developer's real system keyring.
# Tests that need a keyring patch one in explicitly.
os.environ["PYTHON_KEYRING_BACKEND"] = "keyring.backends.fail.Keyring"
