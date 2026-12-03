# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""Rutas de aprendizaje (roadmaps): una por tema o libro, en archivos YAML.

Una ruta tiene unidades en orden (capítulos de un libro o módulos que propone
la IA). Cada unidad tiene temas; el generador de retos usa esos temas para
saber qué puede pedir. El estado de cada unidad (pendiente, en curso, hecha)
no vive aquí sino en SQLite (servidor/progreso.py), así el YAML no cambia al
estudiar.

Formato:
    id: python-start
    titulo: Python desde cero
    lenguaje: python            # o null si la ruta no es de programación
    fuente: {tipo: ejemplo}      # para libros: {tipo: libro, archivo: libros/xxx.pdf}
    creada: 2026-11-24
    descripcion: ...
    unidades:
      - id: primer-programa
        numero: 1
        titulo: Tu primer programa
        parte: "Parte I: ..."     # opcional
        resumen: ...
        temas: [expresiones, tipos de datos, ...]
        practica: [nombres de los proyectos de práctica del libro]
        pagina: 25                # opcional, sólo en libros: dónde empieza (botón «Leer»)
"""

import re
from datetime import date
from pathlib import Path

import yaml

from servidor import lenguajes, paths
from servidor.retos import _Dumper


def legacy_unit_id(number: int) -> str:
    return f"u{number:02d}"


def normalizar_ruta(datos: dict, nombre: str = "ruta") -> dict:
    for campo in ("id", "titulo", "unidades"):
        if campo not in datos:
            raise ValueError(f"{nombre}: falta `{campo}`")
    if not datos["unidades"]:
        raise ValueError(f"{nombre}: no tiene unidades")
    lenguaje = datos.get("lenguaje")
    if lenguaje and lenguaje not in lenguajes.LENGUAJES:
        raise ValueError(f"{nombre}: lenguaje desconocido {lenguaje!r}")
    datos["lenguaje"] = lenguaje or None
    datos.setdefault("fuente", {"tipo": "ia"})
    datos.setdefault("descripcion", "")
    numeros = set()
    unit_ids = set()
    for i, u in enumerate(datos["unidades"], 1):
        u.setdefault("numero", i)
        if u["numero"] in numeros:
            raise ValueError(f"{nombre}: número de unidad repetido {u['numero']}")
        numeros.add(u["numero"])
        unit_id = u.setdefault("id", legacy_unit_id(u["numero"]))
        if not isinstance(unit_id, str) or not unit_id.strip():
            raise ValueError(f"{nombre}: el id de la unidad debe ser un texto no vacío")
        if unit_id in unit_ids:
            raise ValueError(f"{nombre}: id de unidad repetido {unit_id!r}")
        unit_ids.add(unit_id)
        u.setdefault("parte", "")
        u.setdefault("resumen", "")
        u.setdefault("temas", [])
        u.setdefault("practica", [])
    return datos


def cargar_rutas(carpeta: Path | None = None) -> dict:
    if carpeta is None:
        return paths.load_catalog("rutas", cargar_rutas)
    rutas = {}
    for archivo in sorted(carpeta.glob("*.yaml")):
        datos = yaml.safe_load(archivo.read_text(encoding="utf-8"))
        if datos.get("id") != archivo.stem:
            raise ValueError(f"{archivo.name}: el id debe ser igual al nombre del archivo")
        rutas[datos["id"]] = normalizar_ruta(datos, archivo.name)
    for folder in route_folders(carpeta):
        if folder.name in rutas:
            raise ValueError(f"{folder.name}: duplicate flat and folder route")
        rutas[folder.name] = load_folder_route(folder)
    return rutas



def safe_route_path(root: Path, relative: Path | str) -> Path:
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"{root.name}: invalid route path {relative}")
    try:
        path = (root / relative).resolve()
    except (OSError, RuntimeError) as exc:
        raise ValueError(f"{root.name}: could not resolve route path {relative}") from exc
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"{root.name}: route path leaves its folder: {relative}")
    return path


def route_folders(directory: Path):
    if not directory.is_dir():
        return
    for folder in sorted(directory.iterdir()):
        if folder.is_symlink():
            safe_route_path(directory, folder.name)
        if folder.is_dir() and ((folder / "ruta.yaml").exists() or (folder / "ruta.yaml").is_symlink()):
            yield folder


def load_folder_route(folder: Path) -> dict:
    manifest = safe_route_path(folder, "ruta.yaml")
    if not manifest.is_file():
        raise ValueError(f"{folder.name}: ruta.yaml must be a file")
    data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or data.get("id") != folder.name
            or type(data.get("version_esquema")) is not int or data["version_esquema"] != 1):
        raise ValueError(f"{folder.name}: invalid route ID or schema version")
    if not isinstance(data.get("unidades"), list):
        raise ValueError(f"{folder.name}: unidades must be a list")
    for unit in data["unidades"]:
        if not isinstance(unit, dict):
            raise ValueError(f"{folder.name}: each unit must be a map")
        order = unit.get("orden")
        if (type(order) is not int or order < 0
                or not isinstance(unit.get("id"), str)
                or not unit["id"].strip() or unit["id"] in (".", "..")
                or "/" in unit["id"]):
            raise ValueError(f"{folder.name}: each unit needs an ID and a non-negative integer order")
        unit["numero"] = order
    data = normalizar_ruta(data, folder.name)
    data["unidades"].sort(key=lambda unit: unit["numero"])
    units_root = safe_route_path(folder, "unidades")
    folders = {}
    if units_root.exists() and not units_root.is_dir():
        raise ValueError(f"{folder.name}: unidades must be a directory")
    for entry in sorted(units_root.iterdir()) if units_root.is_dir() else []:
        match = re.fullmatch(r"[0-9]+-(.+)", entry.name)
        if not match:
            continue
        unit_folder = safe_route_path(folder, entry.relative_to(folder.resolve()))
        if not unit_folder.is_dir() or match[1] in folders:
            raise ValueError(f"{folder.name}: invalid or duplicate unit folder {entry.name}")
        folders[match[1]] = entry

    ids = {unit["id"] for unit in data["unidades"]}
    if folders.keys() - ids:
        raise ValueError(f"{folder.name}: unknown unit folders {sorted(folders.keys() - ids)}")
    for unit in data["unidades"]:
        prerequisites = unit.get("prerrequisitos", [])
        if not isinstance(prerequisites, list) or any(
            not isinstance(item, str) or item not in ids for item in prerequisites
        ):
            raise ValueError(f"{folder.name}/{unit['id']}: unknown prerequisite")
        unit["_lessons"] = {}
        unit["_challenge_files"] = []
        directory = folders.get(unit["id"])
        if directory is None:
            continue
        relative = directory.relative_to(folder.resolve())
        for language in ("es", "en"):
            lesson = safe_route_path(folder, relative / f"leccion.{language}.md")
            if lesson.exists() and not lesson.is_file():
                raise ValueError(f"{folder.name}: {lesson.name} must be a file")
            if lesson.is_file():
                unit["_lessons"][language] = lesson.read_text(encoding="utf-8")
        challenges = safe_route_path(folder, relative / "retos")
        if challenges.exists() and not challenges.is_dir():
            raise ValueError(f"{folder.name}: retos must be a directory")
        for entry in sorted(challenges.glob("*.yaml")):
            unit["_challenge_files"].append((entry.stem, safe_route_path(
                folder, entry.relative_to(folder.resolve()))))
    if filename := data["fuente"].get("archivo"):
        data["_folder"] = folder.resolve()
        data["_book"] = safe_route_path(folder, filename)
    return data


def find_unit(route: dict, identifier: str) -> dict | None:
    match = next((unit for unit in route["unidades"] if unit["id"] == identifier), None)
    if match is None and identifier.isascii() and identifier.isdecimal() and len(identifier) < 10:
        return unidad(route, int(identifier))
    return match


def unidad(ruta: dict, numero: int) -> dict | None:
    return next((u for u in ruta["unidades"] if u["numero"] == numero), None)


def challenge_unit_id(route: dict, challenge: dict) -> str:
    """Resolve a challenge's stable unit ID, including older numeric references."""
    explicit_id = challenge.get("unidad_id")
    if explicit_id is not None:
        return explicit_id
    number = challenge["unidad"]
    match = unidad(route, number)
    return match["id"] if match else legacy_unit_id(number)


def challenge_unit(route: dict, challenge: dict) -> dict | None:
    unit_id = challenge_unit_id(route, challenge)
    return next((unit for unit in route["unidades"] if unit["id"] == unit_id), None)


def descripcion_hasta(ruta: dict, numero: int) -> str:
    """Temas de todas las unidades hasta `numero`: lo que el alumno ya puede usar."""
    lineas = []
    for u in ruta["unidades"]:
        if u["numero"] <= numero:
            lineas.append(f"Unidad {u['numero']} ({u['titulo']}): {', '.join(u['temas'])}")
    return "\n".join(lineas)


def id_libre(titulo: str, existentes) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", titulo.lower()
                  .translate(str.maketrans("áéíóúüñ", "aeiouun"))).strip("-")[:40] or "ruta"
    candidato, n = base, 2
    while candidato in existentes:
        candidato, n = f"{base}-{n}", n + 1
    return candidato


def guardar_ruta(ruta: dict, carpeta: Path | None = None) -> Path:
    normalizar_ruta(ruta)
    ruta.setdefault("creada", date.today().isoformat())
    archivo = paths.writable_yaml("rutas", ruta["id"], carpeta)
    with open(archivo, "x", encoding="utf-8") as f:   # nunca sobrescribe
        saved = {key: value for key, value in ruta.items() if not key.startswith("_")}
        saved["unidades"] = [
            {key: value for key, value in unit.items() if not key.startswith("_")}
            for unit in ruta["unidades"]
        ]
        yaml.dump(saved, f, Dumper=_Dumper, allow_unicode=True, sort_keys=False, width=100)
    return archivo
