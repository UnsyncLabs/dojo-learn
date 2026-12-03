# Escrito con Codex (gpt-6.2-sol)
"""Invoke and probe the isolated C++ and Java runners."""

import os
import shutil
import threading
from functools import lru_cache

from servidor import ejecutor, runner_compiled, runner_rust, rust_client
from servidor.output import normalize

NAMES = runner_compiled.NAMES
_probe_lock = threading.Lock()


def execute(language, code, cases):
    return rust_client.execute_worker("servidor.runner_compiled", [language], code, cases)


def toolchain_info(language):
    if language == "java":
        if found := runner_compiled.jdk():
            path, version, _ = found
            return {"toolchain": str(path), "version": version}
    elif compiler := runner_compiled.cpp_compiler():
        result = ejecutor.capture([compiler, "--version"], timeout=5)
        version = result.stdout.splitlines()[0] if result.ok and result.stdout else None
        return {"toolchain": compiler, "version": version}
    return {}


@lru_cache(maxsize=8)
def _probe(language, environment, bwrap):
    if ejecutor.isolation_error():
        return {"ok": False, "codigo": "compiled_no_sandbox"}
    status = {}
    try:
        status = toolchain_info(language)
        if not status:
            return {"ok": False, "codigo": f"{language}_missing"}
        result = execute(language, runner_compiled.HELLO[language], [[]])
    except (OSError, ejecutor.SinAislamiento, runner_rust.Unavailable) as exc:
        return {**status, "ok": False, "detail": str(exc), "codigo": "compiled_unavailable"}
    outcome = result["compilacion"] or result["casos"][0]
    if result["compilacion"] or outcome["error"] or normalize(outcome["salida"]) != ["dojo-sandbox"]:
        return {**status, "ok": False, "codigo": "compiled_unavailable",
                "detail": (outcome["stderr"] or outcome["error"])[:1000]}
    return {**status, "ok": True, "codigo": "compiled_ready",
            "cgroup": result["cgroup"], "seccomp": result["seccomp"]}


def invalidate_status():
    with _probe_lock:
        _probe.cache_clear()


def status(language):
    env = tuple(os.environ.get(key) for key in
                ("PATH", "JAVA_HOME", "SDKMAN_DIR", "MISE_DATA_DIR", "XDG_DATA_HOME", "HOME"))
    with _probe_lock:
        try:
            return _probe(language, env, shutil.which("bwrap"))
        except runner_rust.Busy:
            return {"ok": False, "busy": True, "codigo": "compiled_busy"}
