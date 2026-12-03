# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Fixed, official installer sources and invocations for the AI setup dialog."""

from dataclasses import dataclass
from pathlib import Path
import sys
from time import monotonic
from urllib.parse import urlsplit

import httpx


@dataclass(frozen=True)
class Installer:
    script: str
    page: str
    shell: str
    args: tuple[str, ...] = ()


INSTALLERS = {
    # Verified 2026-12-02 by Claude: install.sh / install.ps1 on https://code.claude.com/docs/en/setup
    "claude_cli": Installer("https://claude.ai/install", "https://code.claude.com/docs/en/setup", "bash"),
    # Verified 2026-12-02 by Claude: install.sh / install.ps1 in the https://github.com/openai/codex README
    "codex_cli": Installer("https://chatgpt.com/codex/install", "https://github.com/openai/codex#quickstart", "sh"),
    # Verified 2026-12-02 by Claude: install.sh / install.ps1 on https://antigravity.google/docs/getting-started?tab=cli
    "antigravity_cli": Installer("https://antigravity.google/cli/install",
                                 "https://antigravity.google/docs/cli-getting-started",
                                 "bash"),
}
OFFICIAL_HOSTS = frozenset({
    # claude.ai/install.* redirect to downloads.claude.ai (checked 2026-12-03).
    "claude.ai", "code.claude.com", "downloads.claude.ai", "chatgpt.com", "releases.openai.com",
    "github.com", "antigravity.google",
})


def official_url(url):
    parts = urlsplit(url)
    return parts.scheme == "https" and parts.netloc in OFFICIAL_HOSTS


def source(provider):
    return INSTALLERS[provider].script + (".ps1" if sys.platform == "win32" else ".sh")


def can_install():
    return sys.platform in {"linux", "darwin", "win32"}


def command(provider, script):
    installer = INSTALLERS[provider]
    if sys.platform == "win32":
        return ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                "-File", str(script)]
    return [installer.shell, str(script), *installer.args]


def download(provider, root: Path, cancelled, deadline):
    url = httpx.URL(source(provider))
    target = root / ("install.ps1" if sys.platform == "win32" else "install.sh")
    with httpx.Client(timeout=10, trust_env=False) as client:
        for _ in range(5):
            if cancelled.is_set():
                return None
            if monotonic() >= deadline:
                raise TimeoutError
            if not official_url(str(url)):
                raise ValueError("Unofficial installer URL")
            with client.stream("GET", url) as response:
                if response.has_redirect_location:
                    url = url.join(response.headers["location"])
                    continue
                response.raise_for_status()
                size = 0
                with target.open("wb") as output:
                    for chunk in response.iter_bytes(chunk_size=8192):
                        if cancelled.is_set():
                            return None
                        if monotonic() >= deadline:
                            raise TimeoutError
                        size += len(chunk)
                        if size > 2_000_000:
                            raise ValueError("Installer too large")
                        output.write(chunk)
                return target
    raise ValueError("Too many installer redirects")
