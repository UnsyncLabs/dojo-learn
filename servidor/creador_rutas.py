# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Crear rutas de aprendizaje: desde un libro en PDF o con la IA.

Desde un libro:
1. El navegador extrae los marcadores y el texto de cada página con PDF.js.
2. De cada capítulo se saca un resumen corto: el primer párrafo y los títulos
   de sección (líneas cortas que parecen títulos). Así el proveedor no tiene que leer
   600 páginas: lee unas 2000 letras por capítulo.
3. El proveedor convierte eso en unidades con temas y proyectos de práctica.

Con IA: se le da al proveedor el tema, el nivel y el objetivo, y propone las
unidades.

Si el PDF no tiene marcadores, se le pasan al proveedor las primeras páginas (el
índice) y se arma la ruta sólo con eso.
"""

import re
import unicodedata
from pathlib import Path

from servidor import ia, i18n, lenguajes, libros, pdf_reader, perfil
from servidor import rutas as modulo_rutas
from servidor.paths import data_dir

TIMEOUT_S = 300
MAX_CARACTERES_CAPITULO = 2500

ESQUEMA_RUTA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["titulo", "descripcion", "unidades"],
    "properties": {
        "titulo": {"type": "string", "maxLength": 100},
        "descripcion": {"type": "string", "maxLength": 600},
        "unidades": {
            "type": "array", "minItems": 1, "maxItems": 60,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["numero", "titulo", "parte", "resumen", "temas", "practica"],
                "properties": {
                    "numero": {"type": "integer"},
                    "titulo": {"type": "string"},
                    "parte": {"type": "string"},
                    "resumen": {"type": "string"},
                    "temas": {"type": "array", "items": {"type": "string"}},
                    "practica": {"type": "array", "items": {"type": "string"}},
                },
            },
        },
    },
}

PROMPT_LIBRO = """Conviertes el índice y los títulos de sección de un libro en una ruta de \
aprendizaje. Conserva los nombres de funciones, métodos y el título original de cada capítulo. Devuelves SOLO el objeto JSON pedido.

Reglas:
- Una unidad por capítulo, con el MISMO número y orden que en el libro. No incluyas prólogo, \
agradecimientos, introducción ni índice. Los apéndices sólo si enseñan algo práctico.
- `titulo`: el título original del capítulo, tal cual.
- `parte`: la parte del libro a la que pertenece, traducida (o "" si no hay partes).
- `resumen`: 1 o 2 frases sobre qué se aprende.
- `temas`: 5 a 15 conceptos concretos y practicables, en el orden del capítulo (por ejemplo \
"índices negativos", "método remove()", "slices"). Sácalos de los títulos de sección; no inventes \
temas que el capítulo no trata.
- `practica`: los nombres de los programas de práctica o proyectos del capítulo, si aparecen \
(por ejemplo "Registro de riego", "Turnos de biblioteca"); si no, [].
- `descripcion` de la ruta: 1 o 2 frases."""

PROMPT_IA = """Diseñas rutas de aprendizaje para una persona que aprende sola, con práctica. \
Devuelves SOLO el objeto JSON pedido.

Reglas:
- Entre 6 y 20 unidades, de lo básico a lo avanzado, cada una construida sobre las anteriores.
- `titulo`: corto y claro. `parte`: agrupa unidades en 2 a 4 bloques ("Fundamentos"...).
- `resumen`: 1 o 2 frases con lo que podrá hacer al terminar la unidad.
- `temas`: 4 a 12 conceptos concretos y practicables, en orden.
- `practica`: 1 a 3 proyectos pequeños de la unidad (nombres cortos), relacionados con los \
intereses de la persona si los da.
- Numera las unidades desde 1."""


# ---------- Leer el libro ----------

def marcadores(extraction: pdf_reader.Extraction) -> list[tuple[str, int]]:
    """Lista de (título, página) del primer nivel de marcadores del PDF."""
    return [(re.sub(r"\s+", " ", item.title).strip(), item.page)
            for item in extraction.outline if item.depth == 0]


def paginas_totales(extraction: pdf_reader.Extraction) -> int:
    return extraction.pages


def texto(extraction: pdf_reader.Extraction, desde: int, hasta: int) -> str:
    return "\f".join(extraction.text.split("\f")[desde - 1:hasta])


def titulos_de_seccion(texto_capitulo: str) -> list[str]:
    """Líneas que parecen títulos: cortas, tras una línea vacía, sin punto final ni código."""
    lineas = [l.strip() for l in texto_capitulo.split("\n")]
    vistos = []
    for i, t in enumerate(lineas):
        siguiente = lineas[i + 1] if i + 1 < len(lineas) else ""
        if (i and lineas[i - 1] == "" and 3 < len(t) < 60 and t[0].isupper()
                and not siguiente[:1].islower()      # si sigue en minúscula, es una frase partida
                and not t.endswith((".", ",", ":", ";", "?"))
                and not re.match(r"(>>>|Figure|Table|Listing|Chapter|\d)", t)
                and not re.search(r"[=\[\]{}()#'\"©]", t) and t != t.upper()
                and t not in vistos):
            vistos.append(t)
    return vistos


def secciones(extraction: pdf_reader.Extraction, desde: int, hasta: int, titulo_unidad: str = "") -> list[dict]:
    """Secciones de un capítulo con su página y su texto: [{titulo, pagina, texto}].

    La extracción separa las páginas con un salto de página (\\f), así se sabe en qué
    página empieza cada título. Se quitan los encabezados que se repiten en
    cada página (el título del capítulo) y las líneas de copyright.
    """
    if desde > extraction.pages:
        return []
    paginas = texto(extraction, desde, hasta).split("\f")
    cuenta: dict[str, int] = {}
    por_pagina = []
    for i, pagina in enumerate(paginas):
        # La línea vacía del principio deja ver un título que esté arriba del todo de la página.
        limpio = "\n" + "\n".join(l for l in pagina.split("\n") if "©" not in l).lstrip("\n")
        titulos = titulos_de_seccion(limpio)
        por_pagina.append((desde + i, limpio, titulos))
        for t in titulos:
            cuenta[t] = cuenta.get(t, 0) + 1
    repetidos = {t for t, n in cuenta.items() if n >= 3} | {titulo_unidad}

    resultado: list[dict] = []
    for numero, limpio, titulos in por_pagina:
        lineas = limpio.split("\n")
        actual = resultado[-1] if resultado else None
        for linea in lineas:
            t = linea.strip()
            if t in titulos and t not in repetidos:
                actual = {"titulo": t, "pagina": numero, "texto": ""}
                resultado.append(actual)
            elif actual is not None:
                actual["texto"] += linea + "\n"
    for sec in resultado:
        sec["texto"] = re.sub(r"\n{3,}", "\n\n", sec["texto"]).strip()[:6000]
    return resultado


def resumen_capitulo(texto_capitulo: str) -> str:
    """Primer párrafo y títulos de sección, recortado a MAX_CARACTERES_CAPITULO."""
    limpio = "\n".join(l for l in texto_capitulo.split("\n") if "©" not in l)
    parrafos = [p.strip().replace("\n", " ") for p in limpio.split("\n\n") if len(p.strip()) > 200]
    inicio = parrafos[0][:600] if parrafos else ""
    secciones = " | ".join(titulos_de_seccion(limpio))
    return f"Inicio: {inicio}\nSecciones: {secciones}"[:MAX_CARACTERES_CAPITULO]


def digerir_libro(extraction: pdf_reader.Extraction) -> str:
    """Texto corto que describe el libro, para dárselo al proveedor."""
    marcas = marcadores(extraction)
    total = paginas_totales(extraction)
    if len(marcas) < 3:   # sin marcadores: el índice de las primeras páginas
        return "El PDF no tiene marcadores. Primeras páginas (índice):\n" + texto(extraction, 1, min(30, total))[:30000]
    partes = []
    for i, (titulo, pagina) in enumerate(marcas):
        fin = marcas[i + 1][1] - 1 if i + 1 < len(marcas) else total
        if fin < pagina:
            continue
        cuerpo = texto(extraction, pagina, min(fin, pagina + 60))
        partes.append(f"### {titulo} (páginas {pagina}-{fin})\n{resumen_capitulo(cuerpo)}")
    return "\n\n".join(partes)


# ---------- Crear la ruta ----------

def _completar(datos: dict, ruta_id: str, lenguaje: str | None, fuente: dict) -> dict:
    ruta = {
        "id": ruta_id,
        "titulo": datos["titulo"].strip(),
        "lenguaje": lenguaje,
        "fuente": fuente,
        "descripcion": datos["descripcion"].strip(),
        "unidades": datos["unidades"],
    }
    return modulo_rutas.normalizar_ruta(ruta, "ruta generada")


def poner_paginas(unidades: list[dict], marcas: list[tuple[str, int]], texto_pdf: str = ""):
    """Find chapter starts in the bookmarks, then in the extracted page text."""
    def simple(t):
        folded = unicodedata.normalize("NFKD", t.casefold())
        return " ".join(re.findall(r"[^\W_]+", "".join(
            c for c in folded if not unicodedata.combining(c)
        )))

    normalized_marks = [(simple(mark), page) for mark, page in marcas]
    missing = {}
    for u in unidades:
        titulo = simple(u["titulo"])
        if not titulo:
            continue
        for mark, pagina in normalized_marks:
            if (mark == titulo or mark.endswith(" " + titulo)
                    or re.search(rf"\b{u['numero']}\b", mark) and f" {titulo} " in f" {mark} "):
                u["pagina"] = pagina
                break
        else:
            if not u.get("pagina"):
                missing.setdefault(titulo, []).append(u)

    # Prefer an entire heading to a page that merely starts with the same words.
    page_starts = {}
    for page, content in enumerate(texto_pdf.split("\f"), 1):
        if not missing:
            break
        lines = [simple(line) for line in content.splitlines()]
        for title in missing.keys() & set(lines):
            for unit in missing.pop(title):
                unit["pagina"] = page
        start = " ".join(line for line in lines if line)
        for title in missing:
            if start == title or start.startswith(title + " "):
                page_starts.setdefault(title, page)
    for title, units in missing.items():
        if title in page_starts:
            for unit in units:
                unit["pagina"] = page_starts[title]


def desde_libro(pdf: Path, extraction: pdf_reader.Extraction, lenguaje: str | None, existentes, titulo_libro: str = "",
                ruta_id: str | None = None, idioma: str = "es") -> dict:
    """Lee el PDF, pide al proveedor las unidades y guarda la ruta. Devuelve la ruta."""
    if lenguaje and lenguaje not in lenguajes.LENGUAJES:
        raise ValueError(f"lenguaje desconocido {lenguaje!r}")
    resumen = digerir_libro(extraction)
    prompt = (f"Libro: {titulo_libro or pdf.stem}\nLenguaje de programación: "
              f"{lenguajes.info(lenguaje)['nombre'] if lenguaje else 'ninguno'}\n\n{resumen}")
    prompt += "\n" + perfil.practice_context(perfil.load_profile())
    datos = ia.completar(prompt, PROMPT_LIBRO,
                        esquema=ESQUEMA_RUTA, nivel="listo", idioma=idioma, timeout_s=TIMEOUT_S)
    poner_paginas(datos["unidades"], marcadores(extraction), extraction.text)
    ruta_id = ruta_id or modulo_rutas.id_libre(datos["titulo"], existentes)
    ruta = _completar(datos, ruta_id, lenguaje,
                      {"tipo": "libro", "titulo": titulo_libro or datos["titulo"],
                       "archivo": _relativo(pdf)})
    modulo_rutas.guardar_ruta(ruta)
    return ruta


def from_text_book(path: Path, book: libros.Book, language: str | None, existing, title: str) -> dict:
    """Build and save a route from the book index, without AI."""
    title = title or book.title
    units = [{"numero": index, "titulo": chapter.title,
              "temas": list(dict.fromkeys(section["titulo"] for section in chapter.sections))[:60]}
             for index, chapter in enumerate(book.chapters, 1)]
    route_id = modulo_rutas.id_libre(title, existing)
    route = _completar({"titulo": title, "descripcion": "", "unidades": units}, route_id, language,
                      {"tipo": "libro", "titulo": title, "archivo": _relativo(path),
                       "formato": path.suffix[1:]})
    modulo_rutas.guardar_ruta(route)
    return route


def _relativo(pdf: Path) -> str:
    """Store paths relative to the data root when possible."""
    raiz = data_dir()
    try:
        return pdf.resolve().relative_to(raiz).as_posix()
    except ValueError:
        return str(pdf)


def con_ia(tema: str, nivel: str, objetivo: str, lenguaje: str | None, existentes, idioma: str = "es") -> dict:
    """Pide al proveedor una ruta sobre un tema y la guarda."""
    if lenguaje and lenguaje not in lenguajes.LENGUAJES:
        raise ValueError(f"lenguaje desconocido {lenguaje!r}")
    profile = perfil.load_profile()
    prompt = (f"Tema: {tema}\nNivel actual: {nivel or profile.get('nivel') or 'principiante'}\n"
              f"Objetivo: {objetivo or 'dominar lo básico y poder hacer proyectos pequeños'}\n"
              f"Lenguaje de programación para los retos: "
              f"{lenguajes.info(lenguaje)['nombre'] if lenguaje else 'ninguno (no es de programación)'}\n"
              + perfil.practice_context(profile))
    datos = ia.completar(prompt, PROMPT_IA,
                        esquema=ESQUEMA_RUTA, nivel="listo", idioma=idioma, timeout_s=TIMEOUT_S)
    ruta = _completar(datos, modulo_rutas.id_libre(datos["titulo"], existentes), lenguaje,
                      {"tipo": "ia", "tema": tema, "nivel": nivel, "objetivo": objetivo})
    modulo_rutas.guardar_ruta(ruta)
    return ruta
