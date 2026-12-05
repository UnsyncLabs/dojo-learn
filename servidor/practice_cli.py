# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Download practice files and check solutions with Dojo's isolated runners."""

import json
import re
import shutil
import sys
from pathlib import Path, PureWindowsPath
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
    "closed": ("Dojo no está abierto. Ábrelo y repite el comando.",
               "Dojo is not open. Open it and run the command again."),
    "open_app": ("Abre Dojo para comprobar el reto en este sistema.",
                 "Open Dojo to check the challenge on this system."),
    "invalid": ("Los datos del reto no son válidos.", "Invalid challenge data."),
    "file_missing": ("No se encontró el archivo o la carpeta: {path}", "File or folder not found: {path}"),
    "file_exists": ("El archivo o la carpeta ya existe: {path}", "File or folder already exists: {path}"),
    "file_denied": ("No tienes permiso para acceder a: {path}", "Permission denied: {path}"),
    "file_error": ("No se pudo acceder a un archivo o carpeta del reto: {path}",
                   "Could not access a challenge file or folder: {path}"),
    "source_encoding": ("Guarda el archivo de código en UTF-8: {path}", "Save the source file as UTF-8: {path}"),
    "downloaded": ("Reto guardado en {folder}", "Challenge saved in {folder}"),
    "pass": ("Caso {number}: pasa", "Case {number}: passed"),
    "fail": ("Caso {number}: falla", "Case {number}: failed"),
    "compile": ("Falló la compilación. Casos ejecutados: 0.", "Compilation failed. Cases run: 0."),
    "saved": ("Progreso guardado en Dojo.", "Progress saved in Dojo."),
    "unsaved": ("No se guardó el progreso.", "Progress was not saved."),
}


def app_request(method, path, *, timeout=3, **options):
    pairing = terminal.Pairing.read()
    if pairing is None:
        raise ConnectionError
    with httpx.Client(base_url=f"http://127.0.0.1:{pairing.port}", timeout=3, trust_env=False,
                      follow_redirects=False) as client:
        try:
            response = client.get(terminal.TERMINAL_PATH + "/ping")
            if not response.is_success or response.json() != {"fingerprint": pairing.fingerprint}:
                raise ConnectionError("closed")
        except (ValueError, httpx.RequestError) as exc:
            raise ConnectionError("closed") from exc
        response = client.request(method, terminal.TERMINAL_PATH + path,
                                  headers={terminal.TOKEN_HEADER: pairing.token}, timeout=timeout, **options)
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
    if sys.platform == "win32" and (re.search(r'[<>:"|?*]', challenge_id)
            or challenge_id.endswith((" ", ".")) or PureWindowsPath(challenge_id).is_reserved()):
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
        (folder / SOURCE_FILES[language]).write_text(starter, encoding="utf-8", newline="\n")
        (folder / "ENUNCIADO.md").write_text(statement, encoding="utf-8", newline="\n")
        (folder / METADATA).write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8", newline="\n")
    except OSError:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    print(message("downloaded", folder=folder))
    return 0


def read_metadata(path, message):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(message("invalid")) from exc


def check(folder, message):
    record = None
    if len(folder.parts) == 1 and not folder.anchor and valid_id(folder.name):
        try:
            local = read_metadata(Path(METADATA), message)
        except (OSError, ValueError):
            pass
        else:
            if isinstance(local, dict) and local.get("id") == folder.name:
                folder, record = Path("."), local
    if record is None:
        record = read_metadata(folder / METADATA, message)
    challenge, language, cases = validate_metadata(record, message)
    source = folder / SOURCE_FILES[language]
    try:
        code = source.read_text(encoding="utf-8")
    except UnicodeError as exc:
        raise ValueError(message("source_encoding", path=source)) from exc
    if not ejecutor.hay_aislamiento():
        return check_in_app(challenge, language, code, message)
    outcomes = (retos.python_outcomes(code, cases) if language == "python"
                else retos.compiled_outcomes(language, code, cases))
    passed = print_outcomes(outcomes, language, message)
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


def check_in_app(challenge, language, code, message):
    try:
        reply = app_request("POST", "/comprobar", timeout=terminal.CHECK_TIMEOUT + 5, json={
            "reto_id": challenge, "lenguaje": language, "codigo": code,
        })
    except (ConnectionError, httpx.RequestError) as exc:
        raise ValueError(message("open_app")) from exc
    if reply.get("error"):
        print(reply["error"], file=sys.stderr)
    print_outcomes(reply["resultados"], language, message)
    print(message("saved") if reply["guardado"] else message("unsaved"),
          file=sys.stdout if reply["guardado"] else sys.stderr)
    return 0 if reply["guardado"] else 1


def print_outcomes(outcomes, language, message):
    passed = 0
    for index, (kind, detail) in enumerate(outcomes, 1):
        if kind == "compile" and language != "python":
            print(message("compile"), detail)
            break
        if kind == "ok":
            passed += 1
            print(message("pass", number=index))
        else:
            print(message("fail", number=index), detail)
    return passed


def connection_detail(exc, message):
    if isinstance(exc, ConnectionError) and exc.args == ("closed",):
        return message("closed")
    if isinstance(exc, httpx.HTTPStatusError):
        try:
            reply = exc.response.json()
            if reply.get("codigo") == "terminal_open_app":
                return message("open_app")
            detail = reply.get("detail")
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
    except OSError as exc:
        errors = {FileNotFoundError: "file_missing", FileExistsError: "file_exists",
                  PermissionError: "file_denied"}
        print(message(errors.get(type(exc), "file_error"), path=exc.filename or args.folder), file=sys.stderr)
    except (ValueError, ejecutor.SinAislamiento, runner_rust.Busy, runner_rust.Unavailable) as exc:
        print(exc, file=sys.stderr)
    return 1
