# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Offline provider installed by tests through the real completion dispatcher."""

import json
import os
from pathlib import Path

from servidor.ia import ErrorIA


def complete(prompt, system, schema, model, timeout_s, key):
    log = Path(os.environ["DOJO_FALSO_LOG"])
    previous = log.exists()
    with log.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"stdin": prompt, "system": system, "schema": schema, "model": model}) + "\n")
    mode = os.environ.get("DOJO_FALSO_MODO")
    if mode == "lento":
        raise ErrorIA("tiempo")
    if mode == "roto":
        raise ErrorIA("proveedor")
    if schema is not None:
        filename = os.environ.get("DOJO_FALSO_RETO2") if previous else None
        return json.loads(Path(filename or os.environ["DOJO_FALSO_RETO"]).read_text())
    if prompt == "Reply OK.":
        return "OK"
    if "Write all prose in English" in system:
        return "Which list method removes an item by value?"
    return "¿Qué método de listas borra por valor?"
