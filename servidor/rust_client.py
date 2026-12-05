# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Invoke the Rust worker and check availability using a real compilation."""

import json
import os
import shutil
import sys
import threading
from functools import lru_cache

from servidor import ejecutor, i18n, runner_rust, rust_wasm
from servidor.paths import ROOT
from servidor.output import normalize


def execute(code, cases):
    return execute_worker("servidor.runner_rust", [], code, cases)


def execute_worker(module, args, code, cases):
    ejecutor.require_isolation()
    request = json.dumps({"code": code, "cases": cases}).encode()
    result = ejecutor.capture(
        [sys.executable, "-m", module, *args], data=request,
        timeout=45 + len(cases) * runner_rust.CASE_TIME,
        # JSON escaping can use up to six bytes per byte captured by the worker.
        output_limit=(len(cases) + 1) * (6 * ejecutor.OUTPUT_LIMIT + 4096),
        cwd=ROOT,
    )
    if not result.ok:
        raise runner_rust.Unavailable("el proceso runner no respondió correctamente")
    response = json.loads(result.stdout)
    if "busy" in response:
        raise runner_rust.Busy(response["busy"])
    if "unavailable" in response:
        raise runner_rust.Unavailable(response["unavailable"])
    return response


@lru_cache(maxsize=8)
def _probe(path, rustc, bwrap, rustup_toolchain, rustup_home):
    if ejecutor.isolation_error():
        return {"ok": False, "codigo": "rust_no_sandbox",
                "detail": i18n.message("rust_no_sandbox", "es")}
    if not rustc:
        return {"ok": False, "detail": "falta rustc. Instala Rust y reinicia Dojo."}
    version = None
    try:
        version = runner_rust.toolchain_output([rustc, "--version"])
        result = execute(runner_rust.HELLO, [[]])
    except (OSError, runner_rust.Unavailable) as exc:
        return {"ok": False, "version": version, "detail": str(exc)}
    compiled = result["compilacion"]
    if compiled:
        return {"ok": False, "version": version,
                "detail": (compiled["stderr"] or compiled["error"])[:1000]}
    case = result["casos"][0]
    if case["error"] or normalize(case["salida"]) != ["dojo-sandbox"]:
        return {"ok": False, "version": version,
                "detail": (case["stderr"] or case["error"] or "salida inesperada")[:1000]}
    return {"ok": True, "version": version, "cgroup": result["cgroup"],
            "seccomp": result["seccomp"],
            "detail": "Rust compiló y ejecutó dentro del sandbox."}


# Page load asks /api/estado, /api/entorno and /api/lenguajes at once. Without
# this lock the probes race for the runner lock and all but one see Busy.
_probe_lock = threading.Lock()


def invalidate_status():
    with _probe_lock:
        _probe.cache_clear()


def status():
    if sys.platform != "linux":
        if rust_wasm.supported():
            ready = rust_wasm.cached()
            code = "rust_wasm_ready" if ready else "rust_wasm_downloadable"
            return {"ok": ready, "codigo": code, "detail": i18n.message(code, "es"),
                    "estado": "available" if ready else "downloadable",
                    "version": rust_wasm.VERSION if ready else None}
        code = "rust_macos_pending" if sys.platform == "darwin" else "rust_platform_unavailable"
        return {"ok": False, "codigo": code, "detail": i18n.message(code, "es"),
                "estado": "unavailable"}
    try:
        with _probe_lock:
            return _probe(os.environ.get("PATH"), shutil.which("rustc"), shutil.which("bwrap"),
                      os.environ.get("RUSTUP_TOOLCHAIN"), os.environ.get("RUSTUP_HOME"))
    except runner_rust.Busy as exc:
        return {"ok": False, "busy": True, "detail": str(exc)}
