# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Detect subscription CLIs and manage cancellable setup processes."""

from dataclasses import dataclass, field
from pathlib import Path
import shutil
import subprocess
import tempfile
from threading import Event, Lock, Thread
from time import monotonic

import httpx

from servidor.ia import cli, instaladores
from servidor.ia.errors import ErrorIA
from servidor.processes import kill_group

AUTH_STATUS = {"claude_cli": ("auth", "status")}
AUTH_LOGIN = {"claude_cli": ("auth", "login"), "codex_cli": ("login",)}
AGY_LOGIN = "https://antigravity.google/docs/install?tab=cli"
POLL_SECONDS = 2
STATUS_TIMEOUT = 2
JOB_TIMEOUT = 5 * 60


def session_status(provider, *, binary=None, timeout=STATUS_TIMEOUT):
    if provider == "codex_cli":
        return "signed_in" if cli.codex_auth_file() else "signed_out"
    if provider == "antigravity_cli":
        return "signed_in" if cli.agy_token_file() else "signed_out"
    if provider not in AUTH_STATUS:
        return "unknown"
    binary = binary or cli.executable(provider)
    if not binary or timeout <= 0:
        return "unknown"
    try:
        with tempfile.TemporaryDirectory(prefix="dojo-auth-") as cwd:
            with subprocess.Popen([binary, *AUTH_STATUS[provider]], cwd=cwd, env=cli.environment(desktop=True),
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, **cli.process_options()) as process:
                try:
                    result = process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    stop(process)
                    return "unknown"
                return {0: "signed_in", 1: "signed_out"}.get(result, "unknown")
    except OSError:
        return "unknown"


def stop(process):
    if process.poll() is None:
        kill_group(process)
        process.wait()


def describe(provider):
    if reason := cli.unavailable_reason(provider):
        return {"installed": False, "session": "unknown", "installer": None,
                "download_page": None, "login_page": None, "unavailable": reason}
    binary = cli.executable(provider)
    installer = instaladores.INSTALLERS[provider]
    script = instaladores.source(provider)
    interpreter = instaladores.command(provider, Path("installer"))[0]
    can_install = instaladores.can_install() and shutil.which(interpreter) is not None
    return {
        "installed": binary is not None,
        "session": session_status(provider, binary=binary) if binary else "unknown",
        "installer": script if can_install else None,
        "download_page": installer.page,
        "login_page": AGY_LOGIN if provider == "antigravity_cli" else None,
    }


@dataclass
class Job:
    provider: str
    action: str
    state: str = "running"
    cancelled: Event = field(default_factory=Event)
    finished: Event = field(default_factory=Event)


_lock = Lock()
_job = None


def status():
    with _lock:
        if _job is None:
            return None
        return {"provider": _job.provider, "action": _job.action, "state": _job.state}


def start(provider, action):
    global _job
    if reason := cli.unavailable_reason(provider):
        raise ErrorIA(reason)
    with _lock:
        if _job is not None and not _job.finished.is_set():
            return False
        _job = Job(provider, action)
        Thread(target=work, args=(_job,), daemon=True).start()
        return True


def cancel(*, wait=False):
    with _lock:
        job = _job
        if job is None or job.finished.is_set():
            return
        job.cancelled.set()
    if wait:
        job.finished.wait(timeout=12)


def work(job):
    state = "failed"
    deadline = monotonic() + JOB_TIMEOUT
    try:
        with tempfile.TemporaryDirectory(prefix="dojo-connect-") as temp:
            root = Path(temp)
            env = cli.environment(desktop=True)
            if job.action == "install":
                state = install(job, root, env, deadline)
            else:
                state = login(job, root, env, deadline)
    except TimeoutError:
        state = "timeout"
    except (httpx.HTTPError, OSError, ValueError):
        pass
    finally:
        with _lock:
            job.state = "cancelled" if job.cancelled.is_set() else state
            job.finished.set()


def background(argv, root, env):
    workspace = root / "workspace"
    workspace.mkdir()
    return subprocess.Popen(argv, cwd=workspace, env=env,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, **cli.process_options())


def install(job, root, env, deadline):
    if cli.executable(job.provider):
        return "done"
    if not instaladores.can_install():
        return "failed"
    script = instaladores.download(job.provider, root, job.cancelled, deadline)
    if script is None or job.cancelled.is_set():
        return "cancelled"
    if monotonic() >= deadline:
        return "timeout"
    env["CODEX_NON_INTERACTIVE"] = "1"
    with background(instaladores.command(job.provider, script), root, env) as process:
        try:
            while True:
                if process.poll() is not None:
                    return "done" if process.returncode == 0 and cli.executable(job.provider) else "failed"
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return "timeout"
                if job.cancelled.wait(min(POLL_SECONDS, remaining)):
                    return "cancelled"
        finally:
            stop(process)


def login(job, root, env, deadline):
    binary = cli.executable(job.provider)
    if binary is None or job.provider not in AUTH_LOGIN:
        return "failed"
    if job.cancelled.is_set():
        return "cancelled"
    flags = []
    if job.provider == "codex_cli":
        env["CODEX_HOME"] = str(Path.home().resolve() / ".codex")
        flags = ["-c", cli.CODEX_FILE_AUTH]
    with background([binary, *flags, *AUTH_LOGIN[job.provider]], root, env) as process:
        try:
            while True:
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return "timeout"
                if job.cancelled.wait(min(POLL_SECONDS, remaining)):
                    return "cancelled"
                if monotonic() >= deadline:
                    return "timeout"
                if session_status(job.provider, binary=binary,
                                  timeout=min(STATUS_TIMEOUT, deadline - monotonic())) == "signed_in":
                    # On success, let the CLI finish writing its own session.
                    try:
                        remaining = max(0, deadline - monotonic())
                        return "done" if process.wait(timeout=min(POLL_SECONDS, remaining)) == 0 else "failed"
                    except subprocess.TimeoutExpired:
                        continue
                if process.poll() is not None and process.returncode != 0:
                    return "failed"
        finally:
            stop(process)
