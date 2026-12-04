# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import stat
import zipfile
from urllib.parse import urljoin

import pytest
from fastapi.testclient import TestClient

from libros_fixture import EXERCISE_A, EXERCISE_B, PNG, Entry, epub, indexed_epub, zip_bytes
from servidor import app, ejecutor, generador, ia, libros, retos

ORIGIN = {"Origin": app.APP_ORIGIN}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.delenv("DOJO_RETOS", raising=False)
    monkeypatch.delenv("DOJO_RUTAS", raising=False)
    with TestClient(app.app, base_url=app.APP_ORIGIN) as fixture:
        yield fixture


@pytest.mark.parametrize("version", [2, 3])
def test_epub_index_uses_spine_order_and_nested_sections(version):
    book = libros.parse_book(epub(version), "epub")
    assert book.title == "Small book"
    assert [chapter.title for chapter in book.chapters] == ["Numbers", "Strings"]
    assert [section["titulo"] for section in book.chapters[0].sections] == ["Exercises"]
    assert EXERCISE_A in book.chapters[0].sections[0]["texto"]
    assert book.assets == ["img/dot.png"]


@pytest.mark.parametrize("version", [2, 3])
def test_epub_book_container_promotes_twelve_chapters_without_front_or_back_matter(version):
    documents = {
        "cover.xhtml": '<body role="doc-cover"><h1>Jacket</h1><p>Cover only.</p></body>',
        "epigraph.xhtml": '<section epub:type="epigraph"><p>Opening verse only.</p></section>',
        "opening.xhtml": "<h1>Book title</h1><p>Container only.</p>",
    }
    entries = []
    for number in range(1, 13):
        file = f"chapter-{number}.xhtml"
        documents[file] = (f'<h1>Chapter {number}</h1><h2 id="drill">Exercises</h2>'
                           f'<p>Exercise for chapter {number}.</p>')
        entries.append(Entry(f"Chapter {number}", file, (Entry("Exercises", f"{file}#drill"),)))
    documents.update({
        "credits.xhtml": "<h1>Production notes</h1><p>Credits only.</p>",
        "pictures.xhtml": "<h1>Lista de ilustraciones</h1><p>Illustrations only.</p>",
    })
    toc = (Entry("Jacket", "cover.xhtml"), Entry("An opening verse", "epigraph.xhtml"),
           Entry("Book title", "opening.xhtml", tuple(reversed(entries))),
           Entry("Production notes", "credits.xhtml"), Entry("Lista de ilustraciones", "pictures.xhtml"))
    book = libros.parse_book(indexed_epub(
        version, documents, toc, guide='<reference type="other.colophon" href="credits.xhtml"/>',
        landmarks=(Entry("Production notes", "credits.xhtml", attrs='epub:type="colophon"'),),
    ), "epub")

    assert [chapter.title for chapter in book.chapters] == [f"Chapter {n}" for n in range(1, 13)]
    for number, chapter in enumerate(book.chapters, 1):
        assert [section["titulo"] for section in chapter.sections] == ["Exercises"]
        assert f"Exercise for chapter {number}." in chapter.sections[0]["texto"]
        assert "only." not in chapter.markup


@pytest.mark.parametrize("version", [2, 3])
@pytest.mark.parametrize("heading_level", [1, 2])
def test_epub_parts_support_linked_and_unlinked_groups_and_chapters_in_one_file(version, heading_level):
    documents = {
        "shared.xhtml": f"""<h{heading_level} id="one">Chapter one</h{heading_level}>
                            <h2 id="drill">Exercises</h2><p>One exercise.</p>
                            <h{heading_level} id="two">Chapter two</h{heading_level}>
                            <h2>Review</h2><p>Another exercise.</p>
                            <section id="notes" epub:type="bibliography"><h2>Notes</h2>
                            <p>Omitted references.</p></section>""",
        "three.xhtml": "<h1>Chapter three</h1><h2>Practice</h2><p>Last exercise.</p>",
        "last.xhtml": "<h1>Publication history</h1><p>Omitted publication history.</p>",
    }
    toc = (
        Entry("Part I", "shared.xhtml#one", (
            Entry("Chapter one", "shared.xhtml#one", (Entry("Exercises", "shared.xhtml#drill"),)),
            Entry("Chapter two", "shared.xhtml#two"),
        )),
        Entry("Part II", children=(Entry("Chapter three", "three.xhtml"),)),
        Entry("Publication history", "last.xhtml", attrs='role="doc-imprint"'),
    )
    book = libros.parse_book(indexed_epub(version, documents, toc), "epub")

    assert [chapter.title for chapter in book.chapters] == ["Chapter one", "Chapter two", "Chapter three"]
    assert [[section["titulo"] for section in chapter.sections] for chapter in book.chapters] == [
        ["Exercises"], ["Review"], ["Practice"],
    ]
    assert all("Omitted" not in chapter.markup for chapter in book.chapters)


def test_epub_preserves_material_if_it_is_the_only_readable_content():
    documents = {"credits.xhtml": '<body epub:type="colophon"><p>Only material.</p></body>'}
    book = libros.parse_book(indexed_epub(3, documents, (Entry("Colophon", "credits.xhtml"),)), "epub")
    assert [chapter.title for chapter in book.chapters] == ["Colophon"]
    assert "Only material." in book.chapters[0].markup


def test_epub_unit_limit_keeps_later_chapters_readable():
    limit = libros.MAX_EPUB_CHAPTERS
    entries = tuple(Entry(f"Chapter {n}", f"section-{n}.xhtml") for n in range(1, limit + 3))
    documents = {entry.href: f"<h1>{entry.title}</h1><p>Text for {entry.title}.</p>" for entry in entries}
    book = libros.parse_book(indexed_epub(3, documents, entries), "epub")

    assert len(book.chapters) == limit
    assert [section["titulo"] for section in book.chapters[-1].sections] == [
        f"Chapter {limit + 1}", f"Chapter {limit + 2}",
    ]
    assert f"Text for Chapter {limit + 2}." in book.chapters[-1].markup


@pytest.mark.parametrize("name", ["../chapter.html", "a/../chapter.html", "/chapter.html",
                                  "C:/chapter.html", "a\\chapter.html"])
def test_unsafe_archive_paths_are_rejected(name):
    # ZipInfo() turns "\\" into "/" on Windows; set the stored name directly so the
    # archive really carries the hostile name on every system.
    entry = zipfile.ZipInfo("placeholder.html")
    entry.filename = entry.orig_filename = name
    with pytest.raises(libros.BookError, match="book_invalid"):
        libros.parse_book(zip_bytes([(entry, "<h1>Chapter</h1>")]), "zip")


def test_zip_bounds_and_symlinks(monkeypatch):
    link = zipfile.ZipInfo("link.html")
    link.create_system = 3
    link.external_attr = (stat.S_IFLNK | 0o777) << 16
    with pytest.raises(libros.BookError, match="book_invalid"):
        libros.parse_book(zip_bytes([(link, "body.html")]), "zip")
    with pytest.raises(libros.BookError, match="book_limits"):
        libros.parse_book(zip_bytes([("body.html", "x" * 100000)]), "zip")
    archive = zip_bytes([("a.html", "a" * 100), ("b.html", "b" * 100)])
    monkeypatch.setattr(libros, "MAX_ENTRY", 80)
    with pytest.raises(libros.BookError, match="book_limits"):
        libros.parse_book(archive, "zip")
    monkeypatch.setattr(libros, "MAX_ENTRY", 110)
    monkeypatch.setattr(libros, "MAX_TOTAL", 150)
    with pytest.raises(libros.BookError, match="book_limits"):
        libros.parse_book(archive, "zip")
    monkeypatch.setattr(libros, "MAX_ENTRIES", 1)
    with pytest.raises(libros.BookError, match="book_limits"):
        libros.parse_book(archive, "zip")
    monkeypatch.setattr(libros, "MAX_SECONDS", -1)
    with pytest.raises(libros.BookError, match="book_timeout"):
        libros.parse_book(b"# Example", "md")


def test_epub_drm_and_font_obfuscation(client, tmp_path):
    encryption = ('<encryption><EncryptedData><EncryptionMethod Algorithm="{algorithm}"/>'
                  '<CipherData><CipherReference URI="{uri}"/></CipherData>'
                  '</EncryptedData></encryption>')
    for extra in [("META-INF/rights.xml", "<rights/>"),
                  ("META-INF/encryption.xml", encryption.format(algorithm="aes", uri="OPS/start.xhtml"))]:
        for language, message in [("es", "Este libro tiene DRM y Dojo no puede abrirlo."),
                                  ("en", "This book has DRM and Dojo cannot open it.")]:
            rejected = client.post(f"/api/rutas/libro?formato=epub&lang={language}",
                                   headers=ORIGIN, content=epub(extra=[extra]))
            assert rejected.status_code == 422
            assert rejected.json()["detail"] == message
    assert not (tmp_path / "libros").exists()
    benign = [("META-INF/encryption.xml", encryption.format(
        algorithm="http://www.idpf.org/2008/embedding", uri="OPS/font.otf"))]
    assert libros.parse_book(epub(extra=benign), "epub").title == "Small book"


@pytest.mark.parametrize(("format", "source"), [
    ("md", "# Basics\n\n## First section\n\n**Read me.**\n\n# Next\n\n```python\n# code\n```"),
    ("html", "<h1>Basics</h1><h2>First section</h2><p>Read me.</p><h1>Next</h1><pre># code</pre>"),
    ("zip", zip_bytes([("01.md", "# Basics\n\n## First section\n\nRead me."),
                       ("02.html", "<h1>Next</h1><pre># code</pre>")])),
])
def test_md_html_zip_parse(format, source):
    book = libros.parse_book(source.encode() if isinstance(source, str) else source, format)
    assert [chapter.title for chapter in book.chapters] == ["Basics", "Next"]
    assert [section["titulo"] for section in book.chapters[0].sections] == ["First section"]
    assert "Read me." in book.chapters[0].sections[0]["texto"]
    assert "# code" in book.chapters[1].markup


def test_import_and_read_epub_on_separate_origin(client, tmp_path, monkeypatch):
    data = epub(chapter="""<h1>Numbers</h1><h2 id="drills">Exercises</h2>
      <p style="background:url(https://example.test/hidden)">Program a counter.</p>
      <script>document.body.id = 'unexpected';</script><iframe src="https://example.test/embed"></iframe>
      <img src="../img/dot.png" onerror="alert(1)" alt="Local image">
      <img src="https://example.test/remote.png"><a href="javascript:void(0)">Plain label</a>
      <a href="https://example.test/help">Reference</a>
      <form><input name="do-not-include"></form>""")

    def unexpected_call(*args, **kwargs):
        pytest.fail("Text book import must not invoke PDF tools or AI")

    monkeypatch.setattr(ejecutor, "pdf_error", unexpected_call)
    monkeypatch.setattr(ia, "completar", unexpected_call)
    assert client.post("/api/rutas/libro?formato=epub", content=data).status_code == 403
    response = client.post("/api/rutas/libro?formato=epub&lenguaje=python", headers=ORIGIN, content=data)
    assert response.is_success, response.text
    route = response.json()["id"]
    [saved] = (tmp_path / "libros").glob("*.epub")
    assert saved.read_bytes() == data
    url = f"/api/rutas/{route}"
    info = client.get(url).json()
    assert info["tiene_libro"] and info["fuente"]["formato"] == "epub"
    assert "archivo" not in info["fuente"] and info["unidades"][0]["titulo"] == "Numbers"
    assert client.get(url + "/libro").status_code == 404
    sections = client.get(url + "/unidades/1/secciones").json()
    assert sections == [{"indice": 0, "titulo": "Exercises", "pagina": None}]
    location = client.get(url + "/unidades/1/capitulo").json()
    assert location["links"] == ["https://example.test/help"]
    frame_url = location["url"]
    assert frame_url.startswith(app.RUNNER_ORIGIN)
    assert client.get(frame_url.replace(app.RUNNER_ORIGIN, app.APP_ORIGIN)).status_code == 403
    assert client.get(app.RUNNER_ORIGIN + url).status_code == 403
    frame = client.get(frame_url)
    assert frame.is_success
    assert "sandbox; default-src 'none'" in frame.headers["content-security-policy"]
    assert all(value not in frame.text for value in ("unexpected", "iframe", "onerror", "javascript:",
                                                    "background", "example.test", "<form"))
    assert '<span id="section-0"></span>' in frame.text
    img = client.get(urljoin(frame_url, "../assets/0"))
    assert img.is_success and img.headers["content-type"] == "image/png" and img.content == PNG
    saved.unlink()
    assert client.get(url).json()["tiene_libro"] is False


@pytest.mark.parametrize("real_sandbox", [
    False,
    pytest.param(True, marks=pytest.mark.skipif(not ejecutor.hay_aislamiento(),
                                                 reason="bubblewrap no puede aislar")),
])
def test_book_exercises_validate_traps_and_appear_in_map(client, tmp_path, monkeypatch, real_sandbox):
    response = client.post("/api/rutas/libro?formato=epub&lenguaje=python",
                           headers=ORIGIN, content=epub())
    route = response.json()["id"]
    url = f"/api/rutas/{route}/unidades/1/ejercicios"
    assert client.post(url, headers=ORIGIN).status_code == 502
    monkeypatch.setattr(ia, "status", lambda: {"disponible": True})
    seen = []
    double = "print(int(input()) * 2)"
    increment = "print(int(input()) + 1)"

    def complete(prompt, system, *, esquema, **_):
        if esquema == generador.EXERCISE_SCHEMA:
            assert EXERCISE_A in prompt and EXERCISE_B in prompt
            assert "A short introduction" not in prompt
            return {"ejercicios": [EXERCISE_A, EXERCISE_B, "Invented exercise."]}
        seen.append(prompt)
        is_first = EXERCISE_A in prompt
        return {
            "titulo": "Double the input" if is_first else "Add one",
            "tema": "Arithmetic", "enunciado": "Print the result.", "codigo_inicial": "",
            "lineas_bloqueadas": [],
            "pistas": ["Read a line.", "Convert it to an integer."],
            "casos": [{"entrada": ["4"], "salida_esperada": "8" if is_first else "5"}],
            "solucion": double if is_first else increment,
            "trampas": [increment, "print(int(input()))"] if is_first else [increment, double],
        }

    def outcomes(program, cases):
        assert cases[0]["entrada"] == ["4"]
        expected = double if cases[0]["salida_esperada"].strip() == "8" else increment
        yield ("ok", "") if program.strip() == expected else ("output", "Different result")

    monkeypatch.setattr(ia, "completar", complete)
    if not real_sandbox:
        monkeypatch.setattr(ejecutor, "require_isolation", lambda: None)
        monkeypatch.setattr(retos, "python_outcomes", outcomes)
    result = client.post(url, headers=ORIGIN)
    assert result.is_success and result.json() == {"found": 2, "created": 1, "failed": 1}
    assert len(seen) == 3 and "NO pasó la validación" in seen[-1]
    [challenge] = client.get(f"/api/rutas/{route}").json()["unidades"][0]["retos"]
    assert challenge["origen"] == "libro" and challenge["titulo"] == "Double the input"
    [challenge_file] = (tmp_path / "retos").glob("*.yaml")
    assert "origen: libro" in challenge_file.read_text(encoding="utf-8")
    assert client.post(url, headers=ORIGIN).json() == {"found": 2, "created": 0, "failed": 1}
