# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Validate catalog metadata, challenge solutions and traps in isolation."""

import argparse
import re
import sys
from pathlib import Path

from yaml import YAMLError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from servidor import ejecutor, i18n, paths, runner_rust
from servidor.retos import cargar_retos, normalizar, validar
from servidor.rutas import cargar_rutas, challenge_unit


def bilingual_fields(record, fields, required):
    names = {"temas", "pistas", "practica"}
    for field in fields:
        value = record.get(field)
        if not required and not isinstance(value, dict):
            continue
        valid = (isinstance(value, dict) and bool(value)
                 and value.keys() <= i18n.LANGUAGES.keys()
                 and (not required or value.keys() == i18n.LANGUAGES.keys()))
        if valid:
            if field in names:
                valid = all(isinstance(items, list) and all(isinstance(item, str) for item in items)
                            for items in value.values())
            else:
                valid = all(isinstance(text, str) and text.strip() for text in value.values())
        if not valid:
            yield f"{field}: se requieren traducciones válidas es y en"


def shared_output_warnings(challenge):
    statements = challenge["enunciado"]
    if not isinstance(statements, dict) or not all(
        isinstance(statements.get(language), str) for language in i18n.LANGUAGES
    ):
        return
    for i, case in enumerate(challenge["casos"], 1):
        for token in re.findall(r"\w+", "\n".join(normalizar(case["salida_esperada"]))):
            if not any(char.isalpha() for char in token):
                continue
            literal = r"(?<!\w)" + re.escape(token) + r"(?!\w)"
            if any(not re.search(literal, statements[language]) for language in i18n.LANGUAGES):
                yield f"caso {i}: {token!r} no aparece literalmente en ambos enunciados"


def metadata_errors(routes, challenges, strict, lookup=None):
    for key, route in routes.items():
        for issue in bilingual_fields(route, ("titulo", "descripcion"), strict):
            yield f"{key}: {issue}"
        ids = {unit["id"] for unit in route["unidades"]}
        for unit in route["unidades"]:
            label = f"{key}/{unit['id']}"
            required = ("titulo", "resumen", "temas")
            optional = [field for field in ("practica", "parte") if unit.get(field)]
            for issue in bilingual_fields(unit, (*required, *optional), strict):
                yield f"{label}: {issue}"
            prerequisites = unit.get("prerrequisitos", [])
            if not isinstance(prerequisites, list) or any(
                not isinstance(item, str) or item not in ids for item in prerequisites
            ):
                yield f"{label}: prerrequisito desconocido"
            if strict:
                for language in i18n.LANGUAGES:
                    if not unit.get("_lessons", {}).get(language, "").strip():
                        yield f"{label}: falta leccion.{language}.md"
    for key, challenge in challenges.items():
        for issue in bilingual_fields(challenge, ("titulo", "tema", "enunciado", "pistas"), strict):
            yield f"{key}: {issue}"
        if strict:
            starter = challenge.get("codigo_inicial")
            if (not isinstance(starter, dict) or starter.keys() != i18n.LANGUAGES.keys()
                    or not all(isinstance(text, str) for text in starter.values())):
                yield f"{key}: codigo_inicial requiere las versiones es y en"
        route = (routes if lookup is None else lookup).get(challenge["ruta"])
        if strict and (not route or not challenge_unit(route, challenge)):
            yield f"{key}: ruta o unidad desconocida"


def main(args: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     epilog="Exercise runners: Python, Rust, C++17 and Java 17+.")
    parser.add_argument("ids", metavar="ID", nargs="*")
    parser.add_argument("--usuario", action="store_true", help="validar los datos del usuario")
    parser.add_argument("--estricto", action="store_true", help="exigir contenido bilingüe")
    parser.add_argument("--solo-estructura", action="store_true",
                        help="comprobar el catálogo sin ejecutar soluciones ni trampas")
    options = parser.parse_args(args)

    examples_only = not options.usuario and not options.ids
    try:
        example_routes = cargar_rutas(paths.EXAMPLES / "rutas")
        example_challenges = ({} if options.usuario else
                              cargar_retos(paths.EXAMPLES / "retos", paths.EXAMPLES / "rutas"))
        if examples_only:
            user_routes, user_challenges = {}, {}
        else:
            route_dir = paths.content_dir("rutas")
            user_routes = cargar_rutas(route_dir)
            user_challenges = cargar_retos(paths.content_dir("retos"), route_dir)
        routes = {**example_routes, **user_routes}
        challenges = {**example_challenges, **user_challenges}
    except (OSError, ValueError, TypeError, KeyError, YAMLError) as error:
        print(f"MAL catálogo: {error}")
        return 1

    selected = {}
    failures = 0
    for key in options.ids or challenges:
        if key not in challenges:
            print(f"??  {key}: no existe")
            failures += 1
        else:
            selected[key] = challenges[key]
    relevant = ({key: routes[key] for key in {challenge["ruta"] for challenge in selected.values()}
                 if key in routes} if options.ids else user_routes if options.usuario else routes)
    strict_routes = {key: route for key, route in relevant.items()
                     if options.estricto or key not in user_routes}
    loose_routes = {key: route for key, route in relevant.items() if key not in strict_routes}
    strict_challenges = {key: challenge for key, challenge in selected.items()
                         if options.estricto or key not in user_challenges}
    loose_challenges = {key: challenge for key, challenge in selected.items() if key not in strict_challenges}
    errors = [
        *metadata_errors(strict_routes, {}, True),
        *metadata_errors(loose_routes, {}, False),
        *metadata_errors({}, loose_challenges, False),
        *metadata_errors({}, strict_challenges, True, lookup=routes),
    ]
    for key, challenge in strict_challenges.items():
        for warning in shared_output_warnings(challenge):
            print(f"AVISO {key}: {warning}")
    for issue in errors:
        print(f"MAL {issue}")
    failures += len(errors)

    if options.solo_estructura or errors:
        return 1 if failures else 0
    for key, challenge in selected.items():
        language = routes.get(challenge["ruta"], {}).get("lenguaje") or "python"
        try:
            problems = validar(challenge, language)
        except (ejecutor.SinAislamiento, runner_rust.Unavailable, runner_rust.Busy) as error:
            problems = [str(error)]
        if problems:
            print(f"MAL {key}:")
            for problem in problems:
                print("      " + problem.replace("\n", "\n      "))
            failures += 1
        else:
            print(f"OK  {key} ({len(challenge['casos'])} casos, {len(challenge['trampas'])} trampas)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
