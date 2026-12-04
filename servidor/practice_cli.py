# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Download practice files and check solutions with Dojo's isolated runners."""

import json
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

import httpx

from servidor import ejecutor, lenguajes, perfil, retos, runner_rust, terminal

SOURCE_FILES = {
    key: f"{'Main' if key == 'java' else 'main'}.{language['extension']}"
    for key, language in lenguajes.LENGUAJES.items()
}
METADATA = ".dojo.json"
MESSAGES = {
    "pair": ("Abre Dojo y elige Ajustes > Conectar terminal.", "Open Dojo and choose Settings > Connect terminal."),
    "invalid": ("Los datos del reto no son válidos.", "Invalid challenge data."),
    "downloaded": ("Reto guardado en {folder}", "Challenge saved in {folder}"),
    "pass": ("Caso {number}: pasa", "Case {number}: passed"),
    "fail": ("Caso {number}: falla", "Case {number}: failed"),
    "compile": ("Falló la compilación. Casos ejecutados: 0.", "Compilation failed. Cases run: 0."),
    "saved": ("Progreso guardado en Dojo.", "Progress saved in Dojo."),
    "unsaved": ("No se guardó el progreso.", "Progress was not saved."),
}


def app_request(method, path, **options):
    pairing = terminal.Pairing.read()
    if pairing is None:
        raise ConnectionError
    with httpx.Client(base_url=f"http://127.0.0.1:{pairing.port}", timeout=3, trust_env=False,
                      follow_redirects=False) as client:
        try:
            response = client.get(terminal.TERMINAL_PATH + "/ping")
            if not response.is_success or response.json() != {"fingerprint": pairing.fingerprint}:
                raise ConnectionError
        except (ValueError, httpx.RequestError) as exc:
            raise ConnectionError from exc
        response = client.request(method, terminal.TERMINAL_PATH + path,
                                  headers={terminal.TOKEN_HEADER: pairing.token}, **options)
        response.raise_for_status()
        return response.json()


def valid_id(value):
    return (isinstance(value, str) and value not in ("", ".", "..")
            and all(char.isprintable() and char not in "/\\" for char in value))


def validate_metadata(record, message):
    if isinstance(record, dict):
        challenge, language, cases = (record.get(key) for key in ("id", "lenguaje", "casos"))
        if (valid_id(challenge)
                and isinstance(language, str) and language in SOURCE_FILES
                and isinstance(cases, list) and cases and all(valid_case(case) for case in cases)):
            return challenge, language, cases
    raise ValueError(message("invalid"))


def valid_case(case):
    return (isinstance(case, dict) and isinstance(case.get("salida_esperada"), str)
            and isinstance(case.get("entrada"), list)
            and all(isinstance(line, str) for line in case["entrada"]))


def download(challenge_id, parent, message):
    if not valid_id(challenge_id):
        raise ValueError(message("invalid"))
    public = app_request("GET", "/retos/" + quote(challenge_id, safe=""))
    challenge, language, cases = validate_metadata(public, message)
    statement, starter = public.get("enunciado"), public.get("codigo_inicial")
    if challenge != challenge_id or not isinstance(statement, str) or not isinstance(starter, str):
        raise ValueError(message("invalid"))
    metadata = {"id": challenge, "lenguaje": language, "casos": cases}
    folder = parent / challenge
    folder.mkdir(parents=True, exist_ok=False)
    try:
        (folder / SOURCE_FILES[language]).write_text(starter, encoding="utf-8")
        (folder / "ENUNCIADO.md").write_text(statement, encoding="utf-8")
        (folder / METADATA).write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError:
        shutil.rmtree(folder)
        raise
    print(message("downloaded", folder=folder))
    return 0


def check(folder, message):
    record = json.loads((folder / METADATA).read_text(encoding="utf-8"))
    challenge, language, cases = validate_metadata(record, message)
    code = (folder / SOURCE_FILES[language]).read_text(encoding="utf-8")
    outcomes = (retos.python_outcomes(code, cases) if language == "python"
                else retos.compiled_outcomes(language, code, cases))
    passed = 0
    for index, (kind, detail) in enumerate(outcomes, 1):
        if kind == "compile" and language != "python":
            print(message("compile"), detail)
            print(message("unsaved"), file=sys.stderr)
            return 1
        if kind == "ok":
            passed += 1
            print(message("pass", number=index))
        else:
            print(message("fail", number=index), detail)
    if passed != len(cases):
        print(message("unsaved"), file=sys.stderr)
        return 1
    try:
        app_request("POST", "/intentos", json={
            "reto_id": challenge,
            "fingerprint": terminal.case_fingerprint(language, cases),
        })
    except (ConnectionError, httpx.HTTPError, ValueError) as exc:
        print(message("unsaved"), connection_detail(exc, message), file=sys.stderr)
    else:
        print(message("saved"))
    return 0


def connection_detail(exc, message):
    if isinstance(exc, httpx.HTTPStatusError):
        try:
            detail = exc.response.json().get("detail")
        except (AttributeError, ValueError):
            detail = None
        if isinstance(detail, str):
            return detail
    return message("pair")


def run(args):
    try:
        english = perfil.language() == "en"
    except (OSError, ValueError):
        english = False

    def message(key, **values):
        return MESSAGES[key][english].format(**values)

    try:
        if args.command == "bajar":
            return download(args.challenge, args.folder, message)
        return check(args.folder, message)
    except (ConnectionError, httpx.HTTPError) as exc:
        print(connection_detail(exc, message), file=sys.stderr)
    except (OSError, ValueError, ejecutor.SinAislamiento, runner_rust.Busy, runner_rust.Unavailable) as exc:
        print(exc, file=sys.stderr)
    return 1
