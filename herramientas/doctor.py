# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Check local dependencies for `python herramientas/doctor.py` and /api/estado."""

import argparse
import json
import shutil
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from servidor import compiled_client, ejecutor, ia, i18n, runner_rust, rust_client, seccomp
from servidor.paths import WEB

VENDOR_FILES = (
    "codemirror/codemirror.js", "codemirror/codemirror.css", "codemirror/python.js",
    "codemirror/rust.js", "codemirror/clike.js", "codemirror/simple.js", "codemirror/matchbrackets.js", "codemirror/show-hint.js",
    "codemirror/show-hint.css", "codemirror/material-darker.css",
    "pyodide/pyodide.mjs", "pyodide/pyodide.asm.mjs", "pyodide/pyodide.asm.wasm",
    "pyodide/pyodide-lock.json", "pyodide/python_stdlib.zip",
)


def install(arch, debian, fedora):
    return {"arch": f"sudo pacman -S {arch}", "debian_ubuntu": f"sudo apt install {debian}",
            "fedora": f"sudo dnf install {fedora}"}


def report(language=None, *, inspect_toolchains=False):
    checks = {}

    def add(name, state, detail, setup, required=False, **extra):
        checks[name] = {"estado": state, "detalle": detail, "instalar": setup,
                        "imprescindible": required, **extra}

    linux = sys.platform == "linux"
    language = language or "es"
    python_ok = sys.version_info >= (3, 11)
    add("python", "ok" if python_ok else "falta", sys.version.split()[0],
        install("python", "python3", "python3"), True)

    vendor = WEB / "vendor"
    missing = [file for file in VENDOR_FILES if not (vendor / file).is_file()]
    try:
        packages = json.loads((vendor / "pyodide/pyodide-lock.json").read_text())["packages"]
        for package in ("jedi", "parso"):
            wheel = "pyodide/" + packages[package]["file_name"]
            if not (vendor / wheel).is_file():
                missing.append(wheel)
    except (OSError, ValueError, KeyError):
        missing.append("índice de paquetes de Pyodide")
    add("vendor", "falta" if missing else "ok",
        "Faltan: " + ", ".join(missing) if missing else "Librerías web locales disponibles.",
        dict.fromkeys(("arch", "debian_ubuntu", "fedora"), "bash herramientas/descargar_vendor.sh"), True)

    package = install("bubblewrap util-linux", "bubblewrap util-linux", "bubblewrap util-linux")
    bwrap = linux and shutil.which("bwrap")
    add("bwrap", "ok" if bwrap else "falta", "bubblewrap " + ("disponible" if bwrap else "ausente"),
        package if linux else {})
    isolation = ejecutor.isolation_error()
    add("sandbox", "falta" if isolation else "ok",
        isolation or "Bubblewrap montó un sandbox real.", package, True)

    rust = rust_client.status()
    add("rust", "ok" if rust["ok"] else "aviso" if rust.get("busy") else "falta", rust["detail"],
        install("rust gcc", "rustc build-essential", "rust gcc") if linux else {},
        codigo=rust.get("codigo"), toolchain_state=rust.get("estado"),
        version=rust.get("version"), seccomp=rust.get("seccomp"))

    packages = {
        "cpp": ("gcc", "g++", "gcc-c++"),
        "java": ("jdk-openjdk", "openjdk-17-jdk", "java-17-openjdk-devel"),
    }
    for runner, tools in packages.items():
        status = compiled_client.status(runner)
        if inspect_toolchains and linux and status["codigo"] == "compiled_no_sandbox":
            try:
                status = {**status, **compiled_client.toolchain_info(runner)}
            except OSError:
                pass
        detail = i18n.message(status["codigo"], language)
        if status.get("detail"):
            detail += "\n" + status["detail"]
        add(runner, "ok" if status["ok"] else "aviso" if status.get("busy") else "falta",
            detail, install(*tools) if linux else {}, codigo=status["codigo"],
            version=status.get("version"), toolchain=status.get("toolchain"),
            seccomp=status.get("seccomp"), cgroup=status.get("cgroup"))

    lib = linux and seccomp.libseccomp()
    add("libseccomp", "ok" if lib else "aviso",
        "Filtro adicional disponible para Rust, C++ y Java." if lib else "Falta el filtro adicional para Rust, C++ y Java.",
        install("libseccomp", "libseccomp2", "libseccomp") if linux else {})

    for name, packages in (("qpdf", ("qpdf",) * 3),
                           ("pdftotext", ("poppler", "poppler-utils", "poppler-utils"))):
        found = shutil.which(name)
        add(name, "ok" if found else "aviso", name + (" disponible" if found else " falta para importar PDF"),
            install(*packages) if linux else {})

    cgroup = rust.get("cgroup")
    if cgroup is None and linux and not isolation:
        cgroup = bool(runner_rust.scope_prefix())
    add("systemd-run", "ok" if cgroup else "aviso",
        "Scope de usuario con MemoryMax y TasksMax disponible." if cgroup else
        "Scope de usuario indisponible. Los runners compilados usan RLIMIT_NPROC=32 por UID y RLIMIT_AS por proceso.",
        install("systemd", "systemd", "systemd") if linux else {})
    if language == "en":
        available = {
            "vendor": ("Local web libraries are available.", "Some local web libraries are missing."),
            "bwrap": ("Bubblewrap is installed.", "Bubblewrap is missing."),
            "sandbox": ("Bubblewrap created an isolated environment.", "Bubblewrap could not create an isolated environment."),
            "rust": ("Rust compiled and ran in isolation.", "The Rust runner is busy." if rust.get("busy") else "The Rust runner is unavailable."),
            "libseccomp": ("The additional filter for Rust, C++ and Java is available.", "The additional filter for Rust, C++ and Java is unavailable."),
            "qpdf": ("qpdf is installed.", "qpdf is required to import PDFs."),
            "pdftotext": ("pdftotext is installed.", "pdftotext is required to import PDFs."),
            "systemd-run": ("A systemd user scope with MemoryMax and TasksMax is available.",
                            "Compiled runners use RLIMIT_NPROC=32 per UID and RLIMIT_AS per process."),
        }
        for name, (ok, missing) in available.items():
            checks[name]["detalle"] = ok if checks[name]["estado"] == "ok" else missing
    if rust.get("codigo"):
        checks["rust"]["detalle"] = i18n.message(rust["codigo"], language)
    pdf_error = ejecutor.pdf_error("qpdf", "pdftotext")
    add("pdf", "aviso" if pdf_error else "ok",
        i18n.message(pdf_error, language) if pdf_error else
        ("PDF import is available." if language == "en" else "Importación de PDF disponible."), {})
    add("generacion", "aviso" if isolation else "ok",
        i18n.message("generation_no_sandbox", language) if isolation else
        ("Challenge validation is available." if language == "en" else "Validación de retos disponible."), {})
    ai = ia.status()
    add("ia", "ok" if ai["disponible"] else "aviso",
        i18n.message(ai["motivo"] or "ai_ready", language or "es"), {})
    return {"ia": ai, "ok": not any(c["imprescindible"] and c["estado"] == "falta" for c in checks.values()),
            "comprobaciones": checks}


def main():
    parser = argparse.ArgumentParser(description="Check the local Dojo installation.")
    parser.add_argument("--lang", choices=i18n.LANGUAGES, default="es")
    result = report(parser.parse_args().lang, inspect_toolchains=True)
    for name, check in result["comprobaciones"].items():
        print(f"{check['estado']:5} {name}: {check['detalle']}")
        if check.get("version"):
            print(f"      {check['version']}")
        if check.get("toolchain"):
            print(f"      {check['toolchain']}")
        if check["estado"] != "ok":
            for distro, command in check["instalar"].items():
                print(f"      {distro}: {command}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
