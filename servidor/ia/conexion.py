# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Detect subscription CLIs and manage cancellable setup processes."""

from dataclasses import dataclass, field
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Event, Lock, Thread
from time import monotonic
from urllib.parse import quote

import httpx

from servidor.ia import cli, instaladores
from servidor.ia.errors import ErrorIA
from servidor.processes import kill_group

AUTH_STATUS = {"claude_cli": ("auth", "status")}
AUTH_LOGIN = {"claude_cli": ("auth", "login"), "codex_cli": ("login",), "antigravity_cli": ("acp",)}
POLL_SECONDS = 2
STATUS_TIMEOUT = 2
JOB_TIMEOUT = 5 * 60


def session_status(provider, *, binary=None, timeout=STATUS_TIMEOUT):
    if provider == "codex_cli":
        return "signed_in" if cli.codex_auth_file() else "signed_out"
    if provider == "antigravity_cli":
        return "signed_in" if cli.agy_signed_in() else "signed_out"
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
                "download_page": None, "login_command": None, "unavailable": reason}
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
        "login_command": "agy" if provider == "antigravity_cli" else None,
    }


@dataclass
class Job:
    provider: str
    action: str
    state: str = "running"
    detail: str | None = None
    exit_code: int | None = None
    cancelled: Event = field(default_factory=Event)
    finished: Event = field(default_factory=Event)


_lock = Lock()
_job = None


def status():
    with _lock:
        if _job is None:
            return None
        result = {"provider": _job.provider, "action": _job.action, "state": _job.state}
        if _job.state == "failed" and _job.detail:
            result["detail"] = _job.detail
            if _job.exit_code is not None:
                result["exit_code"] = _job.exit_code
        return result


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


def background(argv, root, env, *, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
               stderr=subprocess.DEVNULL):
    workspace = root / "workspace"
    workspace.mkdir()
    return subprocess.Popen(argv, cwd=workspace, env=env,
                            stdin=stdin, stdout=stdout, stderr=stderr, **cli.process_options())


def install(job, root, env, deadline):
    if cli.executable(job.provider):
        return "done"
    if not instaladores.can_install():
        job.detail = "unsupported"
        return "failed"
    if shutil.which(instaladores.command(job.provider, Path("installer"))[0]) is None:
        job.detail = "shell"
        return "failed"
    job.detail = "download"
    try:
        script = instaladores.download(job.provider, root, job.cancelled, deadline)
    except ValueError:
        job.detail = "source"
        raise
    if script is None or job.cancelled.is_set():
        return "cancelled"
    if monotonic() >= deadline:
        return "timeout"
    env["CODEX_NON_INTERACTIVE"] = "1"
    job.detail = "launch"
    with tempfile.TemporaryFile(dir=root) as output, background(
        instaladores.command(job.provider, script), root, env, stdout=output, stderr=subprocess.STDOUT,
    ) as process:
        try:
            while True:
                if process.poll() is not None:
                    if process.returncode != 0:
                        job.detail = installer_failure(job.provider, output)
                        job.exit_code = process.returncode
                        return "failed"
                    job.detail = "missing"
                    return "done" if cli.executable(job.provider) else "failed"
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return "timeout"
                if job.cancelled.wait(min(POLL_SECONDS, remaining)):
                    return "cancelled"
        finally:
            stop(process)


def installer_failure(provider, output):
    if provider == "codex_cli":
        output.seek(max(0, output.tell() - 65536))
        tail = output.read(65536).decode("utf-8", errors="replace")
        # Translate fixed diagnostics only. Installer output can contain local paths.
        if "Cannot replace older standalone install without confirmation" in tail:
            return "existing_codex"
        if "Codex requires a 64-bit version of Windows" in tail or "Unsupported architecture:" in tail:
            return "architecture"
        if "Could not fetch GitHub release metadata" in tail or "Failed to resolve the latest Codex release" in tail:
            return "release"
        if "archive checksum did not match" in tail:
            return "checksum"
    return "exit"


def agy_authenticate(process, job, authenticated, finished):
    """Use the browser OAuth method advertised by the installed ACP server."""
    def exchange(request_id, method, params):
        message = {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params}
        process.stdin.write(json.dumps(message).encode() + b"\n")
        process.stdin.flush()
        while line := process.stdout.readline(65537):
            if len(line) > 65536:
                break
            response = json.loads(line)
            if isinstance(response, dict) and response.get("id") == request_id:
                return response["result"]
        raise ValueError("No ACP response")

    job.detail = "agy_incompatible"
    try:
        capabilities = exchange(1, "initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        if capabilities["protocolVersion"] == 1 and any(
            method["id"] == "oauth-personal" for method in capabilities["authMethods"]
        ):
            job.detail = "agy_rejected"
            exchange(2, "authenticate", {"methodId": "oauth-personal"})
            authenticated.set()
    except (OSError, ValueError, KeyError, TypeError):
        pass
    finally:
        finished.set()


def login_agy(job, binary, root, env, deadline):
    authenticated, finished = Event(), Event()
    argv = [binary, *AUTH_LOGIN[job.provider]]
    if sys.platform == "linux":
        # Force file storage so the isolated CLI can reuse this session.
        socket = quote(str(root / "no-session-bus"))
        env = {**env, "DBUS_SESSION_BUS_ADDRESS": f"unix:path={socket}"}
    with background(argv, root, env, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process:
        worker = Thread(target=agy_authenticate, args=(process, job, authenticated, finished), daemon=True)
        worker.start()
        try:
            while not finished.is_set():
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return "timeout"
                if job.cancelled.wait(min(POLL_SECONDS, remaining)):
                    return "cancelled"
            if authenticated.is_set():
                if session_status(job.provider, binary=binary) == "signed_in":
                    return "done"
                job.detail = "agy_no_session"
            return "failed"
        finally:
            stop(process)
            worker.join(timeout=STATUS_TIMEOUT)


def login(job, root, env, deadline):
    binary = cli.executable(job.provider)
    if binary is None or job.provider not in AUTH_LOGIN:
        return "failed"
    if job.cancelled.is_set():
        return "cancelled"
    if job.provider == "antigravity_cli":
        return login_agy(job, binary, root, env, deadline)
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
