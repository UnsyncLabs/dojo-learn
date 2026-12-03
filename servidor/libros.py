# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Read local books without extracting ZIP entries or running book content."""

import io
import posixpath
import re
import stat
import struct
import time
import zipfile
import zlib
from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field
from functools import lru_cache
from html import escape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from threading import Lock
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

MAX_UPLOAD = 80 * 1024**2
MAX_TOTAL = 128 * 1024**2
MAX_ENTRY = 8 * 1024**2
MAX_MARKUP = 4 * 1024**2
MAX_ENTRIES = 2048
MAX_RATIO = 250
MAX_SECONDS = 12
MAX_EPUB_CHAPTERS = 60
EPUB_TYPE = "{http://www.idpf.org/2007/ops}type"
BOOK_MATERIAL = set(
    "titlepage title-page imprint colophon copyright-page loi lot toc landmarks frontispiece "
    "dedication acknowledgments acknowledgements index bibliography cover halftitlepage epigraph".split()
)
MATERIAL_TITLES = {
    "title page", "titlepage", "half title", "imprint", "colophon", "copyright", "copyright page",
    "uncopyright", "list of illustrations", "list of figures", "list of tables", "table of contents",
    "landmarks", "frontispiece", "dedication", "acknowledgments", "acknowledgements", "index",
    "bibliography", "cover", "epigraph", "portada", "portadilla", "créditos", "colofón", "derechos de autor",
    "página legal", "lista de ilustraciones", "lista de figuras", "lista de tablas",
    "tabla de contenido", "tabla de contenidos", "frontispicio", "dedicatoria",
    "agradecimientos", "índice", "bibliografía", "cubierta", "epígrafe",
}
PART_TITLE = re.compile(r"^(?:part|parte|volume|volumen)\s+(?:[0-9]+|[ivxlcdm]+)\b", re.IGNORECASE)
CHAPTER_TITLE = re.compile(r"^(?:chapter|cap[ií]tulo)\s+(?:[0-9]+|[ivxlcdm]+)\b", re.IGNORECASE)
BOOK_CACHE_LOCK = Lock()
FORMATS = {"epub", "md", "html", "zip"}
DOCUMENTS = {".html", ".htm", ".xhtml", ".md"}
IMAGES = {".png": ("image/png", b"\x89PNG\r\n\x1a\n"), ".jpg": ("image/jpeg", b"\xff\xd8\xff"),
          ".jpeg": ("image/jpeg", b"\xff\xd8\xff"), ".gif": ("image/gif", b"GIF8"),
          ".webp": ("image/webp", b"RIFF")}
FORBIDDEN = set("script style iframe object embed form svg math template head noscript noframes xmp textarea button select audio video".split())
HEADINGS = {f"h{level}" for level in range(1, 7)}
BLOCKS = set("p pre blockquote ul ol li dl dt dd table thead tbody tfoot tr th td caption figure figcaption hr".split()) | HEADINGS
INLINE = set("span strong em b i u s sub sup code kbd samp var mark small br img".split())
VOID = {"br", "hr", "img"}
DROPPED_VOID = {"embed", "input", "link", "meta", "base", "source", "track", "param"}
EXERCISES = re.compile(
    r"\b(exercises?|practice|review questions?|coding challenges?|activities|"
    r"actividades|ejercicios?|pr[áa]cticas?|preguntas de repaso)\b",
    re.IGNORECASE,
)


class BookError(ValueError):
    pass


def check_time(deadline: float):
    if time.monotonic() > deadline:
        raise BookError("book_timeout")


def check_directory(data: bytes):
    # Bound the central directory before zipfile allocates one object per record.
    # Multi-disk and ZIP64 containers are unnecessary within these size limits.
    start = max(0, len(data) - 65557)
    end = data.rfind(b"PK\x05\x06", start)
    if end < 0 or len(data) - end < 22:
        raise BookError("book_invalid")
    disk, cd_disk, disk_count, count, size, offset, comment = struct.unpack_from("<4H2IH", data, end + 4)
    if (disk or cd_disk or disk_count != count or end + 22 + comment != len(data)
            or offset + size != end):
        raise BookError("book_invalid")
    if count > MAX_ENTRIES or size > 2 * 1024**2:
        raise BookError("book_limits")


class Archive:
    def __init__(self, archive: zipfile.ZipFile, deadline: float):
        self.archive = archive
        self.deadline = deadline
        self.files: dict[str, zipfile.ZipInfo] = {}
        total = 0
        seen = set()
        for entry in archive.infolist():
            check_time(deadline)
            name = entry.orig_filename.rstrip("/")
            parts = name.split("/")
            if (any(part in ("", ".", "..") for part in parts)
                    or any(c in name for c in "\\:\x00") or name in seen
                    or entry.filename != entry.orig_filename
                    or stat.S_IFMT(entry.external_attr >> 16) not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise BookError("book_invalid")
            seen.add(name)
            if entry.flag_bits & 1:
                raise BookError("book_drm")
            total += entry.file_size
            if (len(seen) > MAX_ENTRIES or total > MAX_TOTAL or entry.file_size > MAX_ENTRY
                    or entry.file_size > MAX_RATIO * max(1, entry.compress_size)
                    or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                raise BookError("book_limits")
            if not entry.is_dir():
                self.files[name] = entry

    def read(self, name: str, limit: int = MAX_MARKUP) -> bytes:
        entry = self.files[name]
        if entry.file_size > limit:
            raise BookError("book_limits")
        data = bytearray()
        with self.archive.open(entry) as source:
            while chunk := source.read(65536):
                check_time(self.deadline)
                data.extend(chunk)
                if len(data) > limit:
                    raise BookError("book_limits")
        return bytes(data)


def reference(source: str, href: str) -> tuple[str, str] | None:
    url = urlsplit(href)
    path = unquote(url.path)
    if (url.scheme or url.netloc or path.startswith("/") or any(c in path for c in "\\:\x00")):
        return None
    target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
    if target == ".." or target.startswith("../"):
        return None
    return target, unquote(url.fragment)


def external_url(href: str) -> str | None:
    if not href.startswith(("http://", "https://")) or any(ord(c) < 33 or c == "\\" for c in href):
        return None
    try:
        url = urlsplit(href)
        if url.hostname and url.username is None and url.password is None:
            return href
    except ValueError:
        pass
    return None


def xml(archive: Archive, name: str):
    raw = archive.read(name).decode("utf-8-sig")
    if "<!ENTITY" in raw:
        raise BookError("book_invalid")
    # ElementTree never fetches external DTDs. Reject custom entities as well.
    return ET.fromstring(raw)


def label(node) -> str:
    return " ".join("".join(node.itertext()).split())[:200]


def book_types(*values: str) -> set[str]:
    return {word.lower().removeprefix("doc-") for value in values for word in value.split()}


def node_types(node) -> set[str]:
    return book_types(node.get(EPUB_TYPE, ""), node.get("role", ""))


@dataclass
class Contents:
    ref: tuple[str, str] | None
    title: str
    types: set[str]
    children: list["Contents"]

    @property
    def is_material(self) -> bool:
        return bool(self.types & BOOK_MATERIAL or self.title.casefold() in MATERIAL_TITLES)


def nav_contents(listing, source, deadline, depth=0):
    check_time(deadline)
    if depth >= 64:
        raise BookError("book_limits")
    entries = []
    for item in listing.findall("{*}li"):
        check_time(deadline)
        link = item.find("{*}a")
        heading = link if link is not None else item.find("{*}span")
        children = item.find("{*}ol")
        entries.append(Contents(
            reference(source, link.get("href", "")) if link is not None else None,
            label(heading) if heading is not None else "",
            node_types(item) | (node_types(heading) if heading is not None else set()),
            nav_contents(children, source, deadline, depth + 1) if children is not None else [],
        ))
    return entries


def ncx_contents(parent, source, deadline, depth=0):
    check_time(deadline)
    if depth >= 64:
        raise BookError("book_limits")
    entries = []
    for item in parent.findall("{*}navPoint"):
        check_time(deadline)
        link = item.find("{*}content")
        heading = item.find("./{*}navLabel/{*}text")
        entries.append(Contents(
            reference(source, link.get("src", "")) if link is not None else None,
            label(heading) if heading is not None else "",
            node_types(item),
            ncx_contents(item, source, deadline, depth + 1),
        ))
    return entries


def walk_contents(entries):
    for entry in entries:
        yield entry
        yield from walk_contents(entry.children)


def epub_index(archive: Archive):
    if "META-INF/rights.xml" in archive.files:
        raise BookError("book_drm")
    if "META-INF/encryption.xml" in archive.files:
        encryption = xml(archive, "META-INF/encryption.xml")
        algorithms = {"http://www.idpf.org/2008/embedding", "http://ns.adobe.com/pdf/enc#RC"}
        font_types = {".otf", ".ttf", ".woff", ".woff2"}
        for item in encryption.findall(".//{*}EncryptedData"):
            method = item.find("{*}EncryptionMethod")
            refs = item.findall(".//{*}CipherReference")
            if (method is None or method.get("Algorithm") not in algorithms or not refs
                    or any(PurePosixPath(unquote(ref.get("URI", ""))).suffix.lower()
                           not in font_types for ref in refs)):
                raise BookError("book_drm")
    container = xml(archive, "META-INF/container.xml")
    opf = container.find(".//{*}rootfile").attrib["full-path"]
    package = xml(archive, opf)
    title = next((label(item) for item in package.findall("./{*}metadata/{*}title")), "")
    manifest = {item.attrib["id"]: (reference(opf, item.attrib["href"]), item)
                for item in package.findall("./{*}manifest/{*}item")}
    spine = package.find("{*}spine")
    paths = list(dict.fromkeys(
        manifest[entry.attrib["idref"]][0][0] for entry in spine.findall("{*}itemref")
        if entry.get("linear") != "no"
    ))
    nav = next((ref[0] for ref, item in manifest.values()
                if ref and "nav" in item.get("properties", "").split()), None)
    toc = []
    material = [reference(opf, item.get("href", ""))
                for item in package.findall("./{*}guide/{*}reference")
                if item.get("type", "").lower().removeprefix("other.") in BOOK_MATERIAL]
    if nav:
        root = xml(archive, nav)
        for node in root.findall(".//{*}nav"):
            listing = node.find("{*}ol")
            if listing is None:
                continue
            types = node_types(node)
            if "toc" in types and not toc:
                toc = nav_contents(listing, nav, archive.deadline)
            elif "landmarks" in types:
                landmarks = nav_contents(listing, nav, archive.deadline)
                material.extend(entry.ref for entry in walk_contents(landmarks) if entry.is_material)
    if not toc:
        ncx = manifest.get(spine.get("toc"), (None, None))[0]
        if ncx:
            nav_map = xml(archive, ncx[0]).find("{*}navMap")
            if nav_map is not None:
                toc = ncx_contents(nav_map, ncx[0], archive.deadline)
    return title, paths, toc, material


def markdown(source: str, deadline: float) -> str:
    """Render headings, lists, fenced code and basic inline Markdown."""
    def inline(value):
        pattern = r"`([^`]+)`|(!?)\[([^\]\n]+)\]\(([^\s)]+)\)|\*\*([^*]+)\*\*|\*([^*]+)\*"
        output, start = [], 0
        if len(value) > 16384:
            raise BookError("book_limits")
        for match in re.finditer(pattern, value):
            check_time(deadline)
            output.append(escape(value[start:match.start()]))
            code, image, label_text, url, strong, emphasis = match.groups()
            if code is not None:
                output.append(f"<code>{escape(code)}</code>")
            elif url is not None:
                alt, href = escape(label_text), escape(url, quote=True)
                output.append(f'<img src="{href}" alt="{alt}">' if image else f'<a href="{href}">{alt}</a>')
            elif strong is not None:
                output.append(f"<strong>{escape(strong)}</strong>")
            else:
                output.append(f"<em>{escape(emphasis)}</em>")
            start = match.end()
        return "".join(output) + escape(value[start:])

    output, paragraph = [], []
    current_list = fence = ""
    for line in io.StringIO(source):
        check_time(deadline)
        line = line.rstrip("\r\n")
        if len(line) > 16384:
            raise BookError("book_limits")
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
                output.append("</code></pre>")
            else:
                output.append(escape(line) + "\n")
            continue
        heading = re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
        item = re.match(r"^ {0,3}([-*+]|\d+[.)])\s+(.+)$", line)
        if not (marker or heading or item) and line.strip():
            if current_list:
                output.append(f"</{current_list}>")
                current_list = ""
            paragraph.append(line.strip())
            continue
        if paragraph:
            output.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()
        tag = ("ol" if item[1][0].isdigit() else "ul") if item else ""
        if tag != current_list:
            if current_list:
                output.append(f"</{current_list}>")
            if tag:
                output.append(f"<{tag}>")
            current_list = tag
        if item:
            output.append(f"<li>{inline(item[2])}</li>")
        elif heading:
            level = len(heading[1])
            output.append(f"<h{level}>{inline(heading[2])}</h{level}>")
        elif marker:
            fence = marker[1]
            output.append("<pre><code>")
    if paragraph:
        output.append("<p>" + inline(" ".join(paragraph)) + "</p>")
    if current_list:
        output.append(f"</{current_list}>")
    if fence:
        output.append("</code></pre>")
    return "\n".join(output)


@dataclass
class Token:
    markup: str = ""
    text: str = ""
    heading: str = ""
    level: int = 0
    link: str = ""


class Sanitizer(HTMLParser):
    def __init__(self, name, assets, deadline):
        super().__init__()
        self.name = name
        self.assets = assets
        self.deadline = deadline
        self.tokens: list[Token] = []
        self.anchors: dict[str, int] = {}
        self.material: list[tuple[int, int]] = []
        self.divisions: dict[int, set[str]] = {}
        self.material_start = 0
        self.material_tag = ""
        self.material_depth = 0
        self.blocked = []
        self.stack = []
        self.heading: Token | None = None

    def handle_starttag(self, tag, attrs):
        check_time(self.deadline)
        if tag in DROPPED_VOID:
            return
        if tag in FORBIDDEN:
            self.blocked.append(tag)
            if len(self.blocked) > 128:
                raise BookError("book_limits")
        if self.blocked:
            return
        values = dict(attrs)
        types = book_types(values.get("epub:type") or "", values.get("role") or "")
        if tag == self.material_tag:
            self.material_depth += 1
        elif not self.material_tag and types & BOOK_MATERIAL and tag not in VOID:
            self.material_start = len(self.tokens)
            self.material_tag = tag
            self.material_depth = 1
        if divisions := types & {"part", "volume", "chapter"}:
            self.divisions.setdefault(len(self.tokens), set()).update(divisions)
        if anchor := values.get("id") or values.get("name"):
            self.anchors.setdefault(anchor, len(self.tokens))
        if tag == "a":
            url = external_url(values.get("href") or "")
            if url:
                self.tokens.append(Token(link=url))
            return
        if tag == "img":
            try:
                ref = reference(self.name, values.get("src") or "")
            except ValueError:
                return
            if ref and ref[0] in self.assets:
                alt = escape(values.get("alt") or "", quote=True)
                self.tokens.append(Token(f'<img src="../assets/{self.assets[ref[0]]}" alt="{alt}">'))
            return
        if tag in HEADINGS and self.heading is not None:
            self.handle_endtag(f"h{self.heading.level}")
        if tag in ("li", "p", "dt", "dd") and self.stack and self.stack[-1] == tag:
            self.handle_endtag(tag)
        if tag not in BLOCKS | INLINE:
            return
        token = Token(f"<{tag}>", "\n" if tag in BLOCKS or tag == "br" else "")
        self.tokens.append(token)
        if tag in HEADINGS:
            token.level = int(tag[1])
            self.heading = token
        if tag not in VOID:
            self.stack.append(tag)
            if len(self.stack) > 128:
                raise BookError("book_limits")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        check_time(self.deadline)
        if self.blocked:
            if tag == self.blocked[-1]:
                self.blocked.pop()
            return
        if tag in self.stack:
            while self.stack:
                closed = self.stack.pop()
                self.tokens.append(Token(f"</{closed}>", "\n" if closed in BLOCKS else ""))
                if closed in HEADINGS:
                    self.heading = None
                if closed == tag:
                    break
        if tag == self.material_tag:
            self.material_depth -= 1
            if not self.material_depth:
                self.end_material()

    def end_material(self):
        self.material.append((self.material_start, len(self.tokens)))
        self.material_tag = ""

    def handle_data(self, data):
        check_time(self.deadline)
        if not self.blocked:
            self.tokens.append(Token(escape(data), data))
            if self.heading and len(self.heading.heading) < 200:
                self.heading.heading = (self.heading.heading + data)[:200]

    def finish(self):
        self.close()
        self.blocked.clear()
        while self.stack:
            self.handle_endtag(self.stack[-1])
        if self.material_tag:
            self.end_material()


@dataclass
class Chapter:
    title: str
    markup: str
    sections: list[dict]
    links: list[str] = field(default_factory=list)


@dataclass
class Book:
    title: str
    chapters: list[Chapter]
    assets: list[str]


def make_chapter(title: str, tokens: list[Token], start: int, subtitles: dict, deadline: float) -> Chapter:
    markup, sections, text = [], [], []
    for index, token in enumerate(tokens, start):
        check_time(deadline)
        heading = subtitles.get(index) or (" ".join(token.heading.split()) if token.level >= 2 else "")
        if heading and (heading != title or EXERCISES.search(heading)):
            if sections:
                sections[-1]["texto"] = "".join(text).strip()
            text.clear()
            markup.append(f'<span id="section-{len(sections)}"></span>')
            sections.append({"titulo": heading, "pagina": None, "texto": "", "_level": token.level or 2})
        if sections:
            text.append(token.text)
        markup.append(token.markup)
    if sections:
        sections[-1]["texto"] = "".join(text).strip()
    return Chapter(title, "".join(markup), sections, list(dict.fromkeys(t.link for t in tokens if t.link)))


def readable(token: Token) -> bool:
    return bool(token.text.strip() or token.markup.startswith("<img "))


def opening_heading(tokens, start, end):
    """Find a heading immediately following the target, before its prose."""
    for position in range(start, min(start + 8, end)):
        token = tokens[position]
        if token.level:
            return position
        if readable(token):
            break
    return start


def epub_layout(tokens, docs, starts, toc, material, deadline):
    entries = list(walk_contents(toc))
    ends = {name: starts[name] + len(doc.tokens) for name, doc in docs.items()}

    def position(ref):
        if ref is None or ref[0] not in docs:
            return None
        name, anchor = ref
        local = docs[name].anchors.get(anchor) if anchor else 0
        if local is not None and starts[name] + local < ends[name]:
            return starts[name] + local
        return None

    targets = {entry.ref: position(entry.ref) for entry in entries}
    points = sorted({pos for pos in targets.values() if pos is not None})
    ranges = [(starts[name] + start, starts[name] + end)
              for name, doc in docs.items() for start, end in doc.material if start < end]
    for ref in [*material, *(entry.ref for entry in entries if entry.is_material)]:
        check_time(deadline)
        start = position(ref)
        if start is None:
            continue
        end = ends[ref[0]]
        following = bisect_right(points, start)
        if following < len(points):
            end = min(end, points[following])
        ranges.append((start, end))

    # Merge overlaps before blanking tokens, so repeated TOC and landmark targets
    # cannot multiply the amount of work. Keep offsets for chapter and section anchors.
    excluded = []
    for start, end in sorted(ranges):
        if excluded and start <= excluded[-1][1]:
            excluded[-1][1] = max(end, excluded[-1][1])
        else:
            excluded.append([start, end])
    content = [i for i, token in enumerate(tokens) if readable(token)]
    if sum(bisect_left(content, end) - bisect_left(content, start)
           for start, end in excluded) == len(content):
        excluded.clear()
    for start, end in excluded:
        tokens[start:end] = [Token()] * (end - start)
    excluded_starts = [start for start, _ in excluded]
    content = [i for i, token in enumerate(tokens) if readable(token)]

    def usable(entry):
        start = targets[entry.ref]
        if start is None:
            return False
        span = bisect_right(excluded_starts, start) - 1
        if span >= 0 and start < excluded[span][1]:
            return False
        return bisect_left(content, start) < bisect_left(content, ends[entry.ref[0]])

    def chapter_like(child, parent):
        name = child.ref[0]
        parent_name = parent.ref[0]
        if name != parent_name:
            return True
        start = targets[child.ref]
        heading = opening_heading(tokens, start, ends[name])
        parent_start = targets[parent.ref] - starts[parent_name]
        parent_types = parent.types | docs[parent_name].divisions.get(parent_start, set())
        child_types = child.types | docs[name].divisions.get(start - starts[name], set())
        return bool(parent_types & {"part", "volume"} or PART_TITLE.match(parent.title)
                    or "chapter" in child_types or CHAPTER_TITLE.match(child.title)
                    or tokens[heading].level == 1)

    def chapters(entries):
        for entry in entries:
            check_time(deadline)
            children = list(chapters(entry.children))
            # TOC nesting can mean either parts or sections. A fragment in the
            # same document normally denotes a section, unless marked as a chapter.
            if not usable(entry):
                yield from children
            else:
                candidates = [child for child in children if chapter_like(child, entry)]
                if candidates:
                    yield from candidates
                else:
                    yield entry

    boundaries, subtitles = {}, {}
    for entry in chapters(toc):
        boundaries.setdefault(targets[entry.ref], entry.title)
        for child in entry.children:
            if usable(child):
                start = targets[child.ref]
                index = opening_heading(tokens, start, ends[child.ref[0]])
                subtitles.setdefault(index, child.title)
    return boundaries, subtitles


def assemble(title, paths, docs, assets, deadline, epub=None):
    all_tokens, starts = [], {}
    for name in paths:
        starts[name] = len(all_tokens)
        all_tokens.extend(docs[name].tokens)

    if not any(map(readable, all_tokens)):
        raise BookError("book_invalid")

    boundaries, subtitles = epub_layout(all_tokens, docs, starts, *epub, deadline) if epub else ({}, {})
    if not boundaries:
        for name, end in zip(paths, [starts[name] for name in paths[1:]] + [len(all_tokens)]):
            start = starts[name]
            tokens = all_tokens[start:end]
            if not any(map(readable, tokens)):
                continue
            chapters = [(starts[name] + i, " ".join(token.heading.split()))
                        for i, token in enumerate(tokens)
                        if token.level == 1 and token.heading.strip()]
            if chapters:
                # Include the preface text of each standalone document with its first heading.
                chapters[0] = (start, chapters[0][1])
            boundaries.update(chapters or [(start, PurePosixPath(name).stem)])
    points = sorted(boundaries)
    if epub:
        points = [start for start, end in zip(points, points[1:] + [len(all_tokens)])
                  if any(map(readable, all_tokens[start:end]))]
        # Keep later text readable even when the map reaches its EPUB unit limit.
        for start in points[MAX_EPUB_CHAPTERS:]:
            subtitles.setdefault(opening_heading(all_tokens, start, len(all_tokens)), boundaries[start])
        points = points[:MAX_EPUB_CHAPTERS]
    if not points or len(points) > 250:
        raise BookError("book_invalid")
    chapters = [make_chapter(boundaries[start] or f"{i + 1}", all_tokens[start:end], start, subtitles, deadline)
                for i, (start, end) in enumerate(zip(points, points[1:] + [len(all_tokens)]))]
    return Book(title or chapters[0].title, chapters, assets)


def parse_book(data: bytes, fmt: str) -> Book:
    deadline = time.monotonic() + MAX_SECONDS
    if len(data) > MAX_UPLOAD:
        raise BookError("book_limits")
    if fmt not in FORMATS:
        raise BookError("book_format")

    def parse_documents(paths, read, assets):
        docs = {}
        budget = total_tokens = 0
        for name in paths:
            check_time(deadline)
            source = read(name).decode("utf-8-sig")
            budget += len(source)
            if budget > 16 * 1024**2:
                raise BookError("book_limits")
            if PurePosixPath(name).suffix.lower() == ".md":
                source = markdown(source, deadline)
            parser = Sanitizer(name, assets, deadline)
            # Chunk input so the parser does not make large temporary copies for normal markup.
            for offset in range(0, len(source), 65536):
                check_time(deadline)
                parser.feed(source[offset:offset + 65536])
                if len(parser.tokens) > 150000 or len(parser.rawdata) > 128 * 1024:
                    raise BookError("book_limits")
            parser.finish()
            total_tokens += len(parser.tokens)
            if total_tokens > 300000:
                raise BookError("book_limits")
            docs[name] = parser
        return docs

    try:
        if fmt in ("md", "html"):
            if len(data) > MAX_MARKUP:
                raise BookError("book_limits")
            name = f"book.{fmt}"
            docs = parse_documents([name], lambda _: data, {})
            return assemble("", [name], docs, [], deadline)
        check_directory(data)
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            archive = Archive(zf, deadline)
            title, paths, toc, material = epub_index(archive) if fmt == "epub" else ("", sorted(
                name for name in archive.files if PurePosixPath(name).suffix.lower() in DOCUMENTS
                and not name.startswith("__MACOSX/")), [], [])
            assets = sorted(name for name in archive.files if PurePosixPath(name).suffix.lower() in IMAGES)
            indexes = {name: i for i, name in enumerate(assets)}
            docs = parse_documents(paths, archive.read, indexes)
            return assemble(title, paths, docs, assets, deadline, (toc, material) if fmt == "epub" else None)
    except BookError:
        raise
    except (ValueError, TypeError, AttributeError, KeyError, ET.ParseError, zipfile.BadZipFile,
            OSError, EOFError, zlib.error, NotImplementedError) as exc:
        raise BookError("book_invalid") from exc


@lru_cache(maxsize=2)
def load_book(path: Path, size: int, modified: int) -> Book:
    with path.open("rb") as source:
        return parse_book(source.read(MAX_UPLOAD + 1), path.suffix[1:])


def open_book(path: Path) -> Book:
    info = path.stat()
    with BOOK_CACHE_LOCK:
        return load_book(path, info.st_size, info.st_mtime_ns)


def _image(path: Path, name: str) -> tuple[bytes, str]:
    deadline = time.monotonic() + MAX_SECONDS
    with zipfile.ZipFile(path) as zf:
        # open_book has already validated the complete directory.
        entry = zf.getinfo(name)
        if (entry.file_size > MAX_ENTRY or entry.file_size > MAX_RATIO * max(1, entry.compress_size)
                or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
            raise BookError("book_limits")
        buffer = bytearray()
        with zf.open(entry) as source:
            while chunk := source.read(65536):
                check_time(deadline)
                buffer.extend(chunk)
                if len(buffer) > MAX_ENTRY:
                    raise BookError("book_limits")
        content = bytes(buffer)
    media_type, signature = IMAGES[PurePosixPath(name).suffix.lower()]
    if not content.startswith(signature) or media_type == "image/webp" and content[8:12] != b"WEBP":
        raise BookError("book_invalid")
    return content, media_type


def image(path: Path, name: str) -> tuple[bytes, str]:
    try:
        return _image(path, name)
    except (zipfile.BadZipFile, zlib.error, NotImplementedError, RuntimeError) as exc:
        raise BookError("book_invalid") from exc
