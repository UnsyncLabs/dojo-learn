# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import base64
import io
import zipfile
from dataclasses import dataclass
from html import escape

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a3ZkAAAAASUVORK5CYII=")
EXERCISE_A = "Write a program that doubles the input."
EXERCISE_B = "Write a program that adds one to the input."


def zip_bytes(entries):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries:
            method = zipfile.ZIP_STORED if name == "mimetype" else zipfile.ZIP_DEFLATED
            archive.writestr(name, data, compress_type=method)
    return buffer.getvalue()


def epub(version=3, extra=(), chapter=None):
    documents = [
        ("mimetype", "application/epub+zip"),
        ("META-INF/container.xml", '<container><rootfiles><rootfile full-path="OPS/book.opf"/></rootfiles></container>'),
        ("OPS/start.xhtml", chapter or f"""<html><head><title>Hidden</title></head><body>
            <h1>Numbers</h1><p>A short introduction to numbers.</p>
            <div id="drills"><h2>Exercises</h2><ol><li>{EXERCISE_A}</li><li>{EXERCISE_B}</li></ol>
            <img src="../img/dot.png" alt="One dot">
            <a href="https://example.test/numbers">Further reading</a></div></body></html>"""),
        ("OPS/end.xhtml", "<html><body><h1>Strings</h1><h2>Joining</h2><p>Join words.</p></body></html>"),
        ("img/dot.png", PNG),
    ]
    if version == 3:
        toc = '<item id="toc" href="nav.xhtml" properties="nav"/>'
        documents.append(("OPS/nav.xhtml", """<html xmlns:epub="http://www.idpf.org/2007/ops">
            <body><nav epub:type="toc"><ol><li><a href="end.xhtml">Strings</a></li>
            <li><a href="start.xhtml">Numbers</a><ol><li><a href="start.xhtml#drills">Exercises</a></li></ol></li>
            </ol></nav></body></html>"""))
    else:
        toc = '<item id="toc" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
        documents.append(("OPS/toc.ncx", """<ncx><navMap>
            <navPoint><navLabel><text>Strings</text></navLabel><content src="end.xhtml"/></navPoint>
            <navPoint><navLabel><text>Numbers</text></navLabel><content src="start.xhtml"/>
              <navPoint><navLabel><text>Exercises</text></navLabel><content src="start.xhtml#drills"/></navPoint>
            </navPoint></navMap></ncx>"""))
    documents.append(("OPS/book.opf", f'<package><metadata><title>Small book</title></metadata>'
                      f'<manifest>{toc}<item id="end" href="end.xhtml"/><item id="start" href="start.xhtml"/>'
                      '</manifest><spine toc="toc"><itemref idref="start"/><itemref idref="end"/></spine></package>'))
    return zip_bytes([*documents, *extra])


@dataclass
class Entry:
    title: str
    href: str = ""
    children: tuple["Entry", ...] = ()
    attrs: str = ""


def indexed_epub(version, documents, entries, *, guide="", landmarks=()):
    def nav(items):
        links = []
        for item in items:
            title = escape(item.title)
            label = f'<a href="{item.href}">{title}</a>' if item.href else f"<span>{title}</span>"
            children = nav(item.children) if item.children else ""
            links.append(f"<li {item.attrs}>{label}{children}</li>")
        return "<ol>" + "".join(links) + "</ol>"

    def ncx(items):
        points = []
        for item in items:
            link = f'<content src="{item.href}"/>' if item.href else ""
            points.append(f'<navPoint {item.attrs}><navLabel><text>{escape(item.title)}</text></navLabel>'
                          f'{link}{ncx(item.children)}</navPoint>')
        return "".join(points)

    if version == 3:
        index_path = "nav.xhtml"
        index_attrs = 'properties="nav"'
        index = ('<html xmlns:epub="http://www.idpf.org/2007/ops"><body>'
                 f'<nav role="doc-toc">{nav(entries)}</nav>'
                 f'<nav epub:type="landmarks">{nav(landmarks)}</nav></body></html>')
    else:
        index_path = "toc.ncx"
        index_attrs = 'media-type="application/x-dtbncx+xml"'
        index = f"<ncx><navMap>{ncx(entries)}</navMap></ncx>"
    manifest = [f'<item id="toc" href="{index_path}" {index_attrs}/>']
    spine = []
    for i, name in enumerate(documents):
        manifest.append(f'<item id="doc{i}" href="{name}" media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="doc{i}"/>')
    package = (f'<package version="{version}.0"><metadata><title>Test book</title></metadata>'
               f'<manifest>{"".join(manifest)}</manifest><spine toc="toc">{"".join(spine)}</spine>'
               f'<guide>{guide}</guide></package>')
    return zip_bytes([
        ("mimetype", "application/epub+zip"),
        ("META-INF/container.xml", '<container><rootfiles><rootfile full-path="OPS/book.opf"/></rootfiles></container>'),
        ("OPS/book.opf", package),
        (f"OPS/{index_path}", index),
        *((f"OPS/{name}", markup) for name, markup in documents.items()),
    ])
