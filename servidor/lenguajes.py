# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Lenguajes que el Dojo sabe ejecutar.

Cada ruta de aprendizaje dice su `lenguaje`. Si es uno de esta lista, la ruta
tiene retos con Run; si es None (por ejemplo una ruta de redes o de inglés),
sólo hay mapa y progreso.

"""

from servidor import compiled_client, cpp_wasm, java_wasm, python_wasm, runner_compiled, rust_client, rust_wasm, wasm_assets

LENGUAJES = {
    "python": {
        "nombre": "Python",
        "extension": "py",
        "modo_editor": "python",       # modo de CodeMirror
        "runner_web": "python",        # web/src/runners/python.ts (Pyodide)
    },
    "rust": {
        "nombre": "Rust",
        "extension": "rs",
        "modo_editor": "rust",
        "runner_web": "rust",
    },
    "cpp": {
        "nombre": "C++",
        "extension": "cpp",
        "modo_editor": "text/x-c++src",
        "runner_web": "cpp",
    },
    "java": {
        "nombre": "Java",
        "extension": "java",
        "modo_editor": "text/x-java",
        "runner_web": "java",
    },
}


def info(lenguaje: str | None) -> dict | None:
    language = LENGUAJES.get(lenguaje)
    if lenguaje == "python":
        return python_status()
    if lenguaje == "rust":
        status = rust_client.status()
        details = {**cache_details(rust_wasm), "installed_bytes": rust_wasm.INSTALLED_BYTES
                   } if rust_wasm.supported() else {}
        return {**language, **details, "disponible": status["ok"],
                **{key: status[key] for key in ("estado", "codigo") if key in status}}
    if lenguaje == "cpp":
        return cpp_status()
    if lenguaje == "java":
        return java_status()
    return language


def publicos(exnref: bool = False) -> list[dict]:
    return [{"id": key, **(cpp_status(exnref) if key == "cpp" else info(key))}
            for key in LENGUAJES]


def cache_details(toolchain, extra_download=0):
    return {"download_bytes": sum(size for size, _ in toolchain.ASSETS.values()) + extra_download,
            "cached_bytes": wasm_assets.cache_size(toolchain.cache_dir().parent)}


def python_status():
    ready = python_wasm.available()
    return {**LENGUAJES["python"], **cache_details(python_wasm), "disponible": ready,
            "estado": "available" if ready else "downloadable"}


def cpp_status(exnref: bool = False):
    language = {**LENGUAJES["cpp"], **cache_details(cpp_wasm, cpp_wasm.SDK_RECEIPT[0] if exnref else 0)}
    if runner_compiled.cpp_compiler():
        native = compiled_client.status("cpp")
        if native["ok"] or native.get("busy"):
            return {**language, "disponible": native["ok"], "estado": "native"}
    ready = cpp_wasm.exnref_cached() if exnref else cpp_wasm.cached()
    prefix = cpp_wasm.EXNREF_RUNNER_PREFIX if exnref else cpp_wasm.RUNNER_PREFIX
    return {**language, "runner_web": "local-wasm", "disponible": ready,
            "estado": "available" if ready else "downloadable",
            "assets": prefix + "assets/"}


def java_status():
    language = {**LENGUAJES["java"], **cache_details(java_wasm)}
    native = compiled_client.status("java")
    if native["ok"] or native.get("busy"):
        return {**language, "disponible": native["ok"], "estado": "native"}
    ready = java_wasm.cached()
    return {**language, "runner_web": "local-wasm", "disponible": ready,
            "estado": "available" if ready else "downloadable",
            "assets": java_wasm.RUNNER_PREFIX + "engine/dist/"}
