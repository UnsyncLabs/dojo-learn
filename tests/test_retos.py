# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Tests de retos: carga, casos, comparación, ejecutor aislado, validación y guardado."""
import json
import shutil
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(RAIZ / "herramientas"))

from servidor import ejecutor  # noqa: E402
from servidor.retos import (cargar_retos, guardar_reto, id_libre, normalizar,  # noqa: E402
                            normalizar_reto, primera_diferencia, publica, validar)
import validar as script_validar  # noqa: E402


requires_bwrap = pytest.mark.skipif(not ejecutor.hay_aislamiento(), reason="bubblewrap no puede aislar")

def test_shared_stdout_normalization():
    from herramientas.validar import normalizar as validator_normalize
    from servidor.rust_client import normalize as runner_normalize

    vector_file = Path(__file__).parent / "fixtures" / "stdout.json"
    for case in json.loads(vector_file.read_text()):
        assert normalizar(case["input"]) == case["lines"]
        assert validator_normalize(case["input"]) == case["lines"]
        assert runner_normalize(case["input"]) == case["lines"]


def test_espacios_al_inicio_si_cuentan():
    assert primera_diferencia(" a", "a") == 1


def test_primera_diferencia():
    assert primera_diferencia("a\nb\n", "a\nb") is None
    assert primera_diferencia("a\nX\nc", "a\nb\nc") == 2
    assert primera_diferencia("a", "a\nb") == 2
    assert primera_diferencia("a\nb\nc", "a\nb") == 3


def test_cargan_los_retos_y_todos_tienen_casos():
    retos = cargar_retos(FIXTURES / "retos")
    assert set(retos) == {"u04-convertir-entradas", "u06-etiquetas-de-colores", "u07-catalogo-de-frutas"}
    assert all(r["ruta"] == "cuaderno-python" for r in retos.values())
    for reto in retos.values():
        assert reto["casos"] and all("salida_esperada" in c for c in reto["casos"])
    assert len(retos["u04-convertir-entradas"]["casos"]) == 4


def test_formato_viejo_se_lee_como_un_caso():
    reto = normalizar_reto({"id": "x", "titulo": "X", "ruta": "r", "unidad": 1, "tema": "t",
                            "dificultad": "facil", "enunciado": "e", "solucion": "print(1)",
                            "entrada": [3], "salida_esperada": "1\n"})
    assert reto["casos"] == [{"entrada": ["3"], "salida_esperada": "1\n"}]


@pytest.mark.parametrize(("locks", "solution"), [
    ([0], "  fixed\nlast"),
    ([3], "  fixed\nlast"),
    ([True], "  fixed\nlast"),
    ([1, 1], "  fixed\nlast"),
    (None, "  fixed\nlast"),
    ("1", "  fixed\nlast"),
    ([1], "fixed\nlast"),
    ([1], "  fixed \nlast"),
    ([1, 2], "last\n  fixed"),
])
def test_invalid_locked_lines(locks, solution):
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    with pytest.raises(ValueError, match="lineas_bloqueadas|línea bloqueada"):
        normalizar_reto({**challenge, "codigo_inicial": "  fixed\nlast\n",
                         "lineas_bloqueadas": locks, "solucion": solution})


def test_locked_lines_as_exact_ordered_subsequence():
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    locked = normalizar_reto({**challenge, "codigo_inicial": "fixed\r\n\r\nfixed\r\n",
                             "lineas_bloqueadas": [3, 1, 2],
                             "solucion": "fixed\n\nextra\nfixed"})
    assert locked["lineas_bloqueadas"] == [1, 2, 3]
    with pytest.raises(ValueError, match="línea bloqueada 3"):
        normalizar_reto({**locked, "solucion": "fixed\n\nextra"})


@pytest.mark.parametrize("starter, message", [
    ({"es": "# Explica\n"}, "mapa con en"),
    ({"en": "# Explain\n", "es": ["# Explica"]}, "mapa con en"),
    ({"en": "# Explain\nx = 1\n", "es": "# Explica\n\nx = 1\n"}, "mismas líneas"),
    ({"en": "# Explain\nx = 1\n", "es": "# Explica\nx = 2\n"}, "texto de los comentarios"),
    ({"en": 'text = """\n# literal\n"""\n', "es": 'text = """\n# cadena\n"""\n'},
     "texto de los comentarios"),
    ({"en": 'print("# literal")\n', "es": 'print("# cadena")\n'}, "texto de los comentarios"),
])
def test_invalid_localized_starter(starter, message):
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    with pytest.raises(ValueError, match=message):
        normalizar_reto({**challenge, "codigo_inicial": starter})


@pytest.mark.parametrize(("language", "literal"), [
    ("cpp", 'R"delim( // /* " literal )delim"'),
    ("java", '"""\n// /* " literal\n"""'),
    ("rust", 'r#" // /* " literal "#'),
])
def test_compiled_localized_starter_preserves_literals(language, literal):
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    starter = {"en": f'{literal}; // Explain\n/* Another\n * comment */\n',
               "es": f'{literal}; // Explica\n/* Otro\n * comentario */\n'}
    assert normalizar_reto({**challenge, "codigo_inicial": starter},
                           lenguaje=language)["codigo_inicial"] == starter
    starter["es"] = starter["es"].replace("literal", "cadena")
    with pytest.raises(ValueError, match="texto de los comentarios"):
        normalizar_reto({**challenge, "codigo_inicial": starter}, lenguaje=language)


def test_localized_cpp_starter_preserves_include_paths():
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    starter = {"en": "#include <lessons//english.h>\n", "es": "#include <lessons//spanish.h>\n"}
    with pytest.raises(ValueError, match="texto de los comentarios"):
        normalizar_reto({**challenge, "codigo_inicial": starter}, lenguaje="cpp")


def test_localized_rust_starter_preserves_comment_kind():
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    starter = {"en": "// Explain\n", "es": "/// Explica\n"}
    with pytest.raises(ValueError, match="texto de los comentarios"):
        normalizar_reto({**challenge, "codigo_inicial": starter}, lenguaje="rust")


def test_localized_starter_locks_keep_existing_draft_lines():
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    starter = {"en": "# Explain\nx = 1\n", "es": "# Explica\nx = 1\n"}
    challenge = {**challenge, "codigo_inicial": starter, "solucion": "x = 1\nprint(x)\n"}
    assert normalizar_reto({**challenge, "lineas_bloqueadas": [2]})["lineas_bloqueadas"] == [2]
    with pytest.raises(ValueError, match="línea bloqueada 1 debe ser idéntica"):
        normalizar_reto({**challenge, "lineas_bloqueadas": [1]})
    with pytest.raises(ValueError, match="números de línea válidos"):
        normalizar_reto({**challenge, "lineas_bloqueadas": [3]})


def test_publica_quita_solucion_y_trampas():
    for reto in cargar_retos(FIXTURES / "retos").values():
        p = publica(reto)
        assert "solucion" not in p and "trampas" not in p


def test_reto_mal_formado_da_error(tmp_path):
    (tmp_path / "x.yaml").write_text("id: x\ntitulo: X\n")
    with pytest.raises(ValueError, match="faltan campos"):
        cargar_retos(tmp_path)


@requires_bwrap
def test_ejecutor_aislado_sin_red_ni_home():
    result = ejecutor.ejecutar(
        "import os, socket\n"
        "print(os.path.exists('/home'))\n"
        "try:\n    socket.create_connection(('1.1.1.1', 80), 2)\n"
        "except OSError:\n    print('sin red')\n", [])
    assert result.ok
    assert result.stdout == "False\nsin red\n", result.stderr


@requires_bwrap
def test_ejecutor_input_no_imprime_prompt():
    result = ejecutor.ejecutar('n = input("Número: ")\nprint(n)', ["7"])
    assert result.stdout == "7\n"


@requires_bwrap
@pytest.mark.skipif(not shutil.which("rustc"), reason="falta rustc")
def test_validar_todos_ok():
    assert script_validar.main([]) == 0


@requires_bwrap
def test_validar_detecta_salida_rota():
    reto = dict(cargar_retos(FIXTURES / "retos")["u07-catalogo-de-frutas"])
    reto["casos"] = [{"entrada": [], "salida_esperada": "peras\n4\n"}]
    assert validar(reto)[0].startswith("caso 1: la solución línea 2")


@requires_bwrap
def test_validar_detecta_timeout(monkeypatch):
    monkeypatch.setattr(ejecutor, "TIMEOUT_S", 1)
    reto = {"solucion": "while True: pass", "casos": [{"entrada": [], "salida_esperada": ""}]}
    assert "tardó" in validar(reto)[0]


@requires_bwrap
def test_trampa_que_pasa_todo_es_un_problema():
    reto = {"solucion": "print(1)", "casos": [{"entrada": [], "salida_esperada": "1\n"}],
            "trampas": ["print(1)", "print(2)"]}
    assert validar(reto) == ["trampa 1: pasa todos los casos (faltan casos que la detecten)"]


@requires_bwrap
def test_validar_detecta_trampa_sin_try():
    challenge = cargar_retos(FIXTURES / "retos")["u04-convertir-entradas"]
    assert validar(challenge) == []


def test_id_libre():
    assert id_libre(6, "Lista de Compras ñ!", {}) == "u06-lista-de-compras-n"
    assert id_libre(6, "A", {"u06-a": 1, "u06-a-2": 1}) == "u06-a-3"


def test_guardar_reto_no_sobrescribe(tmp_path):
    reto = normalizar_reto({"id": "u06-x", "titulo": "X", "ruta": "r", "unidad": 6, "tema": "t",
                            "dificultad": "facil", "enunciado": "uno\ndos\n",
                            "solucion": "print(1)\n", "casos": [{"entrada": [], "salida_esperada": "1\n"}]})
    archivo = guardar_reto(reto, tmp_path)
    assert "enunciado: |" in archivo.read_text()
    assert yaml.safe_load(archivo.read_text())["enunciado"] == "uno\ndos\n"
    with pytest.raises(FileExistsError):
        guardar_reto(reto, tmp_path)


# ---------- Rutas y lectura de libros ----------

from servidor import creador_rutas, paths, perfil, progreso  # noqa: E402
from servidor.rutas import cargar_rutas, descripcion_hasta, guardar_ruta, normalizar_ruta  # noqa: E402


def test_ruta_del_libro_carga():
    ruta = cargar_rutas(FIXTURES / "rutas")["cuaderno-python"]
    assert ruta["lenguaje"] == "python" and ruta["unidades"][2]["id"] == "colecciones"
    assert ruta["unidades"][1]["id"] == "u04"
    texto = descripcion_hasta(ruta, 6)
    assert "Unidad 6 (Colecciones)" in texto and "Unidad 7" not in texto


def test_ruta_con_lenguaje_desconocido_falla():
    with pytest.raises(ValueError, match="lenguaje"):
        normalizar_ruta({"id": "x", "titulo": "X", "lenguaje": "cobol",
                         "unidades": [{"numero": 1, "titulo": "U"}]})


def test_titulos_de_seccion():
    text = ("3\nPLANTAS\n\nCada planta tiene un ritmo distinto.\n\n"
            "Riego por goteo\nRiega cerca de las raíces.\n\n>>> agua = 2\n\n"
            "Horas de luz\nObserva la sombra.\n\nFigure 3-1: Huerto\n\nHoras de luz\n")
    assert creador_rutas.titulos_de_seccion(text) == ["Riego por goteo", "Horas de luz"]


def test_poner_paginas():
    units = [{"numero": 3, "titulo": "Riego"}, {"numero": 4, "titulo": "Semillas"},
             {"numero": 5, "titulo": "Cosecha"}]
    creador_rutas.poner_paginas(units, [("Capítulo 3: Riego", 10), ("Capítulo 4: Semillas", 16)])
    assert [unit.get("pagina") for unit in units] == [10, 16, None]


def test_poner_paginas_uses_page_text_for_unmatched_bookmarks():
    titles = ["Listas", "Árboles binarios", "Riego por goteo", "Semillas", "Cosecha"]
    units = [{"numero": index, "titulo": title} for index, title in enumerate(titles, 1)]
    text = ("La introducción menciona listas y árboles binarios.\f"
            "Estamos en el capítulo 2.\nÁRBOLES   BINARIOS!\nUna explicación.\f"
            "Riego por\ngoteo\nUna explicación.\fListas\nSemillas")
    creador_rutas.poner_paginas(units, [("Capítulo 1: Listas", 1)], text)
    assert [unit.get("pagina") for unit in units] == [1, 2, 3, 4, None]


def test_tipo_de_error():
    assert progreso.tipo_de_error("Traceback...\nIndexError: list index out of range") == "IndexError"
    assert progreso.tipo_de_error("Tiempo agotado (5 s)") == "tiempo agotado"
    assert progreso.tipo_de_error("") is None


def test_secciones_con_paginas():
    pages = ("PLANTAS\n\nIntroducción al cultivo.\n\nRiego por goteo\nRiega las raíces.\n\n"
             "Plantas\ntexto\n\fHoras de luz\nMide la sombra.\n\nPlantas\ntexto\n"
             "\fPreparar la tierra\nAfloja el suelo.\n\nPlantas\ntexto\n")
    extraction = creador_rutas.pdf_reader.Extraction(pages=12, outline=[], text="\f" * 9 + pages)
    sections = creador_rutas.secciones(extraction, 10, 12, "Plantas")
    assert [(section["titulo"], section["pagina"]) for section in sections] == [
        ("Riego por goteo", 10), ("Horas de luz", 11), ("Preparar la tierra", 12)]
    assert sections[0]["texto"].startswith("Riega las raíces.")


@pytest.mark.parametrize(
    "kind, item_id, load, save",
    [("rutas", "python-start", cargar_rutas, guardar_ruta),
     ("retos", "py-01-museum-door", cargar_retos, guardar_reto)],
)
def test_user_catalog_overrides_examples(tmp_path, monkeypatch, caplog, kind, item_id,
                                         load, save):
    root = tmp_path / "user"
    folder = root / kind
    monkeypatch.setenv("DOJO_DATOS", str(root))
    monkeypatch.delenv(f"DOJO_{kind.upper()}", raising=False)
    originals = load()
    assert not folder.exists()
    replacement = {**originals[item_id], "titulo": "Mi versión"}
    assert save(replacement) == folder / f"{item_id}.yaml"
    merged = load()
    assert set(merged) == set(originals)
    assert merged[item_id]["titulo"] == "Mi versión"
    assert item_id in caplog.text and "se usan los datos del usuario" in caplog.text

    override = tmp_path / "override"
    monkeypatch.setenv(f"DOJO_{kind.upper()}", str(override))
    assert load()[item_id]["titulo"] == originals[item_id]["titulo"]
    assert save(replacement).parent == override
    monkeypatch.setenv(f"DOJO_{kind.upper()}", str(paths.EXAMPLES / kind))
    with pytest.raises(ValueError, match="sólo lectura"):
        save({**replacement, "id": "should-not-be-written"})


def test_profile_uses_neutral_context_without_interests(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    neutral = perfil.practice_context(perfil.load_profile())
    assert "compras, notas o clima" in neutral
    profile_path = tmp_path / "perfil.yaml"
    profile_path.write_text("intereses: []\n", encoding="utf-8")
    assert perfil.practice_context(perfil.load_profile()) == neutral
    profile_path.write_text("intereses: [jardinería, música]\n", encoding="utf-8")
    assert "jardinería, música" in perfil.practice_context(perfil.load_profile())


def test_progress_migration_preserves_rows_and_is_idempotent(tmp_path):
    original = tmp_path / "old.sqlite"
    old_units = [("cuaderno-python", 4, "en_curso", "2026-01-01"),
                 ("cuaderno-python", 6, "hecha", "2026-01-02"),
                 ("missing-route", 3, "pendiente", "2026-01-03")]
    attempt = (1, "2026-01-01", "u04-convertir-entradas", "cuaderno-python", 4, 1, 4, 4, None)
    with closing(sqlite3.connect(original)) as db:
        db.executescript(progreso.ESQUEMA)
        db.execute("""CREATE TABLE unidades (
            ruta_id TEXT, numero INTEGER, estado TEXT, actualizado TEXT,
            PRIMARY KEY (ruta_id, numero))""")
        db.executemany("INSERT INTO unidades VALUES (?, ?, ?, ?)", old_units)
        db.execute("INSERT INTO intentos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", attempt)
        db.execute("INSERT INTO ajustes VALUES ('ruta_activa', 'cuaderno-python')")
        db.commit()

    copy = tmp_path / "dojo.sqlite"
    shutil.copyfile(original, copy)
    routes = cargar_rutas(FIXTURES / "rutas")
    with closing(progreso.Progreso(copy, routes=routes)) as tracker:
        assert tracker.estados("cuaderno-python") == {"u04": "en_curso", "colecciones": "hecha"}
        assert tracker.estados("missing-route") == {"u03": "pendiente"}
        assert tracker.resumen_retos()["u04-convertir-entradas"] == {"intentos": 1, "aprobado": True}
        assert tracker.ajuste("ruta_activa") == "cuaderno-python"
    [backup] = tmp_path.glob("dojo.sqlite.bak-*")
    with closing(sqlite3.connect(backup)) as db:
        assert db.execute("SELECT * FROM unidades ORDER BY ruta_id, numero").fetchall() == old_units
        assert db.execute("SELECT * FROM intentos").fetchone() == attempt
        assert db.execute("PRAGMA user_version").fetchone() == (0,)
    with closing(sqlite3.connect(copy)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (progreso.SCHEMA_VERSION,)
        assert db.execute("SELECT actualizado FROM unidades ORDER BY ruta_id, actualizado").fetchall() == [
            (row[-1],) for row in old_units]
    migrated = copy.read_bytes()
    with closing(progreso.Progreso(copy, routes=routes)):
        pass
    assert copy.read_bytes() == migrated
    assert list(tmp_path.glob("dojo.sqlite.bak-*")) == [backup]


def test_version_one_upgrade_keeps_progress_and_reopens_drafts(tmp_path):
    path = tmp_path / "dojo.sqlite"
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript(progreso.ESQUEMA)
        db.execute(progreso.UNIT_SCHEMA)
        db.execute("INSERT INTO unidades VALUES ('python-start', 'u01', 'hecha', '2026-01-01')")
        db.execute("PRAGMA user_version = 1")
    with closing(progreso.Progreso(path)) as tracker:
        assert tracker.estados("python-start") == {"u01": "hecha"}
        assert tracker.guardar_borrador("mesa:python-start/u01", "print(1)", "42", False)
    with closing(progreso.Progreso(path)) as tracker:
        draft = tracker.borrador("mesa:python-start/u01")
        assert (draft["codigo"], draft["entrada"]) == ("print(1)", "42")
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone() == (progreso.SCHEMA_VERSION,)


def test_folder_routes_from_user_data_and_independent_folder_order(tmp_path, monkeypatch):
    import yaml

    root = tmp_path / "rutas" / "sample"
    unit = root / "unidades" / "42-first-part"
    challenges = unit / "retos"
    challenges.mkdir(parents=True)
    (root / "ruta.yaml").write_text(yaml.safe_dump({
        "version_esquema": 1, "id": "sample", "lenguaje": "python", "titulo": "Sample",
        "unidades": [
            {"id": "second", "orden": 2, "titulo": "Second", "prerrequisitos": ["first-part"]},
            {"id": "first-part", "orden": 1, "titulo": "First"},
        ],
    }))
    (unit / "leccion.en.md").write_text("## First chapter\n")
    (challenges / "bundled.yaml").write_text(yaml.safe_dump({
        "id": "bundled", "titulo": "Run", "tema": "input", "dificultad": "facil",
        "enunciado": "Print 1", "salida_esperada": "1\n", "solucion": "print(1)",
    }))
    monkeypatch.setenv("DOJO_RUTAS", str(root.parent))
    monkeypatch.setenv("DOJO_RETOS", str(tmp_path / "alternate_challenges"))
    route = cargar_rutas()["sample"]
    assert [entry["id"] for entry in route["unidades"]] == ["first-part", "second"]
    assert route["unidades"][0]["_lessons"]["en"] == "## First chapter\n"
    bundled = cargar_retos()["bundled"]
    assert (bundled["ruta"], bundled["unidad_id"], bundled["unidad"]) == ("sample", "first-part", 1)

    outside = tmp_path / "outside.md"
    outside.write_text("outside")
    try:
        (unit / "leccion.es.md").symlink_to(outside)
    except OSError as exc:
        if getattr(exc, "winerror", None) == 1314:
            pytest.skip("Windows did not grant permission to create symlinks")
        raise
    with pytest.raises(ValueError, match="route path leaves its folder"):
        cargar_rutas()
    with pytest.raises(ValueError, match="route path leaves its folder"):
        cargar_retos()


def test_traps_need_wrong_stdout_unless_runtime_error_is_allowed(monkeypatch):
    cases = [{"entrada": [], "salida_esperada": "1"}]
    outcomes = {
        "solution": ejecutor.Result("1", "", 0, False, False),
        "wrong": ejecutor.Result("2", "", 0, False, False),
        "runtime": ejecutor.Result("", "ValueError", 1, False, False),
        "compile": ejecutor.Result("", ejecutor.PYTHON_COMPILE_MARKER + "invalid syntax",
                                  ejecutor.PYTHON_COMPILE_FAILURE, False, False),
    }
    monkeypatch.setattr(ejecutor, "ejecutar", lambda code, lines: outcomes[code])
    reto = {"solucion": "solution", "casos": cases, "trampas": ["wrong", "runtime", "compile"]}
    problems = validar(reto)
    assert len(problems) == 2 and "ejecución" in problems[0] and "no compiló" in problems[1]
    assert validar({**reto, "trampa_puede_fallar": True}) == [problems[1]]


def test_strict_content_diagnostics(tmp_path):
    routes = cargar_rutas(paths.EXAMPLES / "rutas")
    challenges = cargar_retos(paths.EXAMPLES / "retos")
    assert not list(script_validar.metadata_errors(routes, challenges, True))

    folder = tmp_path / "weather"
    unit = folder / "unidades" / "01-rain"
    unit.mkdir(parents=True)
    title = {"es": "Lluvia", "en": "Rain"}
    (folder / "ruta.yaml").write_text(yaml.safe_dump({
        "id": "weather", "version_esquema": 1, "titulo": title,
        "descripcion": {"en": "Read the forecast."},
        "unidades": [{
            "id": "rain", "orden": 1, "titulo": title, "resumen": title,
            "temas": {"es": ["lluvia"], "en": ["rain"]},
        }],
    }), encoding="utf-8")
    (unit / "leccion.es.md").write_text("# Lluvia\n", encoding="utf-8")
    fixture_routes = cargar_rutas(tmp_path)
    fixture_routes["weather"]["unidades"][0]["prerrequisitos"] = ["unknown"]
    problems = list(script_validar.metadata_errors(fixture_routes, {}, True))
    assert len(problems) == 3
    assert any("descripcion" in problem for problem in problems)
    assert any("leccion.en.md" in problem for problem in problems)
    assert any("prerrequisito" in problem for problem in problems)

    reto = {"enunciado": {"es": "Imprime el estado.", "en": "Print the status."},
            "casos": [{"salida_esperada": "RAINY\n"}]}
    assert "RAINY" in next(script_validar.shared_output_warnings(reto))
    reto["enunciado"] = {"es": "Imprime RAINY.", "en": "Print RAINY."}
    assert not list(script_validar.shared_output_warnings(reto))


def test_version_two_upgrade_adds_page_storage_and_keeps_drafts(tmp_path):
    path = tmp_path / "dojo.sqlite"
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript(progreso.ESQUEMA)
        db.execute(progreso.UNIT_SCHEMA)
        db.execute(progreso.DRAFT_SCHEMA)
        db.execute("INSERT INTO borradores VALUES ('mesa:a/u01', 'print(1)', '', '2026-01-01')")
        db.execute("PRAGMA user_version = 2")
    with closing(progreso.Progreso(path)) as tracker:
        assert tracker.borrador("mesa:a/u01")["codigo"] == "print(1)"
        tracker.poner_valor("chat:x", "[]")
        tracker.poner_valor("chat:x", "[1]", solo_si_falta=True)
        assert tracker.valor("chat:x") == "[]"
        tracker.poner_valor("visited", "yes")
        assert tracker.valores(excluir=("chat:",)) == {"visited": "yes"}


def test_page_storage_keeps_the_newest_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(progreso, "MAX_STORE_KEYS", 3)
    times = iter(f"2026-01-01T00:00:0{n}" for n in range(9))
    monkeypatch.setattr(progreso, "_ahora", lambda: next(times))
    with closing(progreso.Progreso(tmp_path / "dojo.sqlite")) as tracker:
        for key in ("chat:a", "pref", "chat:b"):
            assert tracker.poner_valor(key, key) == 0
        assert tracker.poner_valor("chat:c", "c") == 1
        assert sorted(tracker.valores()) == ["chat:b", "chat:c", "pref"]
        # Past the cap with no chat left to drop, a preference is still saved.
        tracker.borrar_valor("chat:b")
        tracker.borrar_valor("chat:c")
        for key in ("p1", "p2", "p3"):
            assert tracker.poner_valor(key, key) == 0
        assert len(tracker.valores()) == 4


def test_unreleased_version_three_without_cards_gets_its_tables(tmp_path):
    path = tmp_path / "dojo.sqlite"
    with closing(progreso.Progreso(path)):
        pass
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("DROP TABLE tarjetas")
        db.execute("INSERT INTO almacen VALUES ('chat:x', '[]', '2026-01-01')")
    with closing(progreso.Progreso(path)) as tracker:
        assert tracker.resumen_tarjetas("r", "2026-12-09T00:00:00") == {"total": 0, "pendientes": 0, "proxima": None}
        assert tracker.valor("chat:x") == "[]"


def test_unreleased_cards_table_without_mistakes_gets_the_column(tmp_path):
    path = tmp_path / "dojo.sqlite"
    with closing(progreso.Progreso(path)):
        pass
    old = progreso.CARD_SCHEMA.replace(",\n    errores     INTEGER NOT NULL DEFAULT 0", "")
    assert "errores" not in old
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("DROP TABLE tarjetas")
        db.execute(old)
    with closing(progreso.Progreso(path)) as tracker:
        card, added = tracker.agregar_tarjeta("r", None, {"tipo": "pregunta", "frente": "a", "reverso": "b"}, fallo=True)
        assert added and card["errores"] == 1
