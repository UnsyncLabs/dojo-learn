# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""Progreso en SQLite (datos/dojo.sqlite): intentos, estado de cada unidad y ajustes.

SQLite es una base de datos en un solo archivo, sin servidor: la librería
`sqlite3` viene con Python. Tres tablas:
- intentos: cada Run (qué reto, cuántos casos pasó, el tipo de error)
- unidades: estado de cada unidad de una ruta (pendiente, en_curso, hecha)
- ajustes:  clave y valor (por ejemplo la ruta activa)
"""

import re
import sqlite3
import threading
from contextlib import closing
from datetime import datetime
from pathlib import Path

from servidor import i18n
from servidor.paths import data_dir
from servidor.rutas import legacy_unit_id

SCHEMA_VERSION = 1
ESTADOS = ("pendiente", "en_curso", "hecha")

ESQUEMA = """
CREATE TABLE IF NOT EXISTS intentos (
    id          INTEGER PRIMARY KEY,
    fecha       TEXT NOT NULL,
    reto_id     TEXT NOT NULL,
    ruta_id     TEXT,
    unidad      INTEGER,
    aprobado    INTEGER NOT NULL,      -- 1 si pasó todos los casos
    casos_ok    INTEGER NOT NULL,
    casos_total INTEGER NOT NULL,
    tipo_error  TEXT                   -- NameError, IndexError, tiempo, salida...
);
CREATE INDEX IF NOT EXISTS intentos_reto ON intentos (reto_id);
CREATE TABLE IF NOT EXISTS ajustes (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
"""

UNIT_SCHEMA = """
CREATE TABLE IF NOT EXISTS unidades (
    ruta_id     TEXT NOT NULL,
    unidad_id   TEXT NOT NULL,
    estado      TEXT NOT NULL,
    actualizado TEXT NOT NULL,
    PRIMARY KEY (ruta_id, unidad_id)
)
"""


def _backup_database(path: Path) -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = path.with_name(f"{path.name}.bak-{stamp}")
    with backup.open("xb"):
        pass
    try:
        # Read through another connection so the snapshot includes committed WAL data.
        with closing(sqlite3.connect(path)) as source, closing(sqlite3.connect(backup)) as target:
            source.backup(target)
    except BaseException:
        backup.unlink()
        raise



class Progreso:
    """Acceso a la base de datos. Un candado porque FastAPI usa varios hilos."""

    def __init__(self, archivo: Path | None = None, *, routes: dict | None = None):
        archivo = archivo or data_dir() / "dojo.sqlite"
        archivo.parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(archivo, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._candado = threading.Lock()
        try:
            self._initialize(archivo, routes or {})
        except BaseException:
            self._db.close()
            raise

    def close(self) -> None:
        self._db.close()

    def _initialize(self, path: Path, routes: dict) -> None:
        with self._db:
            self._db.execute("BEGIN IMMEDIATE")
            version = self._db.execute("PRAGMA user_version").fetchone()[0]
            if version == SCHEMA_VERSION:
                return
            if version != 0:
                raise ValueError(f"Versión de la base de Dojo desconocida: {version}")
            if self._db.execute("PRAGMA table_info(unidades)").fetchall():
                _backup_database(path)
                self._migrate_units(routes)
            else:
                self._db.execute(UNIT_SCHEMA)
            for statement in ESQUEMA.split(";"):
                if statement.strip():
                    self._db.execute(statement)
            self._db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    def _migrate_units(self, routes: dict) -> None:
        ids = {(route_id, unit["numero"]): unit["id"]
               for route_id, route in routes.items() for unit in route["unidades"]}
        self._db.execute("ALTER TABLE unidades RENAME TO unidades_legacy")
        self._db.execute(UNIT_SCHEMA)
        rows = self._db.execute("SELECT ruta_id, numero, estado, actualizado FROM unidades_legacy")
        self._db.executemany(
            "INSERT INTO unidades (ruta_id, unidad_id, estado, actualizado) VALUES (?, ?, ?, ?)",
            ((route_id, ids.get((route_id, number), legacy_unit_id(number)), state, updated)
             for route_id, number, state, updated in rows))
        self._db.execute("DROP TABLE unidades_legacy")

    def _ejecutar(self, sql: str, parametros=()):
        with self._candado, self._db:   # "with db" hace commit al terminar
            return self._db.execute(sql, parametros).fetchall()

    # ---------- Intentos ----------

    def guardar_intento(self, reto: dict, casos_ok: int, casos_total: int,
                        tipo_error: str | None, unit_id: str | None = None) -> bool:
        aprobado = casos_ok == casos_total and not tipo_error
        route_id, number = reto.get("ruta"), reto.get("unidad")
        if unit_id is None and number is not None:
            unit_id = reto.get("unidad_id") or legacy_unit_id(number)
        now = _ahora()
        with self._candado, self._db:
            self._db.execute(
                "INSERT INTO intentos (fecha, reto_id, ruta_id, unidad, aprobado, casos_ok,"
                " casos_total, tipo_error) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (now, reto["id"], route_id, number, int(aprobado), casos_ok, casos_total, tipo_error))
            if aprobado and route_id and unit_id is not None:
                self._db.execute(
                    "INSERT INTO unidades (ruta_id, unidad_id, estado, actualizado) "
                    "VALUES (?, ?, 'en_curso', ?) ON CONFLICT (ruta_id, unidad_id) DO UPDATE "
                    "SET estado = excluded.estado, actualizado = excluded.actualizado "
                    "WHERE unidades.estado = 'pendiente'", (route_id, unit_id, now))
        return aprobado

    def aprobados(self) -> set[str]:
        filas = self._ejecutar("SELECT DISTINCT reto_id FROM intentos WHERE aprobado = 1")
        return {f["reto_id"] for f in filas}

    def resumen_retos(self) -> dict:
        """{reto_id: {intentos, aprobado}} para pintar el progreso."""
        filas = self._ejecutar(
            "SELECT reto_id, COUNT(*) AS n, MAX(aprobado) AS ok FROM intentos GROUP BY reto_id")
        return {f["reto_id"]: {"intentos": f["n"], "aprobado": bool(f["ok"])} for f in filas}

    def puntos_debiles(self, retos: dict, ruta_id: str | None = None, maximo: int = 4, language: str = "es") -> dict:
        """Qué le cuesta más: errores frecuentes y temas con más fallos.

        - errores: tipos de error más repetidos en los intentos fallidos.
        - temas: temas de retos con más intentos fallidos antes de aprobar
          (o sin aprobar todavía).
        """
        donde, params = ("WHERE ruta_id = ?", (ruta_id,)) if ruta_id else ("", ())
        errores = self._ejecutar(
            f"SELECT tipo_error, COUNT(*) AS n FROM intentos {donde} "
            f"{'AND' if donde else 'WHERE'} aprobado = 0 AND tipo_error IS NOT NULL "
            "GROUP BY tipo_error ORDER BY n DESC LIMIT ?", (*params, maximo))
        fallos = self._ejecutar(
            f"SELECT reto_id, SUM(1 - aprobado) AS fallos FROM intentos {donde} "
            "GROUP BY reto_id HAVING fallos > 0 ORDER BY fallos DESC", params)
        por_tema: dict[str, int] = {}
        for f in fallos:
            tema, _ = i18n.resolver(retos.get(f["reto_id"], {}).get("tema"), language)
            if tema:
                por_tema[tema] = por_tema.get(tema, 0) + f["fallos"]
        temas = sorted(por_tema.items(), key=lambda par: -par[1])[:maximo]
        return {"errores": [{"tipo": localized_error(e["tipo_error"], language),
                             "veces": e["n"]} for e in errores],
                "temas": [{"tema": t, "fallos": n} for t, n in temas]}

    # ---------- Unidades ----------

    def estado_unidad(self, ruta_id: str, unit_id: str) -> str:
        rows = self._ejecutar("SELECT estado FROM unidades WHERE ruta_id = ? AND unidad_id = ?",
                              (ruta_id, unit_id))
        return rows[0]["estado"] if rows else "pendiente"

    def estados(self, ruta_id: str) -> dict[str, str]:
        rows = self._ejecutar("SELECT unidad_id, estado FROM unidades WHERE ruta_id = ?", (ruta_id,))
        return {row["unidad_id"]: row["estado"] for row in rows}

    def poner_estado(self, ruta_id: str, unit_id: str, estado: str):
        if estado not in ESTADOS:
            raise ValueError(f"estado debe ser uno de {ESTADOS}")
        self._ejecutar(
            "INSERT INTO unidades (ruta_id, unidad_id, estado, actualizado) VALUES (?, ?, ?, ?) "
            "ON CONFLICT (ruta_id, unidad_id) DO UPDATE SET estado = excluded.estado, "
            "actualizado = excluded.actualizado", (ruta_id, unit_id, estado, _ahora()))

    # ---------- Ajustes ----------

    def ajuste(self, clave: str, por_defecto: str | None = None) -> str | None:
        filas = self._ejecutar("SELECT valor FROM ajustes WHERE clave = ?", (clave,))
        return filas[0]["valor"] if filas else por_defecto

    def poner_ajuste(self, clave: str, valor: str):
        self._ejecutar("INSERT INTO ajustes (clave, valor) VALUES (?, ?) "
                       "ON CONFLICT (clave) DO UPDATE SET valor = excluded.valor", (clave, valor))


def tipo_de_error(texto: str) -> str | None:
    """Saca el nombre del error de un traceback ('NameError', 'IndexError'...)."""
    if not texto:
        return None
    if texto.startswith(("Tiempo agotado", "Time limit exceeded")):
        return "tiempo agotado"
    nombres = re.findall(r"^(\w+(?:Error|Exception|Interrupt|Exit))\b", texto, re.M)
    return nombres[-1] if nombres else "error"


def _ahora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def localized_error(error, language):
    codes = {"salida distinta": "different_output", "tiempo agotado": "timeout", "error": "execution_error"}
    return i18n.message(codes[error], language) if error in codes else error
