# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""Lenguajes que el Dojo sabe ejecutar.

Cada ruta de aprendizaje dice su `lenguaje`. Si es uno de esta lista, la ruta
tiene retos con Run; si es None (por ejemplo una ruta de redes o de inglés),
sólo hay mapa y progreso.

Para añadir un lenguaje (por ejemplo Rust) hacen falta tres piezas:
1. Aquí: una entrada con su nombre y el comando que ejecuta una solución
   dentro de bubblewrap (servidor/ejecutor.py lo usa para validar retos).
2. En web/src/runners/: un runner para el navegador (como python.ts). Para Rust
   puede ser compilar en el servidor (aislado) en vez de en el navegador.
3. En CodeMirror: el modo de resaltado (web/vendor/codemirror/<modo>.js).
"""

from servidor import rust_client

LENGUAJES = {
    "python": {
        "nombre": "Python",
        "extension": "py",
        "modo_editor": "python",       # modo de CodeMirror
        "runner_web": "python",        # web/src/runners/python.ts (Pyodide)
        "disponible": True,
    },
    "rust": {
        "nombre": "Rust",
        "extension": "rs",
        "modo_editor": "rust",
        "runner_web": "rust",
    },
}


def info(lenguaje: str | None) -> dict | None:
    language = LENGUAJES.get(lenguaje)
    if lenguaje == "rust":
        return {**language, "disponible": rust_client.status()["ok"]}
    return language


def publicos() -> list[dict]:
    return [{"id": key, **info(key)} for key in LENGUAJES]
