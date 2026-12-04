# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Retos: carga desde ejemplos y datos, comparación de salidas, validación y guardado.

Un reto es un archivo YAML. Aquí se leen todos al arrancar y se guardan en un
diccionario {id: reto}. La función publica() quita la solución y las trampas
antes de mandar un reto al navegador: nunca deben salir del servidor.

Casos: un reto tiene una lista `casos`, cada uno con `entrada` (lo que
devuelve input()) y `salida_esperada`. Los retos antiguos con `entrada` y
`salida_esperada` sueltos se leen como un solo caso.
"""

import io
import re
import tokenize
from pathlib import Path

import yaml

from servidor import compiled_client, ejecutor, i18n, paths, rust_client
from servidor.output import normalize as normalizar

CAMPOS_OBLIGATORIOS = ("id", "titulo", "ruta", "unidad", "tema", "dificultad",
                       "enunciado", "solucion")
DIFICULTADES = ("facil", "medio", "dificil")
SECRETOS = ("solucion", "trampas")   # campos que nunca van al navegador


# ---------- Carga ----------

def normalizar_reto(datos: dict, nombre: str = "reto", *, lenguaje: str | None = "python") -> dict:
    """Comprueba campos y deja el reto en la forma estándar (con `casos`)."""
    faltan = [c for c in CAMPOS_OBLIGATORIOS if c not in datos]
    if faltan:
        raise ValueError(f"{nombre}: faltan campos {faltan}")
    if datos["dificultad"] not in DIFICULTADES:
        raise ValueError(f"{nombre}: dificultad debe ser una de {DIFICULTADES}")
    if "casos" not in datos:
        if "salida_esperada" not in datos:
            raise ValueError(f"{nombre}: faltan `casos` o `salida_esperada`")
        datos["casos"] = [{"entrada": datos.pop("entrada", []),
                           "salida_esperada": datos.pop("salida_esperada")}]
    if not datos["casos"]:
        raise ValueError(f"{nombre}: `casos` está vacío")
    for caso in datos["casos"]:
        caso["entrada"] = [str(linea) for linea in caso.get("entrada") or []]
        expected = caso.get("salida_esperada", "")
        if isinstance(expected, (dict, list)):
            raise ValueError(f"{nombre}: salida_esperada must be a shared scalar")
        caso["salida_esperada"] = str(expected)
    starter = datos.get("codigo_inicial")
    if starter is None:
        starter = datos["codigo_inicial"] = ""
    versions = _starter_versions(starter, lenguaje, nombre)
    if "lineas_bloqueadas" in datos:
        locks = datos["lineas_bloqueadas"]
        if not isinstance(datos["solucion"], str):
            raise ValueError(f"{nombre}: lineas_bloqueadas requiere una solución de texto")
        if (not isinstance(locks, list)
                or any(type(n) is not int or any(not 1 <= n <= len(lines) for lines in versions)
                       for n in locks)
                or len(set(locks)) != len(locks)):
            raise ValueError(f"{nombre}: lineas_bloqueadas debe listar números de línea válidos y únicos")
        datos["lineas_bloqueadas"] = sorted(locks)
        solution = iter(_code_lines(datos["solucion"]))
        for n in datos["lineas_bloqueadas"]:
            fixed = versions[0][n - 1]
            if any(lines[n - 1] != fixed for lines in versions):
                raise ValueError(f"{nombre}: la línea bloqueada {n} debe ser idéntica en los dos idiomas")
            if not any(line == fixed for line in solution):
                raise ValueError(f"{nombre}: la solución no conserva la línea bloqueada {n} en orden")
    datos.setdefault("pistas", [])
    datos.setdefault("trampas", [])
    return datos


def _starter_versions(starter, language: str | None, name: str) -> list[list[str]]:
    if isinstance(starter, str):
        return [_code_lines(starter)]
    if (not isinstance(starter, dict) or "en" not in starter
            or not starter.keys() <= i18n.LANGUAGES.keys()
            or not all(isinstance(value, str) for value in starter.values())):
        raise ValueError(f"{name}: codigo_inicial requiere texto o un mapa con en y un es opcional")
    versions = [_code_lines(value) for value in starter.values()]
    if "es" in starter and starter["en"] != starter["es"]:
        en, es = (_lf(starter[locale]) for locale in ("en", "es"))
        if len(versions[0]) != len(versions[1]) or en.count("\n") != es.count("\n"):
            raise ValueError(f"{name}: codigo_inicial debe tener las mismas líneas en es y en")
        if _without_comment_text(en, language) != _without_comment_text(es, language):
            raise ValueError(f"{name}: codigo_inicial solo puede traducir el texto de los comentarios")
    return versions


def _lf(code: str) -> str:
    return code.replace("\r\n", "\n").replace("\r", "\n")


def _without_comment_text(code: str, language: str | None) -> str:
    if language in (None, "python"):
        lines = code.split("\n")
        tokens = tokenize.generate_tokens(io.StringIO(code).readline)
        try:
            for token in tokens:
                if token.type == tokenize.COMMENT:
                    row, column = token.start
                    if row <= 2 and (token.string.startswith("#!")
                                     or re.search(r"coding[:=]\s*[\w.-]+", token.string)):
                        continue
                    lines[row - 1] = lines[row - 1][:column + 1]
        except (tokenize.TokenError, SyntaxError):
            # Some starters intentionally contain a syntax error for the learner to fix.
            # Keep any text the tokenizer could not classify.
            pass
        return "\n".join(lines)
    return _without_c_comment_text(code, language)


# Match literal openers before comment delimiters to preserve strings that contain them.
_C_LEXEMES = {
    "cpp": re.compile(r'(?m:^[ \t]*#[ \t]*include[ \t]*<[^>\n]*>)'
                      r'|\b(?:u8|[uUL])?R"([^\s()\\]{0,16})\(|\b\d[\w\x27.]*|["\x27]|//|/\*'),
    "java": re.compile(r'"""|["\x27]|//|/\*'),
    "rust": re.compile(r'\b(?:b|c)?r(\#*)"|"|\x27(?:\\.|[^\x27\\\n])\x27'
                       r'|///(?!/)|//!|//|/\*\*(?![*/])|/\*!|/\*'),
}
_BLOCK_DELIMITERS = re.compile(r"/\*|\*/")


def _without_c_comment_text(code: str, language: str) -> str:
    if language == "java" and re.search(r"\\u+[0-9a-fA-F]{4}", code):
        return code  # Java expands Unicode escapes before recognizing comments.
    if language == "cpp" and re.search(r"\\[ \t]*\n", code):
        return code  # A line splice can move text into or out of a comment.

    output = []
    position = 0
    while match := _C_LEXEMES[language].search(code, position):
        opener = match[0]
        output.append(code[position:match.end()])
        position = match.end()
        if opener.startswith("//"):
            end = code.find("\n", position)
            position = len(code) if end == -1 else end
        elif opener.startswith("/*"):
            depth = 1
            for delimiter in _BLOCK_DELIMITERS.finditer(code, position):
                if delimiter[0] == "/*":
                    depth += language == "rust"
                else:
                    depth -= 1
                    if depth == 0:
                        output.append("\n" * code.count("\n", position, delimiter.start()))
                        output.append("*/")
                        position = delimiter.end()
                        break
            else:
                break  # Preserve text after an unclosed comment.
        elif match.lastindex:
            closer = f'){match[1]}"' if language == "cpp" else '"' + match[1]
            end = code.find(closer, position)
            end = len(code) if end == -1 else end + len(closer)
            output.append(code[position:end])
            position = end
        elif opener in ('"', "'", '"""'):
            literal = re.compile(r"\\[\s\S]|" + re.escape(opener))
            end = next((token.end() for token in literal.finditer(code, position)
                        if token[0] == opener), len(code))
            output.append(code[position:end])
            position = end
    output.append(code[position:])
    return "".join(output)


def _code_lines(code: str) -> list[str]:
    """Split editor lines without counting the empty row after a final newline."""
    if not code:
        return []
    return _lf(code).removesuffix("\n").split("\n")


def cargar_retos(carpeta: Path | None = None, routes_dir: Path | None = None) -> dict:
    """Read flat challenges and challenges bundled with routes in the same source."""
    from servidor.rutas import cargar_rutas

    if carpeta is None:
        return paths.merge_catalog(
            "retos",
            cargar_retos(paths.content_dir("retos"), paths.content_dir("rutas")),
            cargar_retos(paths.EXAMPLES / "retos", paths.EXAMPLES / "rutas"),
        )
    routes_dir = routes_dir if routes_dir is not None else carpeta.with_name("rutas")
    routes = cargar_rutas(routes_dir)
    example_routes = None
    retos = {}

    def add(archivo, item_id, defaults):
        nonlocal example_routes
        datos = yaml.safe_load(archivo.read_text(encoding="utf-8"))
        if not isinstance(datos, dict) or datos.get("id") != item_id:
            raise ValueError(f"{archivo.name}: el id debe ser igual al nombre del archivo")
        if item_id in retos:
            raise ValueError(f"{archivo.name}: duplicate challenge ID")
        for key, value in defaults.items():
            if datos.setdefault(key, value) != value:
                raise ValueError(f"{archivo.name}: conflicting {key}")
        route = routes.get(datos.get("ruta"))
        if route is None and isinstance(datos.get("codigo_inicial"), dict):
            if example_routes is None:
                example_routes = cargar_rutas(paths.EXAMPLES / "rutas")
            route = example_routes.get(datos.get("ruta"))
        language = route["lenguaje"] if route else "python"
        retos[item_id] = normalizar_reto(datos, archivo.name, lenguaje=language)

    for archivo in sorted(carpeta.glob("*.yaml")):
        add(archivo, archivo.stem, {})
    for route in routes.values():
        for unit in route["unidades"]:
            defaults = {"ruta": route["id"], "unidad_id": unit["id"], "unidad": unit["numero"]}
            for item_id, filename in unit.get("_challenge_files", ()):
                add(filename, item_id, defaults)
    return retos


def publica(reto: dict) -> dict:
    """Copia del reto sin solución ni trampas, lista para el navegador."""
    return {k: v for k, v in reto.items() if k not in SECRETOS}


# ---------- Comparación ----------

def primera_diferencia(obtenida: str, esperada: str) -> int | None:
    """Número de línea (desde 1) de la primera diferencia, o None si coinciden."""
    a, b = normalizar(obtenida), normalizar(esperada)
    for i in range(max(len(a), len(b))):
        if i >= len(a) or i >= len(b) or a[i] != b[i]:
            return i + 1
    return None


# ---------- Validación ----------

def output_difference(salida: str, caso: dict) -> str | None:
    linea = primera_diferencia(salida, caso["salida_esperada"])
    if linea is None:
        return None
    obtenida, esperada = normalizar(salida), normalizar(caso["salida_esperada"])
    o = obtenida[linea - 1] if linea <= len(obtenida) else "(no hay línea)"
    e = esperada[linea - 1] if linea <= len(esperada) else "(no hay línea)"
    return f"línea {linea}: da {o!r}, se esperaba {e!r}"


def python_outcomes(code, cases):
    for case in cases:
        result = ejecutor.ejecutar(code, case["entrada"])
        if (result.returncode == ejecutor.PYTHON_COMPILE_FAILURE
                and result.stderr.startswith(ejecutor.PYTHON_COMPILE_MARKER)):
            yield "compile", result.stderr.strip()[-800:]
        elif result.timed_out:
            yield "runtime", f"tardó más de {ejecutor.TIMEOUT_S} s"
        elif result.truncated:
            yield "runtime", "superó 64 KiB de salida"
        elif result.returncode:
            yield "runtime", result.stderr.strip()[-800:] or f"terminó con código {result.returncode}"
        elif result.stderr.strip():
            yield "stderr", "lanzó un error:\n" + result.stderr.strip()[-800:]
        elif difference := output_difference(result.stdout, case):
            yield "output", difference
        else:
            yield "ok", ""


def compiled_outcomes(language, code, cases):
    inputs = [case["entrada"] for case in cases]
    result = (rust_client.execute(code, inputs) if language == "rust" else
              compiled_client.execute(language, code, inputs))
    if compilation := result["compilacion"]:
        yield "compile", (compilation["stderr"] or compilation["error"])[-1200:]
        return
    for case, outcome in zip(cases, result["casos"], strict=True):
        if outcome["error"]:
            yield "runtime", outcome["error"]
        elif difference := output_difference(outcome["salida"], case):
            yield "output", difference
        else:
            yield "ok", ""


def validar(reto: dict, lenguaje: str = "python") -> list[str]:
    """Require a correct solution and a detectable wrong result for each trap."""
    cases = reto["casos"]
    problems = []
    programs = [reto["solucion"], *reto.get("trampas", [])]
    for index, code in enumerate(programs):
        label = f"trampa {index}" if index else "la solución"
        outcomes = list(compiled_outcomes(lenguaje, code, cases) if lenguaje == "rust"
                        or lenguaje in compiled_client.NAMES else python_outcomes(code, cases))
        compile_error = next((detail for kind, detail in outcomes if kind == "compile"), None)
        if compile_error is not None:
            problems.append(f"{label} no compiló:\n{compile_error}")
        elif index == 0:
            problems.extend(f"caso {i}: {label} {detail}" for i, (kind, detail)
                            in enumerate(outcomes, 1) if kind != "ok")
        elif not any(kind == "output" or (kind == "runtime" and reto.get("trampa_puede_fallar") is True)
                     for kind, _ in outcomes):
            message = ("sólo falla por error de ejecución" if any(kind == "runtime" for kind, _ in outcomes)
                       else "pasa todos los casos (faltan casos que la detecten)")
            problems.append(f"{label}: {message}")
    return problems


# ---------- Guardado ----------

def _bloque(dumper, texto):
    """Los textos de varias líneas se guardan con | para que el YAML se lea bien."""
    estilo = "|" if "\n" in texto else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", texto, style=estilo)


class _Dumper(yaml.SafeDumper):
    pass


_Dumper.add_representer(str, _bloque)


def id_libre(unidad: int, titulo: str, existentes) -> str:
    """u06-titulo-en-minusculas, con -2, -3... si ya existe."""
    base = re.sub(r"[^a-z0-9]+", "-", titulo.lower()
                  .translate(str.maketrans("áéíóúüñ", "aeiouun"))).strip("-")[:40]
    base = f"u{unidad:02d}-{base or 'reto'}"
    candidato, n = base, 2
    while candidato in existentes:
        candidato, n = f"{base}-{n}", n + 1
    return candidato


def guardar_reto(reto: dict, carpeta: Path | None = None) -> Path:
    """Escribe retos/<id>.yaml. No sobrescribe nunca un archivo existente."""
    archivo = paths.writable_yaml("retos", reto["id"], carpeta)
    with open(archivo, "x", encoding="utf-8") as f:   # "x" falla si ya existe
        yaml.dump(reto, f, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=100)
    return archivo
