# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Progreso en SQLite (datos/dojo.sqlite): intentos, estado de cada unidad y ajustes.

SQLite es una base de datos en un solo archivo, sin servidor: la librería
`sqlite3` viene con Python:
- intentos: cada Run (qué reto, cuántos casos pasó, el tipo de error)
- unidades: estado de cada unidad de una ruta (pendiente, en_curso, hecha)
- ajustes:  clave y valor (por ejemplo la ruta activa)
- borradores: código y entrada de la unidad o del reto
- tarjetas: repaso espaciado (servidor/repaso.py): ejercicios y preguntas del libro
- almacen:  lo que la página guardaba antes en el navegador (chats, preferencias).
  En escritorio el origen cambia con el puerto, así que el navegador lo perdía.
"""

import hashlib
import json
import re
import sqlite3
import threading
from contextlib import closing
from datetime import datetime
from pathlib import Path

from servidor import i18n
from servidor.paths import data_dir
from servidor.rutas import legacy_unit_id

SCHEMA_VERSION = 3
MAX_DRAFTS = 1000
MAX_STORE_KEYS = 2000
MAX_CARDS = 3000      # por ruta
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

STORE_SCHEMA = """
CREATE TABLE IF NOT EXISTS almacen (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL,
    actualizado TEXT NOT NULL
)
"""

CARD_SCHEMA = """
CREATE TABLE IF NOT EXISTS tarjetas (
    id          TEXT PRIMARY KEY,
    ruta_id     TEXT NOT NULL,
    unidad      INTEGER,
    contenido   TEXT NOT NULL,
    creada      TEXT NOT NULL,
    vence       TEXT NOT NULL,
    estabilidad REAL,
    dificultad  REAL,
    repasos     INTEGER NOT NULL DEFAULT 0,
    fallos      INTEGER NOT NULL DEFAULT 0,
    ultimo      TEXT,
    errores     INTEGER NOT NULL DEFAULT 0
)
"""
CARD_INDEX = "CREATE INDEX IF NOT EXISTS tarjetas_vence ON tarjetas (ruta_id, vence)"

DRAFT_SCHEMA = """
CREATE TABLE borradores (
    clave TEXT PRIMARY KEY,
    codigo TEXT NOT NULL,
    entrada TEXT NOT NULL,
    actualizado TEXT NOT NULL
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

    def _create_store_tables(self) -> None:
        for statement in (STORE_SCHEMA, CARD_SCHEMA, CARD_INDEX):
            self._db.execute(statement)
        # "errores" (misses in Practice and practice exams) came later in unreleased version 3.
        if "errores" not in {c["name"] for c in self._db.execute("PRAGMA table_info(tarjetas)")}:
            self._db.execute("ALTER TABLE tarjetas ADD COLUMN errores INTEGER NOT NULL DEFAULT 0")

    def _initialize(self, path: Path, routes: dict) -> None:
        with self._db:
            self._db.execute("BEGIN IMMEDIATE")
            version = self._db.execute("PRAGMA user_version").fetchone()[0]
            if version == SCHEMA_VERSION:
                # Version 3 grew while unreleased: a development copy may lack the
                # later tables. Creating them is harmless when they exist.
                self._create_store_tables()
                return
            if version not in (0, 1, 2):
                raise ValueError(f"Versión de la base de Dojo desconocida: {version}")
            if version == 0:
                if self._db.execute("PRAGMA table_info(unidades)").fetchall():
                    _backup_database(path)
                    self._migrate_units(routes)
                else:
                    self._db.execute(UNIT_SCHEMA)
                for statement in ESQUEMA.split(";"):
                    if statement.strip():
                        self._db.execute(statement)
            if version < 2:
                self._db.execute(DRAFT_SCHEMA)
            self._create_store_tables()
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

    def reclamar_comprobacion(self, ahora: int, intervalo: int) -> bool:
        with self._candado, self._db:
            result = self._db.execute(
                "INSERT INTO ajustes (clave, valor) VALUES ('browser_update_checked', ?) "
                "ON CONFLICT (clave) DO UPDATE SET valor = excluded.valor "
                "WHERE CAST(ajustes.valor AS INTEGER) <= ?",
                (str(ahora), ahora - intervalo))
            return result.rowcount == 1

    def borrador(self, clave: str) -> dict | None:
        rows = self._ejecutar(
            "SELECT codigo, entrada, actualizado FROM borradores WHERE clave = ?", (clave,))
        return dict(rows[0]) if rows else None

    # ---------- Cuaderno (what Dojo remembers about each book) ----------

    def _editar_json(self, clave: str, cambiar):
        """Read, change and write one JSON setting under the lock. cambiar(dict) returns the result."""
        with self._candado, self._db:
            fila = self._db.execute("SELECT valor FROM ajustes WHERE clave = ?", (clave,)).fetchone()
            try:
                datos = json.loads(fila["valor"]) if fila else {}
            except ValueError:
                datos = {}
            if not isinstance(datos, dict):
                datos = {}
            resultado = cambiar(datos)
            self._db.execute("INSERT INTO ajustes (clave, valor) VALUES (?, ?) "
                             "ON CONFLICT (clave) DO UPDATE SET valor = excluded.valor",
                             (clave, json.dumps(datos, ensure_ascii=False)))
        return resultado

    def cuaderno(self, ruta_id: str) -> dict:
        try:
            datos = json.loads(self.ajuste("cuaderno:" + ruta_id) or "{}")
        except ValueError:
            datos = {}
        if not isinstance(datos, dict):
            datos = {}
        dudas = datos.get("dudas")
        return {"resumen": str(datos.get("resumen") or ""),
                "dudas": [d for d in dudas if isinstance(d, dict)] if isinstance(dudas, list) else [],
                "pendientes": int(datos.get("pendientes") or 0),
                "generacion": int(datos.get("generacion") or 0)}

    # Deleting the notebook bumps its generation. Writes that started before
    # (a chat reply or a summary still running) carry the old one and are dropped.

    def anotar_duda(self, ruta_id: str, duda: dict, maximo: int, generacion: int) -> int:
        """Keep the question; return how many are not in the summary yet."""
        def cambiar(datos):
            if int(datos.get("generacion") or 0) != generacion:
                return 0
            dudas = datos.get("dudas") if isinstance(datos.get("dudas"), list) else []
            datos["dudas"] = (dudas + [duda])[-maximo:]
            datos["pendientes"] = int(datos.get("pendientes") or 0) + 1
            return datos["pendientes"]
        return self._editar_json("cuaderno:" + ruta_id, cambiar)

    def poner_resumen(self, ruta_id: str, resumen: str, resumidas: int, generacion: int):
        def cambiar(datos):
            if int(datos.get("generacion") or 0) != generacion:
                return
            datos["resumen"] = resumen
            datos["pendientes"] = max(0, int(datos.get("pendientes") or 0) - resumidas)
        self._editar_json("cuaderno:" + ruta_id, cambiar)

    # ---------- Reading state per route: last PDF page and last exercise set per unit ----------
    # Kept here, not in the browser: the desktop app's page origin changes with its port,
    # so localStorage does not survive a restart.

    def lectura(self, ruta_id: str) -> dict:
        try:
            datos = json.loads(self.ajuste("lectura:" + ruta_id) or "{}")
        except ValueError:
            datos = {}
        if not isinstance(datos, dict):
            datos = {}
        paginas = datos.get("paginas") if isinstance(datos.get("paginas"), dict) else {}
        ejercicios = datos.get("ejercicios") if isinstance(datos.get("ejercicios"), dict) else {}
        return {"paginas": paginas, "ejercicios": ejercicios}

    def poner_pagina(self, ruta_id: str, unidad: int, pagina: int):
        def cambiar(datos):
            paginas = datos.get("paginas") if isinstance(datos.get("paginas"), dict) else {}
            paginas[str(unidad)] = pagina
            datos["paginas"] = paginas
        self._editar_json("lectura:" + ruta_id, cambiar)

    def poner_ejercicios(self, ruta_id: str, unidad: int, juego: dict | None):
        def cambiar(datos):
            juegos = datos.get("ejercicios") if isinstance(datos.get("ejercicios"), dict) else {}
            if juego is None:
                juegos.pop(str(unidad), None)
            else:
                juegos[str(unidad)] = juego
            datos["ejercicios"] = juegos
        self._editar_json("lectura:" + ruta_id, cambiar)

    def borrar_cuaderno(self, ruta_id: str):
        def cambiar(datos):
            generacion = int(datos.get("generacion") or 0) + 1
            datos.clear()
            datos["generacion"] = generacion
        self._editar_json("cuaderno:" + ruta_id, cambiar)

    # ---------- Subrayados (PDF highlights, one JSON list per route) ----------

    def subrayados(self, ruta_id: str) -> list[dict]:
        valor = self.ajuste("subrayados:" + ruta_id)
        try:
            lista = json.loads(valor) if valor else []
        except ValueError:
            return []
        return lista if isinstance(lista, list) else []

    def agregar_subrayado(self, ruta_id: str, item: dict, maximo: int) -> bool:
        clave = "subrayados:" + ruta_id
        with self._candado, self._db:
            fila = self._db.execute("SELECT valor FROM ajustes WHERE clave = ?", (clave,)).fetchone()
            try:
                lista = json.loads(fila["valor"]) if fila else []
            except ValueError:
                lista = []
            if not isinstance(lista, list):
                lista = []
            if len(lista) >= maximo:
                return False
            lista.append(item)
            self._db.execute("INSERT INTO ajustes (clave, valor) VALUES (?, ?) "
                             "ON CONFLICT (clave) DO UPDATE SET valor = excluded.valor",
                             (clave, json.dumps(lista, ensure_ascii=False)))
        return True

    def borrar_subrayado(self, ruta_id: str, item_id: str) -> bool:
        clave = "subrayados:" + ruta_id
        with self._candado, self._db:
            fila = self._db.execute("SELECT valor FROM ajustes WHERE clave = ?", (clave,)).fetchone()
            try:
                lista = json.loads(fila["valor"]) if fila else []
            except ValueError:
                return False
            quedan = [item for item in lista if not (isinstance(item, dict) and item.get("id") == item_id)]
            if len(quedan) == len(lista):
                return False
            self._db.execute("UPDATE ajustes SET valor = ? WHERE clave = ?",
                             (json.dumps(quedan, ensure_ascii=False), clave))
        return True

    def guardar_borrador(self, clave: str, codigo: str, entrada: str, solo_si_falta: bool) -> bool:
        with self._candado, self._db:
            self._db.execute("BEGIN IMMEDIATE")
            existing = self._db.execute("SELECT 1 FROM borradores WHERE clave = ?", (clave,)).fetchone()
            if existing and solo_si_falta:
                return True
            if not existing and self._db.execute("SELECT COUNT(*) FROM borradores").fetchone()[0] >= MAX_DRAFTS:
                return False
            self._db.execute(
                "INSERT INTO borradores (clave, codigo, entrada, actualizado) VALUES (?, ?, ?, ?) "
                "ON CONFLICT (clave) DO UPDATE SET codigo = excluded.codigo, "
                "entrada = excluded.entrada, actualizado = excluded.actualizado",
                (clave, codigo, entrada, _ahora()))
            return True

    def borrar_borrador(self, clave: str) -> None:
        self._ejecutar("DELETE FROM borradores WHERE clave = ?", (clave,))

    # Page storage: chats and small preferences, one text value per key.
    def valores(self, excluir: tuple[str, ...] = (), largo_maximo: int = 4000) -> dict[str, str]:
        """Small values whose key does not start with one of `excluir` (chats are fetched one by one)."""
        condiciones = " AND ".join(["substr(clave, 1, ?) != ?"] * len(excluir)) or "1"
        parametros = [x for prefijo in excluir for x in (len(prefijo), prefijo)]
        # At most 200 000 characters in all, counted by SQLite before anything is read.
        filas = self._ejecutar(
            f"SELECT clave, valor FROM (SELECT clave, valor, SUM(length(valor)) OVER (ORDER BY clave) AS total "
            f"FROM almacen WHERE {condiciones} AND length(valor) <= ?) WHERE total <= 200000",
            (*parametros, largo_maximo))
        return {f["clave"]: f["valor"] for f in filas}

    def valor(self, clave: str) -> str | None:
        filas = self._ejecutar("SELECT valor FROM almacen WHERE clave = ?", (clave,))
        return filas[0]["valor"] if filas else None

    def poner_valor(self, clave: str, valor: str, solo_si_falta: bool = False) -> int:
        """Save a value. Past MAX_STORE_KEYS the oldest chats make room (preferences and
        notices are never dropped); returns how many chats went."""
        with self._candado, self._db:
            self._db.execute("BEGIN IMMEDIATE")
            existing = self._db.execute("SELECT 1 FROM almacen WHERE clave = ?", (clave,)).fetchone()
            if existing and solo_si_falta:
                return 0
            evicted = 0
            if not existing:
                extra = self._db.execute("SELECT COUNT(*) FROM almacen").fetchone()[0] - MAX_STORE_KEYS + 1
                if extra > 0:
                    evicted = self._db.execute(
                        "DELETE FROM almacen WHERE clave IN (SELECT clave FROM almacen WHERE clave != ? AND "
                        "(substr(clave, 1, 5) = 'chat:' OR substr(clave, 1, 10) = 'chat-mesa:') "
                        "ORDER BY actualizado, clave LIMIT ?)", (clave, extra)).rowcount
            self._db.execute(
                "INSERT INTO almacen (clave, valor, actualizado) VALUES (?, ?, ?) "
                "ON CONFLICT (clave) DO UPDATE SET valor = excluded.valor, actualizado = excluded.actualizado",
                (clave, valor, _ahora()))
            return evicted

    def borrar_valor(self, clave: str) -> None:
        self._ejecutar("DELETE FROM almacen WHERE clave = ?", (clave,))

    # Spaced review cards. The id comes from the content, so the same exercise
    # or question is never added twice to a route.
    @staticmethod
    def _tarjeta(fila) -> dict:
        datos = dict(fila)
        datos["contenido"] = json.loads(datos["contenido"])
        return datos

    def agregar_tarjeta(self, ruta_id: str, unidad: int | None, contenido: dict,
                        fallo: bool = False) -> tuple[dict | None, bool]:
        """(card, added). card is None when the route is full. fallo counts a wrong answer in Practice."""
        texto = json.dumps(contenido, ensure_ascii=False, sort_keys=True)
        card_id = hashlib.sha256(f"{ruta_id}\n{texto}".encode()).hexdigest()[:24]
        with self._candado, self._db:
            self._db.execute("BEGIN IMMEDIATE")
            fila = self._db.execute("SELECT * FROM tarjetas WHERE id = ?", (card_id,)).fetchone()
            if fila:
                if fallo:
                    self._db.execute("UPDATE tarjetas SET errores = errores + 1 WHERE id = ?", (card_id,))
                    fila = self._db.execute("SELECT * FROM tarjetas WHERE id = ?", (card_id,)).fetchone()
                return self._tarjeta(fila), False
            if self._db.execute("SELECT COUNT(*) FROM tarjetas WHERE ruta_id = ?", (ruta_id,)).fetchone()[0] >= MAX_CARDS:
                return None, False
            ahora = _ahora()
            self._db.execute("INSERT INTO tarjetas (id, ruta_id, unidad, contenido, creada, vence, errores) "
                             "VALUES (?, ?, ?, ?, ?, ?, ?)", (card_id, ruta_id, unidad, texto, ahora, ahora, int(fallo)))
            return self._tarjeta(self._db.execute("SELECT * FROM tarjetas WHERE id = ?", (card_id,)).fetchone()), True

    def tarjeta(self, card_id: str) -> dict | None:
        filas = self._ejecutar("SELECT * FROM tarjetas WHERE id = ?", (card_id,))
        return self._tarjeta(filas[0]) if filas else None

    def tarjetas_pendientes(self, ruta_id: str, ahora: str, maximo: int) -> list[dict]:
        filas = self._ejecutar("SELECT * FROM tarjetas WHERE ruta_id = ? AND vence <= ? ORDER BY vence LIMIT ?",
                               (ruta_id, ahora, maximo))
        return [self._tarjeta(f) for f in filas]

    def resumen_tarjetas(self, ruta_id: str, ahora: str) -> dict:
        fila = self._ejecutar("SELECT COUNT(*) AS total, SUM(vence <= ?) AS pendientes, "
                              "MIN(CASE WHEN vence > ? THEN vence END) AS proxima FROM tarjetas WHERE ruta_id = ?",
                              (ahora, ahora, ruta_id))[0]
        return {"total": fila["total"], "pendientes": fila["pendientes"] or 0, "proxima": fila["proxima"]}

    def repasar_tarjeta(self, card_id: str, nota: int, ahora: datetime, planificar) -> dict | None:
        """Grade a due card in one step. None if it is missing or not due (answered elsewhere)."""
        with self._candado, self._db:
            self._db.execute("BEGIN IMMEDIATE")
            fila = self._db.execute("SELECT * FROM tarjetas WHERE id = ?", (card_id,)).fetchone()
            if not fila or fila["vence"] > ahora.isoformat(timespec="seconds"):
                return None
            estado = planificar(dict(fila), nota, ahora)
            # FSRS counts a lapse only after a card was learnt; any other "Again" is a mistake too.
            extra_miss = int(nota == 1 and estado["fallos"] == fila["fallos"])
            self._db.execute("UPDATE tarjetas SET vence = ?, estabilidad = ?, dificultad = ?, repasos = ?, fallos = ?, "
                             "ultimo = ?, errores = errores + ? WHERE id = ?",
                             (estado["vence"], estado["estabilidad"], estado["dificultad"], estado["repasos"],
                              estado["fallos"], estado["ultimo"], extra_miss, card_id))
            return estado

    def tarjetas_ruta(self, ruta_id: str) -> list[dict]:
        return [self._tarjeta(f) for f in self._ejecutar("SELECT * FROM tarjetas WHERE ruta_id = ?", (ruta_id,))]

    def errores_ruta(self, ruta_id: str, maximo: int) -> list[dict]:
        """Cards missed most (Practice, practice exams and review lapses)."""
        filas = self._ejecutar("SELECT * FROM tarjetas WHERE ruta_id = ? AND errores + fallos > 0 "
                               "ORDER BY errores + fallos DESC, ultimo DESC LIMIT ?", (ruta_id, maximo))
        return [self._tarjeta(f) for f in filas]

    def adelantar_tarjeta(self, card_id: str, ahora: str, fallo: bool) -> bool:
        """Due now; fallo also counts a miss (a practice exam)."""
        with self._candado, self._db:
            cursor = self._db.execute("UPDATE tarjetas SET vence = MIN(vence, ?), errores = errores + ? WHERE id = ?",
                                      (ahora, int(fallo), card_id))
            return cursor.rowcount > 0

    def borrar_tarjeta(self, card_id: str) -> None:
        self._ejecutar("DELETE FROM tarjetas WHERE id = ?", (card_id,))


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
