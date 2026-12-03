# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Keep the browser release check separate from the native updater."""

import os
import re
import time
import tomllib
from importlib.metadata import version

import httpx

from servidor import perfil
from servidor.paths import REPO, ROOT

RELEASE_API = "https://api.github.com/repos/UnsyncLabs/dojo-learn/releases/latest"
INTERVAL = 24 * 60 * 60
STABLE_VERSION = re.compile(r"v?([0-9]+)\.([0-9]+)\.([0-9]+)")


def installed_version() -> str:
    if REPO:
        with (ROOT / "pyproject.toml").open("rb") as project:
            return tomllib.load(project)["project"]["version"]
    return version("dojo-learn")


VERSION = installed_version()


def desktop() -> bool:
    return os.environ.get("DOJO_DESKTOP") == "1"


def numbers(tag: str) -> tuple[int, ...]:
    match = STABLE_VERSION.fullmatch(tag)
    return tuple(map(int, match.groups())) if match else ()


def available(progress) -> str | None:
    try:
        if desktop() or not perfil.check_updates(perfil.load_profile()):
            return None
    except (OSError, ValueError):
        return None
    if progress.reclamar_comprobacion(int(time.time()), INTERVAL):
        try:
            response = httpx.get(RELEASE_API, headers={"Accept": "application/vnd.github+json"}, timeout=5)
            release = response.raise_for_status().json()
            tag = release.get("tag_name", "") if isinstance(release, dict) else ""
            stable = (isinstance(tag, str) and len(tag) <= 32 and numbers(tag)
                      and not release.get("draft") and not release.get("prerelease"))
            progress.poner_ajuste("browser_update_release", tag.removeprefix("v") if stable else "")
        except (httpx.HTTPError, ValueError):
            pass
    latest = progress.ajuste("browser_update_release", "")
    return latest if numbers(latest) > numbers(VERSION) else None
