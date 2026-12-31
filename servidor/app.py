# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Claude (Opus 5.5, Opus 5.6), Codex (gpt-6.2-sol)
"""Servidor del Dojo (FastAPI): plataforma local de aprendizaje con rutas y retos.

Rutas de la API:
- GET  /api/lenguajes                   lenguajes con retos y disponibilidad
- GET  /api/estado                      diagnóstico de dependencias y estado de IA
- GET  /api/entorno                     estado resumido para la bienvenida
- GET/POST /api/ia | POST /api/ia/probar | POST /api/ia/local/modelos  configurar IA, probarla y listar modelos locales
- POST /api/ejecutar                    ejecutar un trabajo compilado aislado
- GET  /api/rutas                       rutas de aprendizaje y cuál está activa
- GET  /api/rutas/{id}                  mapa: unidades con estado, retos y progreso
- GET  /api/rutas/{id}/libro            el PDF del libro, para leerlo (#page=N)
- GET  /api/rutas/{id}/unidades/{n}/secciones   secciones del capítulo con su página
- POST /api/ayuda-libre                 Ask AI en la mesa de práctica del lector
- POST /api/rutas/activa                cambia la ruta activa
- POST /api/rutas/{id}/unidades/{n}     cambia el estado de una unidad
- POST /api/rutas/{id}/meta             meta de estudio: hasta qué unidad llega la ruta
- GET/POST /api/rutas/{id}/subrayados | DELETE .../{sid}   subrayados del libro PDF
- GET/DELETE /api/rutas/{id}/cuaderno   lo que Dojo recuerda del libro (notas, dudas)
- POST /api/estudio/ejercicios | /api/estudio/corregir   práctica de libros sin código
- GET/DELETE /api/rutas/{id}/ejercicios/{n}   último juego de ejercicios de la unidad
- POST /api/rutas/{id}/pagina           página del PDF en pantalla (para reabrir ahí)
- POST /api/rutas/libro                 importa un libro EPUB, MD, HTML o ZIP
- POST /api/rutas/libro/pdf             importa un PDF y su extracción
- POST /api/rutas/ia                    crea una ruta con IA a partir de un tema
- GET  /api/retos?ruta=ID               retos de una ruta (sin enunciado ni solución)
- GET  /api/retos/{id}                  un reto completo, SIN solución ni trampas
- POST /api/intentos                    guarda el resultado de un Run
- POST/DELETE /api/stdin[/token] | GET /runner/stdin/token   input() interactivo de la Mesa
- POST /api/ayuda | /api/explicar | /api/revisar    Tutor del reto
- POST /api/generar                     La IA crea un reto de una unidad; se valida y se guarda

Python runs in the browser on the dedicated localhost origin. Rust jobs go to
a separate process and run inside bubblewrap. The app only listens on 127.0.0.1
and checks Host and Origin to protect the local API.
"""

import asyncio
import base64
import hashlib
import hmac
import json
import mimetypes
import os
import random
import re
import secrets
import time
import shutil
import sys
import tarfile
import tempfile
from collections import defaultdict
from contextlib import asynccontextmanager, closing
from datetime import datetime
from html import escape
from pathlib import Path
from threading import Event, Lock
from typing import Literal
from urllib.parse import quote

import httpx
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError

from herramientas import doctor
from servidor import ia, compiled_client, creador_rutas, estudio, generador, lenguajes, progreso, runner_rust, rust_client, tutor
from servidor import actualizaciones, cpp_wasm, ejecutor, i18n, java_wasm, libros, pdf_reader, perfil, python_wasm, rust_wasm, terminal, terminal_command, wasm_assets
from servidor.ia import cli, conexion, local_api
from servidor import retos as modulo_retos
from servidor.paths import ROOT, WEB, data_dir
from servidor import repaso
from servidor import rutas as modulo_rutas
from servidor import stdin as modulo_stdin

PUERTO = int(os.environ.get("DOJO_PUERTO", "8810"))   # otro puerto para pruebas aparte
APP_HOST = f"127.0.0.1:{PUERTO}"
RUNNER_HOST = f"localhost:{PUERTO}"
APP_ORIGIN = f"http://{APP_HOST}"
RUNNER_ORIGIN = f"http://{RUNNER_HOST}"
ORIGENES_PERMITIDOS = {APP_ORIGIN}
APP_CSP = (
    f"default-src 'self'; frame-src 'self' {RUNNER_ORIGIN}; connect-src 'self'; "
    "script-src 'self'; worker-src 'none'; style-src 'self' 'unsafe-inline'; "
    "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
)
RUNNER_CSP = (
    "default-src 'none'; connect-src 'self'; script-src 'self' 'wasm-unsafe-eval'; "
    "worker-src 'self'; object-src 'none'; base-uri 'none'; "
    f"frame-ancestors {APP_ORIGIN}; form-action 'none'"
)
# Pyodide builds JavaScript helpers with eval inside its own worker.
# worker-src stays 'self': WebKit (the Tauri app on Linux and macOS) checks a
# module worker's own imports against worker-src, so 'none' breaks Pyodide there
# with "Importing a module script failed" while Chromium allows it.
WORKER_CSP = RUNNER_CSP.replace("'wasm-unsafe-eval'", "'unsafe-eval' 'wasm-unsafe-eval'")
PDF_WORKER_CSP = (
    f"default-src 'none'; connect-src 'none'; script-src {RUNNER_ORIGIN}{pdf_reader.RUNNER_PREFIX}; "
    f"worker-src {RUNNER_ORIGIN}{pdf_reader.RUNNER_PREFIX}; object-src 'none'; base-uri 'none'"
)
# Book viewer page: PDF.js draws on the main thread here, with no network.
PDF_VIEW_CSP = (
    "default-src 'none'; connect-src 'none'; script-src 'self'; worker-src 'self'; style-src 'self'; "
    "img-src blob: data:; font-src data:; object-src 'none'; base-uri 'none'; "
    f"frame-ancestors {APP_ORIGIN}; form-action 'none'"
)
MAX_CUERPO = 100_000              # bytes de una petición normal
MAX_DRAFT_BODY = 48 * 1024        # one fetch keepalive body fits below the browser's 64 KiB budget
MAX_PDF = libros.MAX_UPLOAD      # libros de cualquier formato
BOOK_TOKEN = secrets.token_urlsafe(24)
BOOK_PREFIX = f"/book/{BOOK_TOKEN}/"
BOOK_CSP = (
    "sandbox; default-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; "
    f"img-src {RUNNER_ORIGIN}{BOOK_PREFIX}; style-src {RUNNER_ORIGIN}{BOOK_PREFIX}; "
    f"frame-ancestors {APP_ORIGIN}"
)
BOOK_IMPORT_LOCK = asyncio.Lock()
BOOK_EXERCISES_RUNNING: set[tuple[str, int]] = set()
MAX_TEXTO = 20_000                # caracteres de código, salida o error que se mandan al proveedor
CARPETA_WEB = WEB
# The registry can override the default for these extensions on Windows.
mimetypes.init()
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("application/wasm", ".wasm")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global RUTAS, RETOS, PROGRESO
    if os.name == "nt":
        await run_in_threadpool(cli.appcontainer_works)
    RUTAS = modulo_rutas.cargar_rutas()
    RETOS = modulo_retos.cargar_retos()
    with closing(progreso.Progreso(routes=RUTAS)) as PROGRESO:
        _app.state.terminal = terminal.Pairing.create(PUERTO)
        _app.state.terminal_check = None
        try:
            with terminal_command.COMMAND_LOCK:
                if (command := terminal_command.installed_command()) is not None:
                    command.refresh()
        except (OSError, UnicodeError):
            # The launcher can be fixed later from the terminal settings.
            pass
        if terminal.Pairing.read() is not None:
            try:
                _app.state.terminal.save()
            except OSError:
                # A pairing file that cannot be updated should not block startup.
                pass
        try:
            yield
        finally:
            await run_in_threadpool(conexion.cancel, wait=True)


app = FastAPI(title="Dojo", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)


def error_response(request, status, code, headers=None, **values):
    detail = i18n.message(code, request.state.language, **values)
    return JSONResponse({"codigo": code, "detail": detail}, status_code=status, headers=headers)


@app.exception_handler(StarletteHTTPException)
async def http_error(request, exc):
    code = exc.detail if isinstance(exc.detail, str) and exc.detail in i18n.ERRORS else (
        "not_found" if exc.status_code == 404 else "request_error")
    return error_response(request, exc.status_code, code, exc.headers)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return error_response(request, 422, "invalid_request")


@app.middleware("http")
async def proteger(request: Request, call_next):
    host, path = request.headers.get("host"), request.url.path
    runner_asset = path.startswith(("/runner/", "/dist/runner/"))
    requested = request.query_params.get("lang")
    request.state.language = requested if requested in i18n.LANGUAGES else "es"
    book_path = path.startswith("/book/")
    if book_path:
        if host != RUNNER_HOST or not path.startswith(BOOK_PREFIX) or request.method != "GET":
            return error_response(request, 403, "runner_path")
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = BOOK_CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        return response
    if host == RUNNER_HOST:
        if path in ("/", "/index.html") and request.method in ("GET", "HEAD"):
            return RedirectResponse(APP_ORIGIN + "/", status_code=307)
        if not runner_asset and not path.startswith("/vendor/"):
            return error_response(request, 403, "runner_path")
        response = await call_next(request)
        eval_worker = path in (
            "/dist/runner/python.worker.js", "/dist/runner/python.completar.worker.js",
            # TeaVM generates JavaScript wrappers for its compiler imports.
            "/dist/runner/java.compile.worker.js",
        )
        if path == "/dist/runner/pdf.worker.js" or path.startswith(pdf_reader.RUNNER_PREFIX):
            csp = PDF_WORKER_CSP
        elif path == "/runner/pdf-view.html":
            csp = PDF_VIEW_CSP
        else:
            csp = WORKER_CSP if eval_worker else RUNNER_CSP
        response.headers["Content-Security-Policy"] = csp
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    if host != APP_HOST or runner_asset:
        return error_response(request, 403, "host")

    if path.startswith("/api/"):
        origin = request.headers.get("origin")
        if (origin is not None and origin not in ORIGENES_PERMITIDOS
                or request.headers.get("sec-fetch-site") in ("cross-site", "same-site")):
            return error_response(request, 403, "origin")
        if requested not in i18n.LANGUAGES:
            try:
                browser = request.query_params.get("browser_lang") if path == "/api/perfil" else None
                fallback = browser if browser in i18n.LANGUAGES else "es"
                request.state.language = await run_in_threadpool(perfil.language, fallback)
            except (OSError, ValueError):
                pass
            if requested is not None:
                return error_response(request, 422, "language")
    terminal_cli = path.startswith(terminal.TERMINAL_PATH + "/")
    if terminal_cli or path == terminal.TERMINAL_PATH or path.startswith(terminal.BROWSER_PATH + "/"):
        if (request.client is None or request.client.host != "127.0.0.1"
                or "forwarded" in request.headers or "x-forwarded-for" in request.headers):
            return error_response(request, 403, "terminal_peer")
        if terminal_cli:
            if origin is not None:
                return error_response(request, 403, "origin")
        if terminal_cli and path != terminal.TERMINAL_PATH + "/ping":
            supplied = request.headers.get(terminal.TOKEN_HEADER, "").encode("utf-8")
            paired = request.app.state.terminal
            if not hmac.compare_digest(supplied, paired.token.encode("ascii")):
                return error_response(request, 401, "terminal_token")
    if path == "/api/rutas/libro/pdf":
        limit = MAX_PDF + pdf_reader.MAX_JSON + pdf_reader.LENGTH_BYTES
    elif re.fullmatch(r"/api/rutas/[^/]+/libro/extraccion", path):
        limit = pdf_reader.MAX_JSON
    elif path == "/api/rutas/libro":
        limit = MAX_PDF
    elif path.startswith("/api/borradores/"):
        limit = MAX_DRAFT_BODY
    elif path.startswith(terminal.BROWSER_PATH + "/comprobar/"):
        limit = terminal.MAX_RESULTS_BODY
    else:
        limit = MAX_CUERPO
    length = request.headers.get("content-length")
    if length is None and request.method in ("POST", "PUT", "PATCH", "DELETE"):
        # No length (a chunked body): read it here within the limit. Starlette
        # hands the cached body to the route, so nothing reads past the limit.
        body = bytearray()
        async for chunk in request.stream():
            if len(body) + len(chunk) > limit:
                return error_response(request, 413, "too_large")
            body.extend(chunk)
        request._body = bytes(body)
    if length is not None:
        if not length.isascii() or not length.isdecimal():
            return error_response(request, 400, "content_length")
        length = length.lstrip("0") or "0"
        if len(length) > len(str(limit)) or int(length) > limit:
            return error_response(request, 413, "too_large")

    ai_metadata = {}
    token = ia.response_metadata.set(ai_metadata)
    try:
        response = await call_next(request)
    finally:
        ia.response_metadata.reset(token)
    if response.status_code < 400 and (notice := ai_metadata.get("notice")):
        response.headers["X-Dojo-AI-Notice"] = quote(notice, safe="")
    # The PDF viewer is an app-origin frame.
    if path.endswith("/libro"):
        response.headers["Content-Security-Policy"] = "frame-ancestors 'self'"
    else:
        response.headers["Content-Security-Policy"] = APP_CSP
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def exigir_origen(request: Request):
    """Require the Dojo page origin for writes and metered requests."""
    if request.headers.get("origin") not in ORIGENES_PERMITIDOS:
        raise HTTPException(403, "origin")


def buscar_reto(reto_id: str) -> dict:
    if reto_id not in RETOS:          # sólo ids conocidos, nunca rutas armadas
        raise HTTPException(404, "challenge_missing")
    return RETOS[reto_id]


def buscar_ruta(ruta_id: str) -> dict:
    if ruta_id not in RUTAS:
        raise HTTPException(404, "route_missing")
    return RUTAS[ruta_id]


def error_ai(request, exc) -> JSONResponse:
    return error_response(request, 502, exc.codigo)


@app.get("/api/perfil")
def get_profile(request: Request):
    try:
        saved = perfil.load_profile()
    except (OSError, ValueError):
        saved = {"buscar_actualizaciones": False}
    return {**profile_preferences(saved, request.state.language),
            "version": actualizaciones.VERSION, "escritorio": actualizaciones.desktop(),
            "terminal_en_app": not ejecutor.hay_aislamiento()}


def profile_preferences(saved: dict, language: str) -> dict:
    return {"idioma": language, "buscar_actualizaciones": perfil.check_updates(saved),
            "respaldo_proveedor_gratis": perfil.free_fallback_enabled(saved),
            "animaciones": saved.get("animaciones") is not False,
            # False until the learner picks: the app may then start light on a modest computer.
            "animaciones_elegidas": isinstance(saved.get("animaciones"), bool),
            "recorrido_visto": saved.get("recorrido_visto") is True}


class ProfilePreference(BaseModel):
    idioma: Literal["es", "en"] | None = None
    buscar_actualizaciones: bool | None = Field(default=None, strict=True)
    respaldo_proveedor_gratis: bool | None = Field(default=None, strict=True)
    animaciones: bool | None = Field(default=None, strict=True)
    recorrido_visto: bool | None = Field(default=None, strict=True)


@app.post("/api/perfil")
def put_profile(preference: ProfilePreference, request: Request):
    exigir_origen(request)
    if all(value is None for value in (
        preference.idioma, preference.buscar_actualizaciones, preference.respaldo_proveedor_gratis,
        preference.animaciones, preference.recorrido_visto,
    )):
        raise HTTPException(422, "invalid_request")
    try:
        saved = perfil.save_preferences(preference.idioma, preference.buscar_actualizaciones,
                                        free_fallback=preference.respaldo_proveedor_gratis,
                                        animations=preference.animaciones,
                                        walkthrough=preference.recorrido_visto)
    except (OSError, ValueError):
        raise HTTPException(500, "profile_save")
    return profile_preferences(saved, saved.get("idioma", request.state.language))


@app.post("/api/actualizaciones")
def browser_update(request: Request):
    exigir_origen(request)
    return {"version": actualizaciones.available(PROGRESO)}


DRAFT_KEY = re.compile(r"(?:reto:[^/\x00-\x1f\x7f]+|(?:leccion|mesa):[^/\x00-\x1f\x7f]+/[^/\x00-\x1f\x7f]+)")


def validate_draft_key(clave: str):
    if len(clave.encode("utf-8")) > 2048 or not DRAFT_KEY.fullmatch(clave):
        raise HTTPException(422, "invalid_request")


class Draft(BaseModel):
    codigo: str
    entrada: str = ""


# Page storage. The web page used localStorage, which the desktop app loses on
# every start (its address changes with the port). Chats are fetched one by one;
# GET /api/almacen returns the rest (small preferences) in one go.
STORE_KEY = re.compile(r"[A-Za-z0-9_.:\-]{1,200}")
MAX_STORE_VALUE = 90_000
CHAT_PREFIXES = ("chat:", "chat-mesa:")


class StoreValue(BaseModel):
    valor: str = Field(max_length=MAX_STORE_VALUE)


def validate_store_key(clave: str):
    if not STORE_KEY.fullmatch(clave):
        raise HTTPException(422, "invalid_request")


@app.get("/api/almacen")
def store_values():
    """Stored preferences (not chats)."""
    return {"valores": PROGRESO.valores(excluir=CHAT_PREFIXES)}


@app.get("/api/almacen/{clave}")
def store_value(clave: str):
    validate_store_key(clave)
    return {"valor": PROGRESO.valor(clave)}


@app.put("/api/almacen/{clave}", status_code=204)
def put_store_value(clave: str, peticion: StoreValue, request: Request, response: Response,
                    solo_si_falta: bool = False):
    """Save one value; solo_si_falta=true only fills a missing key (moving old browser data).
    X-Dojo-Desalojadas says how many old keys were dropped to make room, so the page can tell."""
    exigir_origen(request)
    validate_store_key(clave)
    evicted = PROGRESO.poner_valor(clave, peticion.valor, solo_si_falta)
    if evicted:
        response.headers["X-Dojo-Desalojadas"] = str(evicted)


@app.delete("/api/almacen/{clave}", status_code=204)
def delete_store_value(clave: str, request: Request):
    exigir_origen(request)
    validate_store_key(clave)
    PROGRESO.borrar_valor(clave)


@app.get("/api/borradores/{clave:path}")
def get_draft(clave: str):
    validate_draft_key(clave)
    return PROGRESO.borrador(clave)


@app.put("/api/borradores/{clave:path}")
async def put_draft(clave: str, request: Request, solo_si_falta: bool = False):
    exigir_origen(request)
    validate_draft_key(clave)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_DRAFT_BODY:
            raise HTTPException(413, "too_large")
        body.extend(chunk)
    try:
        draft = Draft.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "invalid_request") from None
    if not await run_in_threadpool(
        PROGRESO.guardar_borrador, clave, draft.codigo, draft.entrada, solo_si_falta
    ):
        raise HTTPException(409, "draft_limit")
    return {"ok": True}


@app.delete("/api/borradores/{clave:path}")
def delete_draft(clave: str, request: Request):
    exigir_origen(request)
    validate_draft_key(clave)
    PROGRESO.borrar_borrador(clave)
    return {"ok": True}


# ---------- Lenguajes y rutas ----------

@app.get("/api/lenguajes")
def lista_lenguajes(request: Request, exnref: bool = False, componentes: bool = False):
    items = lenguajes.publicos(exnref)
    if componentes:
        items.append(pdf_reader.status(request.state.language))
    return items


@app.get("/api/python-wasm")
def python_wasm_status():
    return lenguajes.python_status()


@app.post("/api/python-wasm")
def download_python_wasm(request: Request):
    exigir_origen(request)
    try:
        python_wasm.download()
    except (httpx.HTTPError, OSError, wasm_assets.InvalidAsset):
        raise HTTPException(502, "python_wasm_download") from None
    return {"ok": True}


@app.post("/api/lenguajes/{language}/eliminar")
def remove_language_cache(request: Request, language: Literal["python", "cpp", "java", "rust", "pdf"]):
    exigir_origen(request)
    toolchain = {"python": python_wasm, "cpp": cpp_wasm, "java": java_wasm,
                 "rust": rust_wasm, "pdf": pdf_reader}[language]
    try:
        toolchain.remove()
    except OSError:
        raise HTTPException(500, "language_remove") from None
    return {"ok": True}


@app.get(python_wasm.RUNNER_PREFIX + "{name:path}")
def python_wasm_asset(name: str):
    receipt = python_wasm.ASSETS.get(name)
    if receipt is None:
        raise HTTPException(404, "not_found")
    root = python_wasm.cache_dir()
    if python_wasm.DEV_VENDOR and not wasm_assets.verified(root / name, receipt):
        root = python_wasm.DEV_VENDOR
    return wasm_asset(root, python_wasm.ASSETS, name)


@app.get("/api/rust-wasm")
def rust_wasm_status():
    if sys.platform == "linux":
        return {"estado": "native"}
    status = lenguajes.info("rust")
    if status["estado"] == "unavailable":
        raise HTTPException(503, status["codigo"])
    return status


@app.post("/api/rust-wasm")
def download_rust_wasm(request: Request):
    exigir_origen(request)
    if not rust_wasm.supported():
        raise HTTPException(503, "rust_platform_unavailable")
    try:
        rust_wasm.download()
    except (httpx.HTTPError, OSError, tarfile.TarError, wasm_assets.InvalidAsset):
        raise HTTPException(502, "rust_wasm_download") from None
    return {"ok": True}


@app.get("/api/cpp-wasm")
def cpp_wasm_status(reintentar: bool = False, exnref: bool = False):
    if reintentar:
        compiled_client.invalidate_status()
    return lenguajes.cpp_status(exnref)


@app.post("/api/cpp-wasm")
def download_cpp_wasm(request: Request, exnref: bool = False):
    exigir_origen(request)
    try:
        cpp_wasm.download(exnref)
    except (httpx.HTTPError, OSError, wasm_assets.InvalidAsset):
        raise HTTPException(502, "cpp_wasm_download") from None
    return {"ok": True}


@app.get(cpp_wasm.RUNNER_PREFIX + "{name:path}")
def cpp_wasm_asset(name: str):
    return wasm_asset(cpp_wasm.cache_dir(), cpp_wasm.ASSETS, name)


@app.get(cpp_wasm.EXNREF_RUNNER_PREFIX + "{name:path}")
def cpp_wasm_exnref_asset(name: str):
    if name != cpp_wasm.SYSROOT:
        return cpp_wasm_asset(name)
    path = cpp_wasm.exnref_cache_dir() / name
    if not wasm_assets.verified_for_serving(path, cpp_wasm.EXNREF_SYSROOT_RECEIPT, cpp_wasm.verified_exnref_sysroot):
        raise HTTPException(404, "not_found")
    return FileResponse(path, headers={"Cache-Control": "no-store"})


@app.get("/api/java-wasm")
def java_wasm_status(reintentar: bool = False):
    if reintentar:
        compiled_client.invalidate_status()
    return lenguajes.java_status()


@app.post("/api/java-wasm")
def download_java_wasm(request: Request):
    exigir_origen(request)
    try:
        java_wasm.download()
    except (httpx.HTTPError, OSError, wasm_assets.InvalidAsset):
        raise HTTPException(502, "java_wasm_download") from None
    return {"ok": True}


@app.post("/api/pdf-reader")
def download_pdf_reader(request: Request):
    exigir_origen(request)
    try:
        pdf_reader.download()
    except (httpx.HTTPError, OSError, wasm_assets.InvalidAsset):
        raise HTTPException(502, "pdf_reader_download") from None
    return {"ok": True}


@app.get(pdf_reader.RUNNER_PREFIX + "{name:path}")
def pdf_reader_asset(name: str):
    return wasm_asset(pdf_reader.cache_dir(), pdf_reader.ASSETS, name)


@app.get(java_wasm.RUNNER_PREFIX + "{name:path}")
def java_wasm_asset(name: str):
    return wasm_asset(java_wasm.cache_dir(), java_wasm.ASSETS, name)


def wasm_asset(root: Path, assets: dict[str, tuple[int, str]], name: str):
    receipt = assets.get(name)
    path = root / name
    if receipt is None or not wasm_assets.verified_for_serving(path, receipt):
        raise HTTPException(404, "not_found")
    media_type = "text/javascript" if path.suffix in (".mjs", ".js") else None
    return FileResponse(path, media_type=media_type, headers={"Cache-Control": "no-store"})


AIProvider = Literal["anthropic_api", "openai_api", "gemini_api", "groq_api", "openrouter_api",
                     "codex_cli", "antigravity_cli", "claude_cli", "local_api"]


class AISettings(BaseModel):
    proveedor: AIProvider | None
    agregar: bool = Field(default=False, strict=True)
    clave: str | None = Field(default=None, min_length=1, max_length=4096)
    modelo: str | None = None
    nivel_modelos: dict[Literal["rapido", "listo"], str] | None = None
    respaldo_flash: bool | None = Field(default=None, strict=True)
    url: str | None = Field(default=None, min_length=1, max_length=300)


@app.get("/api/ia")
def get_ai_settings():
    try:
        return ia.model_preferences()
    except ia.KeyFileError:
        raise HTTPException(500, "ai_key_file_read") from None
    except (OSError, ValueError, TypeError):
        raise HTTPException(500, "profile_read") from None


@app.post("/api/ia/redetectar")
def redetect_ai_keyring(request: Request):
    exigir_origen(request)
    ia.refresh_keyring()
    return get_ai_settings()


@app.post("/api/ia")
async def configure_ai(request: Request):
    exigir_origen(request)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_CUERPO:
            raise HTTPException(413, "too_large")
        body.extend(chunk)
    try:
        settings = AISettings.model_validate_json(body)
        preferences = await run_in_threadpool(
            ia.configure, settings.proveedor, settings.clave, model=settings.modelo,
            models=settings.nivel_modelos, flash_fallback=settings.respaldo_flash, append=settings.agregar,
            url=settings.url)
    except ia.ErrorIA as exc:
        raise HTTPException(422, exc.codigo) from None
    except ValueError:
        raise HTTPException(422, "invalid_request") from None
    except ia.KeyFileError:
        raise HTTPException(500, "ai_key_file_read") from None
    except ia.KeyringUnavailable:
        raise HTTPException(503, "ai_keyring_save") from None
    except OSError:
        raise HTTPException(500, "profile_save") from None
    return {"clave_guardada": settings.clave is not None, **preferences}


class LocalAIServer(BaseModel):
    url: str = Field(min_length=1, max_length=300)


@app.post("/api/ia/local/modelos")
async def local_ai_models(server: LocalAIServer, request: Request):
    exigir_origen(request)
    try:
        return {"modelos": await run_in_threadpool(local_api.list_models, server.url)}
    except ValueError:
        raise HTTPException(422, "invalid_request") from None
    except ia.ErrorIA as exc:
        raise HTTPException(502, exc.codigo) from None


@app.delete("/api/ia/claves/{provider}", status_code=204)
def delete_ai_key(provider: AIProvider, request: Request):
    exigir_origen(request)
    try:
        ia.remove_key(provider)
    except ValueError:
        raise HTTPException(422, "invalid_request") from None
    except ia.KeyringUnavailable:
        raise HTTPException(503, "ai_keyring_delete") from None
    except ia.KeyFileError:
        raise HTTPException(500, "ai_key_file_read") from None
    except OSError:
        raise HTTPException(500, "profile_save") from None


class AIPriorityEntry(BaseModel):
    proveedor: AIProvider
    activo: bool = Field(strict=True)
    gratis: bool = Field(default=False, strict=True)


@app.put("/api/ia/prioridad")
def save_ai_priority(priority: list[AIPriorityEntry], request: Request):
    exigir_origen(request)
    try:
        return ia.save_priority([item.model_dump(exclude_defaults=True) for item in priority])
    except ValueError:
        raise HTTPException(422, "invalid_request") from None
    except OSError:
        raise HTTPException(500, "profile_save") from None


@app.post("/api/ia/probar")
async def probe_ai(request: Request, proveedor: AIProvider | None = None):
    exigir_origen(request)
    try:
        model, notice = await run_in_threadpool(ia.probe, request.state.language, proveedor)
    except ia.ErrorIA as exc:
        return error_ai(request, exc)
    result: dict[str, bool | str] = {"ok": True}
    if model is not None:
        result["modelo"] = model
    if notice is not None:
        result["aviso"] = notice
    return result


SubscriptionCLI = Literal["claude_cli", "codex_cli", "antigravity_cli"]


@app.get("/api/ia/conexion")
def ai_connection():
    return {"job": conexion.status(), "tested": ia.tested_provider()}


@app.get("/api/ia/conexion/{provider}")
def ai_cli_connection(provider: SubscriptionCLI):
    return conexion.describe(provider)


@app.post("/api/ia/conexion/cancelar")
def cancel_ai_connection(request: Request):
    exigir_origen(request)
    conexion.cancel()
    return {"ok": True}


@app.post("/api/ia/conexion/{provider}/{action}", status_code=202)
def start_ai_connection(provider: SubscriptionCLI, action: Literal["install", "login"], request: Request):
    exigir_origen(request)
    if action == "login" and provider not in conexion.AUTH_LOGIN:
        raise HTTPException(422, "invalid_request")
    try:
        started = conexion.start(provider, action)
    except ia.ErrorIA as exc:
        raise HTTPException(422, exc.codigo) from None
    if not started:
        raise HTTPException(409, "ai_connection_busy")
    return {"ok": True}


@app.get("/api/estado")
def state(request: Request, reintentar: bool = False):
    if reintentar:
        rust_client.invalidate_status()
        compiled_client.invalidate_status()
    report = doctor.report(request.state.language)
    report["comprobaciones"]["rust"]["rustc_instalado"] = shutil.which("rustc") is not None
    return report


@app.get("/api/entorno")
def environment(request: Request, exnref: bool = False):
    checks = doctor.report(request.state.language)["comprobaciones"]
    rust = checks["rust"]
    return {
        "rust": "ok" if rust["estado"] == "ok" else
                "descargable" if rust.get("toolchain_state") == "downloadable" else "falta",
        "ia": "ok" if checks["ia"]["estado"] == "ok" else "falta",
        # Python, C++ and Java run in WebAssembly when no isolated local runner is present.
        **{key: "ok" if status["disponible"] else "descargable" if status.get("estado") == "downloadable" else "falta"
           for key, status in (("python", lenguajes.python_status()), ("cpp", lenguajes.cpp_status(exnref)),
                               ("java", lenguajes.java_status()))},
        **({"rust_detalle": rust["detalle"]} if rust.get("codigo") in (
            "rust_no_sandbox", "rust_macos_pending", "rust_platform_unavailable", "rust_wasm_downloadable",
        ) else {}),
    }


class RunCase(BaseModel):
    entrada: list[str] = Field(max_length=runner_rust.MAX_CASE_INPUT)


class RunRequest(BaseModel):
    lenguaje: Literal["rust", "cpp", "java"]
    codigo: str = Field(max_length=runner_rust.MAX_CODE)
    casos: list[RunCase] = Field(min_length=1, max_length=runner_rust.MAX_CASES)


async def runner_body(request: Request):
    exigir_origen(request)
    return await bounded_body(request, MAX_CUERPO)


async def bounded_body(request: Request, limit: int):
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > limit:
            raise HTTPException(413, "too_large")
        body.extend(chunk)
    return body


def localize_outcome(outcome, language):
    if code := outcome.get("codigo"):
        outcome["error"] = i18n.message(code, language, exit_code=outcome.pop("returncode", None))


class RustSource(BaseModel):
    codigo: str = Field(max_length=runner_rust.MAX_CODE)


@app.post("/api/rust-wasm/compile")
async def compile_rust_wasm(request: Request):
    body = await runner_body(request)
    try:
        source = RustSource.model_validate_json(body).codigo
        if len(source.encode()) > runner_rust.MAX_CODE:
            raise ValueError
    except (ValidationError, ValueError):
        raise HTTPException(422, "rust_input") from None

    cancelled = Event()
    task = asyncio.create_task(run_in_threadpool(rust_wasm.compile_code, source, cancelled=cancelled))
    try:
        while not task.done():
            if await request.is_disconnected():
                cancelled.set()
                break
            await asyncio.wait((task,), timeout=0.05)
        module, failure = await asyncio.shield(task)
    except runner_rust.Busy:
        raise HTTPException(429, "rust_busy") from None
    except InterruptedError:
        return Response(status_code=204)
    except (OSError, runner_rust.Unavailable):
        raise HTTPException(503, "rust_wasm_unavailable") from None
    finally:
        cancelled.set()
    if failure:
        localize_outcome(failure, request.state.language)
        return {"compilacion": failure}
    return JSONResponse({"wasm": base64.b64encode(module).decode("ascii")}, headers={"Cache-Control": "no-store"})


@app.post("/api/ejecutar")
async def run_code(request: Request):
    body = await runner_body(request)
    error_prefix = "compiled"
    try:
        job = RunRequest.model_validate_json(body)
        if job.lenguaje == "rust":
            error_prefix = "rust"
        cases = [case.entrada for case in job.casos]
        if any(sum(len(line.encode()) + 1 for line in lines) > runner_rust.MAX_CASE_INPUT for lines in cases):
            raise ValueError
    except (ValidationError, ValueError):
        raise HTTPException(422, f"{error_prefix}_input")
    try:
        if job.lenguaje == "rust":
            result = await run_in_threadpool(rust_client.execute, job.codigo, cases)
        else:
            result = await run_in_threadpool(compiled_client.execute, job.lenguaje, job.codigo, cases)
    except ejecutor.SinAislamiento:
        if error_prefix == "rust" and sys.platform != "linux":
            code = "rust_macos_pending" if sys.platform == "darwin" else "rust_unavailable"
            raise HTTPException(503, code) from None
        raise HTTPException(503, f"{error_prefix}_no_sandbox")
    except runner_rust.Unavailable:
        raise HTTPException(503, f"{error_prefix}_unavailable")
    except runner_rust.Busy:
        raise HTTPException(429, f"{error_prefix}_busy")
    for outcome in result["casos"] + ([result["compilacion"]] if result["compilacion"] else []):
        localize_outcome(outcome, request.state.language)
    return {"casos": result["casos"], "compilacion": result["compilacion"]}


def ruta_activa() -> str | None:
    activa = PROGRESO.ajuste("ruta_activa")
    if activa in RUTAS:
        return activa
    # Nothing chosen yet: a route the learner created, then the beginner Python course.
    own = next((route_id for route_id, route in RUTAS.items()
                if route["fuente"].get("tipo") != "ejemplo"), None)
    if own:
        return own
    return "python-start" if "python-start" in RUTAS else next(iter(RUTAS), None)


@app.get("/api/rutas")
def lista_rutas(request: Request):
    lista = []
    for r in RUTAS.values():
        estados = PROGRESO.estados(r["id"])
        lista.append({
            "id": r["id"], "titulo": r["titulo"], "lenguaje": r["lenguaje"],
            "fuente": r["fuente"].get("tipo"),
            "unidades": len(goal_units := [u for u in r["unidades"]
                                           if (goal := route_goal(r)) is None or u["numero"] <= goal]),
            "hechas": sum(1 for u in goal_units if estados.get(u["id"]) == "hecha"),
        })
    return {"activa": ruta_activa(), "rutas": [i18n.content(item, request.state.language) for item in lista]}


def challenge_origin(challenge: dict) -> str | None:
    origin = challenge.get("origen", "")
    # Before 0.2 Dojo stored the generation date in the origin field.
    if isinstance(origin, str) and origin.startswith("generado"):
        return "generado"
    return "libro" if origin == "libro" else None


DIFFICULTY_ORDER = {level: rank for rank, level in enumerate(modulo_retos.DIFICULTADES)}


@app.get("/api/rutas/{ruta_id}")
def mapa_ruta(ruta_id: str, request: Request):
    """La ruta con el estado de cada unidad, sus retos y lo aprobado."""
    ruta = buscar_ruta(ruta_id)
    estados = PROGRESO.estados(ruta_id)
    resumen = PROGRESO.resumen_retos()
    by_unit = defaultdict(list)
    for challenge in RETOS.values():
        if challenge["ruta"] == ruta_id:
            by_unit[modulo_rutas.challenge_unit_id(ruta, challenge)].append(challenge)
    unidades = []
    for u in ruta["unidades"]:
        # Easy first, then medium and hard; the ID keeps the order stable inside a level.
        retos_u = sorted(by_unit[u["id"]], key=lambda r: (DIFFICULTY_ORDER.get(r["dificultad"], 1), r["id"]))
        unidades.append({
            **{key: value for key, value in u.items() if not key.startswith("_")},
            "tiene_leccion": bool(u.get("_lessons")),
            "estado": estados.get(u["id"], "pendiente"),
            "retos": [{"id": r["id"], "titulo": r["titulo"], "dificultad": r["dificultad"],
                       "origen": challenge_origin(r),
                       "aprobado": resumen.get(r["id"], {}).get("aprobado", False),
                       "intentos": resumen.get(r["id"], {}).get("intentos", 0)} for r in retos_u],
        })
    meta = route_goal(ruta)
    # "Continue" stays inside the learner's goal ("study up to chapter 4").
    alcance = [u for u in unidades if meta is None or u["numero"] <= meta]
    en_curso = [u["numero"] for u in alcance if u["estado"] == "en_curso"]
    pendientes = [u["numero"] for u in alcance if u["estado"] == "pendiente"]
    return i18n.content({
        "id": ruta["id"], "titulo": ruta["titulo"], "descripcion": ruta["descripcion"],
        "lenguaje": ruta["lenguaje"], "fuente": {k: v for k, v in ruta["fuente"].items() if k != "archivo"},
        "con_retos": ruta["lenguaje"] in lenguajes.LENGUAJES,
        "tiene_libro": archivo_libro(ruta) is not None,
        "actual": (en_curso or pendientes or [None])[0],
        "meta": meta,
        # Last page read in each unit's PDF, by unit number.
        "paginas": {k: v for k, v in PROGRESO.lectura(ruta_id)["paginas"].items() if isinstance(v, int)},
        # Spaced review: cards due now, all cards, and when the next one is due.
        "repaso": PROGRESO.resumen_tarjetas(ruta_id, now_iso()),
        "unidades": unidades,
        "debiles": PROGRESO.puntos_debiles(RETOS, ruta_id, language=request.state.language),
    }, request.state.language)


def route_goal(ruta: dict) -> int | None:
    """Last unit the learner wants to study, or None for the whole route."""
    value = PROGRESO.ajuste("meta:" + ruta["id"])
    numbers = {u["numero"] for u in ruta["unidades"]}
    try:
        goal = int(value) if value is not None else None
    except ValueError:
        return None
    return goal if goal in numbers and goal != max(numbers) else None


MAX_HIGHLIGHTS = 1000


class HighlightRect(BaseModel):
    # Position as a fraction of the page, so it fits any zoom.
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    w: float = Field(gt=0, le=1)
    h: float = Field(gt=0, le=1)


class NewHighlight(BaseModel):
    pagina: int = Field(ge=1, le=pdf_reader.MAX_PAGES, strict=True)
    texto: str = Field(min_length=1, max_length=1500)
    rects: list[HighlightRect] = Field(min_length=1, max_length=60)


@app.get("/api/rutas/{ruta_id}/subrayados")
def subrayados(ruta_id: str):
    buscar_ruta(ruta_id)
    return {"subrayados": sorted(PROGRESO.subrayados(ruta_id), key=lambda item: item.get("pagina", 0))}


@app.post("/api/rutas/{ruta_id}/subrayados")
def nuevo_subrayado(ruta_id: str, peticion: NewHighlight, request: Request):
    exigir_origen(request)
    buscar_ruta(ruta_id)
    item = {"id": secrets.token_hex(6), "fecha": time.strftime("%Y-%m-%dT%H:%M:%S"), **peticion.model_dump()}
    if not PROGRESO.agregar_subrayado(ruta_id, item, MAX_HIGHLIGHTS):
        raise HTTPException(409, "highlights_full")
    return item


@app.delete("/api/rutas/{ruta_id}/subrayados/{item_id}", status_code=204)
def borrar_subrayado(ruta_id: str, item_id: str, request: Request):
    exigir_origen(request)
    buscar_ruta(ruta_id)
    if not PROGRESO.borrar_subrayado(ruta_id, item_id):
        raise HTTPException(404, "not_found")


class PeticionMeta(BaseModel):
    unidad: int | None = Field(default=None, strict=True)


@app.post("/api/rutas/{ruta_id}/meta")
def poner_meta(ruta_id: str, peticion: PeticionMeta, request: Request):
    """Study goal: the route counts and continues only up to this unit."""
    exigir_origen(request)
    ruta = buscar_ruta(ruta_id)
    if peticion.unidad is not None and modulo_rutas.unidad(ruta, peticion.unidad) is None:
        raise HTTPException(404, "unit_missing")
    PROGRESO.poner_ajuste("meta:" + ruta_id, "" if peticion.unidad is None else str(peticion.unidad))
    return {"meta": route_goal(ruta)}


class ReadPage(BaseModel):
    unidad: int = Field(strict=True)
    pagina: int = Field(ge=1, le=pdf_reader.MAX_PAGES, strict=True)


@app.post("/api/rutas/{ruta_id}/pagina", status_code=204)
def save_read_page(ruta_id: str, peticion: ReadPage, request: Request):
    """The page on screen in a unit's PDF, so the chapter reopens there."""
    exigir_origen(request)
    ruta = buscar_ruta(ruta_id)
    if modulo_rutas.unidad(ruta, peticion.unidad) is None:
        raise HTTPException(404, "unit_missing")
    PROGRESO.poner_pagina(ruta_id, peticion.unidad, peticion.pagina)


def archivo_libro(ruta: dict) -> Path | None:
    """The route book, within its catalog folder or the data book directory."""
    if book := ruta.get("_book"):
        resolved = book.resolve()
        return resolved if resolved.is_relative_to(ruta["_folder"]) and resolved.is_file() else None
    archivo = ruta["fuente"].get("archivo")
    if not archivo:
        return None
    root = data_dir()
    path = Path(archivo)
    # Older routes stored paths relative to the checkout, including "datos/".
    if path.parts[:2] == ("datos", "libros"):
        path = path.relative_to("datos")
    for candidate in (root / path, ROOT / path):
        pdf = candidate.resolve()
        if pdf.is_relative_to((root / "libros").resolve()) and pdf.is_file():
            return pdf
    return None


@app.get("/api/rutas/{ruta_id}/libro")
def libro_de_ruta(ruta_id: str):
    """Sirve el PDF para leerlo en el navegador (abre en la página con #page=N)."""
    pdf = archivo_libro(buscar_ruta(ruta_id))
    if pdf is None or pdf.suffix.lower() != ".pdf":
        raise HTTPException(404, "book_missing")
    return FileResponse(pdf, media_type="application/pdf", content_disposition_type="inline")



def text_chapter(route: dict, number: int) -> tuple[Path, libros.Book, libros.Chapter]:
    path = archivo_libro(route)
    if path is None or route["fuente"].get("formato") not in libros.FORMATS:
        raise HTTPException(404, "book_missing")
    try:
        book = libros.open_book(path)
    except (OSError, libros.BookError):
        raise HTTPException(422, "book_read")
    if not 1 <= number <= len(book.chapters):
        raise HTTPException(404, "unit_missing")
    return path, book, book.chapters[number - 1]


@app.get("/api/rutas/{ruta_id}/unidades/{numero}/capitulo")
def chapter_location(ruta_id: str, numero: int):
    _, _, chapter = text_chapter(buscar_ruta(ruta_id), numero)
    return {"url": f"{RUNNER_ORIGIN}{BOOK_PREFIX}{quote(ruta_id, safe='')}/chapter/{numero}", "links": chapter.links}


@app.get(BOOK_PREFIX + "{ruta_id}/chapter/{numero}", response_class=HTMLResponse)
def render_book_chapter(ruta_id: str, numero: int):
    _, _, chapter = text_chapter(buscar_ruta(ruta_id), numero)
    return ("<!doctype html><html><head><meta charset=utf-8>"
            f"<title>{escape(chapter.title)}</title>"
            '<link rel="stylesheet" href="../reader.css"></head>'
            f'<body><main id="chapter-start">{chapter.markup}</main></body></html>')


@app.get(BOOK_PREFIX + "{ruta_id}/reader.css")
def book_styles(ruta_id: str):
    return Response(
        "html{color-scheme:light dark}main{max-width:70ch;margin:1.5rem auto;padding:0 1rem}"
        "body{font:1rem/1.6 system-ui,sans-serif;overflow-wrap:anywhere}"
        "img{max-width:100%;height:auto}pre{overflow:auto;padding:1em;background:Canvas;border:1px solid GrayText}"
        "td,th{padding:.3em;border:1px solid GrayText}table{border-collapse:collapse}",
        media_type="text/css",
    )


@app.get(BOOK_PREFIX + "{ruta_id}/assets/{index}")
def book_asset(ruta_id: str, index: int):
    path, book, _ = text_chapter(buscar_ruta(ruta_id), 1)
    if not 0 <= index < len(book.assets):
        raise HTTPException(404, "not_found")
    try:
        data, media_type = libros.image(path, book.assets[index])
    except (libros.BookError, OSError, ValueError, KeyError):
        raise HTTPException(404, "not_found")
    return Response(data, media_type=media_type)


@app.get("/api/rutas/{ruta_id}/unidades/{unit_id}/leccion")
def lesson(ruta_id: str, unit_id: str, request: Request):
    unit = modulo_rutas.find_unit(buscar_ruta(ruta_id), unit_id)
    if unit is None:
        raise HTTPException(404, "unit_missing")
    markdown, missing = i18n.resolver(unit.get("_lessons", {}), request.state.language)
    if markdown is None:
        raise HTTPException(404, "lesson_missing")
    return {"markdown": markdown, "traduccion_faltante": missing}

def rango_unidad(ruta: dict, numero: int) -> tuple[int, int] | None:
    """Páginas (desde, hasta) de una unidad del libro, según dónde empieza la siguiente."""
    u = modulo_rutas.unidad(ruta, numero)
    if not u or not u.get("pagina"):
        return None
    siguientes = sorted(x["pagina"] for x in ruta["unidades"] if x.get("pagina", 0) > u["pagina"])
    hasta = siguientes[0] - 1 if siguientes else u["pagina"] + 60
    return u["pagina"], min(hasta, u["pagina"] + 80)


def secciones_unidad(ruta: dict, numero: int) -> list[dict]:
    """Secciones (título, página, texto) de una unidad; se guardan en datos/secciones/."""
    if ruta["fuente"].get("formato") in libros.FORMATS:
        _, _, chapter = text_chapter(ruta, numero)
        return chapter.sections
    pdf = archivo_libro(ruta)
    rango = rango_unidad(ruta, numero)
    if pdf is None or rango is None:
        return []
    cache = data_dir() / "secciones" / f"{ruta['id']}-{numero}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    extraction = pdf_reader.read(pdf)
    if extraction is None:
        raise HTTPException(409, "pdf_extract_required")
    u = modulo_rutas.unidad(ruta, numero)
    lista = creador_rutas.secciones(extraction, *rango, titulo_unidad=i18n.resolver(u["titulo"], "es")[0])
    cache.parent.mkdir(parents=True, exist_ok=True)
    pdf_reader.write_atomic(cache, json.dumps(lista, ensure_ascii=False).encode())
    return lista


@app.get("/api/rutas/{ruta_id}/unidades/{numero}/secciones")
async def lista_secciones(ruta_id: str, numero: int, request: Request):
    ruta = buscar_ruta(ruta_id)
    if modulo_rutas.unidad(ruta, numero) is None:
        raise HTTPException(404, "unit_missing")
    try:
        lista = await run_in_threadpool(secciones_unidad, ruta, numero)
    except HTTPException:
        raise
    except Exception:   # Broken PDF
        raise HTTPException(500, "book_read")
    return [{"indice": i, "titulo": s["titulo"], "pagina": s["pagina"]} for i, s in enumerate(lista)]


class MensajeChat(BaseModel):
    """Un mensaje anterior del chat de Ask AI (el navegador guarda la conversación)."""
    rol: Literal["alumno", "claude"]
    texto: str = Field(..., max_length=6000)


class PeticionAyudaLibre(BaseModel):
    ruta_id: str
    unidad: int
    seccion: int | None = None
    codigo: str = ""
    entrada: str = ""
    salida: str = ""
    error: str = ""
    pregunta: str = Field("", max_length=2000)
    historial: list[MensajeChat] = Field(default_factory=list, max_length=60)
    guia: bool = False   # guided reading: one step of the section per message


MAX_NOTEBOOK_QUESTIONS = 30
SUMMARY_EVERY = 8
_summarizing: set[str] = set()
_summarizing_lock = Lock()


def notebook_context(ruta_id: str) -> tuple[str, int]:
    """The notebook as prompt text, and the generation it was read at."""
    cuaderno = PROGRESO.cuaderno(ruta_id)
    return tutor.contexto_cuaderno(cuaderno, PROGRESO.subrayados(ruta_id)), cuaderno["generacion"]


def summarize_notebook(ruta_id: str, idioma: str):
    """Background: fold the latest questions into the book's notes."""
    with _summarizing_lock:
        if ruta_id in _summarizing:
            return
        _summarizing.add(ruta_id)
    try:
        cuaderno = PROGRESO.cuaderno(ruta_id)
        if cuaderno["pendientes"] < SUMMARY_EVERY:
            return
        resumen = tutor.resumir_cuaderno(tutor.prompt_cuaderno(cuaderno, PROGRESO.subrayados(ruta_id)), idioma)
        if resumen:
            PROGRESO.poner_resumen(ruta_id, resumen, cuaderno["pendientes"], cuaderno["generacion"])
    except ia.ErrorIA:
        pass   # tried again after the next question
    finally:
        with _summarizing_lock:
            _summarizing.discard(ruta_id)


@app.get("/api/rutas/{ruta_id}/cuaderno")
def cuaderno(ruta_id: str):
    buscar_ruta(ruta_id)
    datos = PROGRESO.cuaderno(ruta_id)
    return {"resumen": datos["resumen"], "dudas": datos["dudas"][-10:],
            "subrayados": len(PROGRESO.subrayados(ruta_id))}


@app.delete("/api/rutas/{ruta_id}/cuaderno", status_code=204)
def borrar_cuaderno(ruta_id: str, request: Request):
    exigir_origen(request)
    buscar_ruta(ruta_id)
    PROGRESO.borrar_cuaderno(ruta_id)


# ---------- Spaced review ----------

MAX_DUE_CARDS = 50


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def card_view(card: dict, now: datetime) -> dict:
    return {"id": card["id"], "unidad": card["unidad"], "contenido": card["contenido"],
            "repasos": card["repasos"], "fallos": card["fallos"], "errores": card.get("errores", 0), "vence": card["vence"],
            "intervalos": repaso.preview(card, now)}


class NewCard(BaseModel):
    unidad: int | None = Field(default=None, strict=True)
    ejercicio: dict | None = None
    frente: str | None = Field(default=None, max_length=repaso.MAX_FRONT)
    reverso: str | None = Field(default=None, max_length=repaso.MAX_BACK)
    fallo: bool = False   # added by a wrong answer in Practice


class CardFromHighlight(BaseModel):
    subrayado: str = Field(max_length=100)


class CardAnswer(BaseModel):
    nota: int = Field(ge=1, le=4, strict=True)


def store_card(ruta_id: str, unidad: int | None, contenido: dict, fallo: bool = False):
    card, added = PROGRESO.agregar_tarjeta(ruta_id, unidad, contenido, fallo)
    if card is None:
        raise HTTPException(409, "too_many_cards")
    return {"tarjeta": card_view(card, datetime.now()), "nueva": added}


@app.get("/api/rutas/{ruta_id}/repaso")
def due_cards(ruta_id: str):
    """Cards due now, mixed across units (mixing topics helps tell them apart)."""
    buscar_ruta(ruta_id)
    now = datetime.now()
    cards = PROGRESO.tarjetas_pendientes(ruta_id, now.isoformat(timespec="seconds"), MAX_DUE_CARDS)
    random.shuffle(cards)
    return {"tarjetas": [card_view(card, now) for card in cards],
            **PROGRESO.resumen_tarjetas(ruta_id, now.isoformat(timespec="seconds"))}


@app.post("/api/rutas/{ruta_id}/tarjetas")
def add_card(ruta_id: str, peticion: NewCard, request: Request):
    """Add an exercise from Practice, or a question written by the learner."""
    exigir_origen(request)
    ruta = buscar_ruta(ruta_id)
    if peticion.unidad is not None and modulo_rutas.unidad(ruta, peticion.unidad) is None:
        raise HTTPException(404, "unit_missing")
    if peticion.ejercicio is not None and (peticion.frente is not None or peticion.reverso is not None):
        raise HTTPException(422, "invalid_request")
    if peticion.ejercicio is not None:
        try:
            contenido = estudio.validar(peticion.ejercicio)
        except (TypeError, ValueError, AttributeError):
            contenido = None
        if contenido is None:
            raise HTTPException(422, "invalid_request")
        contenido = {"tipo": "ejercicio", "ejercicio": contenido}
    else:
        contenido = repaso.question_card(peticion.frente, peticion.reverso)
        if contenido is None:
            raise HTTPException(422, "invalid_request")
    return store_card(ruta_id, peticion.unidad, contenido, peticion.fallo)


EXAM_SIZES = (5, 10, 20)
MAX_ERROR_LIST = 200


@app.get("/api/rutas/{ruta_id}/simulacro")
def practice_exam(ruta_id: str, n: int = 10):
    """A practice exam: cards from the whole route, mixed, favouring the ones
    missed more often or less settled. It does not change when cards come back."""
    buscar_ruta(ruta_id)
    if n not in EXAM_SIZES:
        raise HTTPException(422, "invalid_request")
    now = datetime.now()
    cards = PROGRESO.tarjetas_ruta(ruta_id)
    # Weighted draw without replacement: key = random ** (1 / weight).
    def weight(card):
        return 1 + card.get("errores", 0) + 2 * card["fallos"] + 3 / max(card["estabilidad"] or 1, 1)
    chosen = sorted(cards, key=lambda card: random.random() ** (1 / weight(card)), reverse=True)[:n]
    return {"tarjetas": [card_view(card, now) for card in chosen], "total": len(cards)}


@app.get("/api/rutas/{ruta_id}/errores")
def route_mistakes(ruta_id: str):
    """The cards missed most, for the Mistakes list."""
    buscar_ruta(ruta_id)
    now = datetime.now()
    return {"tarjetas": [card_view(card, now) for card in PROGRESO.errores_ruta(ruta_id, MAX_ERROR_LIST)]}


class CardNow(BaseModel):
    fallo: bool = False


@app.post("/api/tarjetas/{card_id}/ahora", status_code=204)
def card_due_now(card_id: str, peticion: CardNow, request: Request):
    """Bring a card into today's review; fallo=true also counts a miss (practice exam)."""
    exigir_origen(request)
    if not PROGRESO.adelantar_tarjeta(card_id, now_iso(), peticion.fallo):
        raise HTTPException(404, "not_found")


@app.post("/api/rutas/{ruta_id}/tarjetas/subrayado")
async def add_card_from_highlight(ruta_id: str, peticion: CardFromHighlight, request: Request):
    """The AI turns a highlighted passage into a question and its answer."""
    exigir_origen(request)
    ruta = buscar_ruta(ruta_id)
    item = next((h for h in PROGRESO.subrayados(ruta_id)
                 if isinstance(h, dict) and h.get("id") == peticion.subrayado), None)
    if item is None:
        raise HTTPException(404, "not_found")
    try:
        contenido = await run_in_threadpool(repaso.card_from_passage, i18n.content(ruta, request.state.language)["titulo"],
                                            int(item.get("pagina") or 0), str(item.get("texto") or ""),
                                            request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    return store_card(ruta_id, None, contenido)


@app.post("/api/rutas/{ruta_id}/tarjetas/cuaderno")
async def add_cards_from_notebook(ruta_id: str, request: Request):
    """The AI writes up to five cards from the book's notebook (notes, questions, highlights)."""
    exigir_origen(request)
    ruta = buscar_ruta(ruta_id)
    notebook = PROGRESO.cuaderno(ruta_id)
    highlights = PROGRESO.subrayados(ruta_id)
    if not notebook["resumen"] and not notebook["dudas"] and not highlights:
        raise HTTPException(409, "notebook_empty")
    source = tutor.prompt_cuaderno(notebook, highlights)
    try:
        cards = await run_in_threadpool(repaso.cards_from_notebook, i18n.content(ruta, request.state.language)["titulo"],
                                        source, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    # Cleared or changed while the AI wrote: those cards may come from deleted notes.
    if tutor.prompt_cuaderno(PROGRESO.cuaderno(ruta_id), PROGRESO.subrayados(ruta_id)) != source:
        raise HTTPException(409, "notebook_changed")
    added = full = 0
    for card in cards:
        stored, new = PROGRESO.agregar_tarjeta(ruta_id, None, card)
        if stored is None:
            full += 1
            continue
        added += new
    if full and not added:
        raise HTTPException(409, "too_many_cards")
    return {"nuevas": added, "total": len(cards), "sin_sitio": full}


@app.post("/api/tarjetas/{card_id}/respuesta")
def answer_card(card_id: str, peticion: CardAnswer, request: Request):
    """1 again, 2 hard, 3 good, 4 easy: sets when the card comes back."""
    exigir_origen(request)
    state = PROGRESO.repasar_tarjeta(card_id, peticion.nota, datetime.now(), repaso.schedule)
    if state is None:
        if PROGRESO.tarjeta(card_id) is None:
            raise HTTPException(404, "not_found")
        raise HTTPException(409, "card_not_due")
    return {"vence": state["vence"]}


@app.delete("/api/tarjetas/{card_id}", status_code=204)
def delete_card(card_id: str, request: Request):
    exigir_origen(request)
    PROGRESO.borrar_tarjeta(card_id)


class StudyExercisesRequest(BaseModel):
    ruta_id: str
    unidad: int
    seccion: int | None = None


@app.post("/api/estudio/ejercicios")
async def study_exercises(peticion: StudyExercisesRequest, request: Request):
    """Three exercises about the open section of a book without code."""
    exigir_origen(request)
    ruta = buscar_ruta(peticion.ruta_id)
    u = modulo_rutas.unidad(ruta, peticion.unidad)
    if u is None:
        raise HTTPException(404, "unit_missing")
    seccion = None
    if peticion.seccion is not None:
        lista = await run_in_threadpool(secciones_unidad, ruta, peticion.unidad)
        if 0 <= peticion.seccion < len(lista):
            seccion = lista[peticion.seccion]
    try:
        items = await run_in_threadpool(estudio.ejercicios, ruta, u, seccion, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    juego = {"titulo": seccion["titulo"][:120] if seccion else "", "ejercicios": items}
    await run_in_threadpool(PROGRESO.poner_ejercicios, peticion.ruta_id, peticion.unidad, juego)
    return juego


@app.get("/api/rutas/{ruta_id}/ejercicios/{unidad}")
def saved_exercises(ruta_id: str, unidad: int):
    """The last exercise set made for this unit, or null."""
    buscar_ruta(ruta_id)
    return {"juego": PROGRESO.lectura(ruta_id)["ejercicios"].get(str(unidad))}


@app.delete("/api/rutas/{ruta_id}/ejercicios/{unidad}", status_code=204)
def close_exercises(ruta_id: str, unidad: int, request: Request):
    exigir_origen(request)
    buscar_ruta(ruta_id)
    PROGRESO.poner_ejercicios(ruta_id, unidad, None)


class ShortAnswerRequest(BaseModel):
    enunciado: str = Field(min_length=1, max_length=1500)
    esperado: str = Field(min_length=1, max_length=800)
    respuesta: str = Field(min_length=1, max_length=1500)


@app.post("/api/estudio/corregir")
async def check_short_answer(peticion: ShortAnswerRequest, request: Request):
    exigir_origen(request)
    try:
        return await run_in_threadpool(estudio.corregir, peticion.enunciado, peticion.esperado,
                                       peticion.respuesta, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)


@app.post("/api/ayuda-libre")
async def ayuda_libre(peticion: PeticionAyudaLibre, request: Request, tareas: BackgroundTasks):
    """Ask AI en la mesa de práctica del lector (sin reto ni solución de referencia)."""
    exigir_origen(request)
    ruta = buscar_ruta(peticion.ruta_id)
    u = modulo_rutas.unidad(ruta, peticion.unidad)
    if u is None:
        raise HTTPException(404, "unit_missing")
    seccion = None
    if peticion.seccion is not None:
        lista = await run_in_threadpool(secciones_unidad, ruta, peticion.unidad)
        if 0 <= peticion.seccion < len(lista):
            seccion = lista[peticion.seccion]
    memory, generation = await run_in_threadpool(notebook_context, peticion.ruta_id)
    prompt = tutor.prompt_libre(ruta, u, seccion, peticion.codigo[:MAX_TEXTO], peticion.entrada[:2000],
                                peticion.salida[:MAX_TEXTO], peticion.error[:MAX_TEXTO], peticion.pregunta,
                                [m.model_dump() for m in peticion.historial], idioma=request.state.language,
                                memoria=memory)
    try:
        texto = await run_in_threadpool(tutor.ayuda_libre, prompt, request.state.language,
                                        not ruta.get("lenguaje"), peticion.guia)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    question = peticion.pregunta.strip()
    if question and not peticion.guia:
        duda = {"texto": question[:300], "unidad": peticion.unidad, "fecha": time.strftime("%Y-%m-%dT%H:%M:%S")}
        pending = await run_in_threadpool(PROGRESO.anotar_duda, peticion.ruta_id, duda, MAX_NOTEBOOK_QUESTIONS,
                                          generation)
        if pending >= SUMMARY_EVERY:
            tareas.add_task(summarize_notebook, peticion.ruta_id, request.state.language)
    return {"respuesta": texto}


class PeticionActiva(BaseModel):
    ruta_id: str


@app.post("/api/rutas/activa")
def poner_activa(peticion: PeticionActiva, request: Request):
    exigir_origen(request)
    buscar_ruta(peticion.ruta_id)
    PROGRESO.poner_ajuste("ruta_activa", peticion.ruta_id)
    return {"activa": peticion.ruta_id}


class PeticionEstado(BaseModel):
    estado: str = Field(pattern="^(pendiente|en_curso|hecha)$")


@app.post("/api/rutas/{ruta_id}/unidades/{numero}")
def poner_estado(ruta_id: str, numero: int, peticion: PeticionEstado, request: Request):
    exigir_origen(request)
    unit = modulo_rutas.unidad(buscar_ruta(ruta_id), numero)
    if unit is None:
        raise HTTPException(404, "unit_missing")
    PROGRESO.poner_estado(ruta_id, unit["id"], peticion.estado)
    return {"numero": numero, "estado": peticion.estado}


async def book_body(request: Request, limit: int, error: str) -> bytearray:
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > limit:
            raise HTTPException(413, error)
        data += chunk
    return data


def parse_pdf_extraction(raw):
    try:
        return pdf_reader.parse(raw)
    except ValueError as exc:
        raise HTTPException(422, "pdf_extraction_invalid") from exc


@app.post("/api/rutas/{ruta_id}/libro/extraccion")
async def extract_saved_pdf(ruta_id: str, request: Request):
    """Index a PDF saved by an older Dojo version without rebuilding its route."""
    exigir_origen(request)
    pdf = archivo_libro(buscar_ruta(ruta_id))
    if pdf is None or pdf.suffix.lower() != ".pdf":
        raise HTTPException(404, "book_missing")
    raw = bytes(await book_body(request, pdf_reader.MAX_JSON, "pdf_size"))
    await run_in_threadpool(parse_pdf_extraction, raw)
    async with BOOK_IMPORT_LOCK:
        if await run_in_threadpool(pdf_reader.read, pdf) is None:
            await run_in_threadpool(pdf_reader.save, pdf, raw)
    return {"ok": True}


@app.post("/api/rutas/libro")
async def ruta_desde_libro(request: Request, lenguaje: str = "", titulo: str = "", formato: str = "pdf"):
    """Store a local text book and build its route."""
    exigir_origen(request)
    if formato not in libros.FORMATS | {"pdf"}:
        raise HTTPException(422, "book_format")
    if lenguaje and lenguaje not in lenguajes.LENGUAJES:
        raise HTTPException(422, "route_create")
    data = await book_body(request, MAX_PDF, "pdf_size" if formato == "pdf" else "book_limits")
    if formato == "pdf":
        if not data.startswith(b"%PDF-"):
            raise HTTPException(400, "pdf_invalid")
        raise HTTPException(422, "pdf_extract_required")
    async with BOOK_IMPORT_LOCK:
        try:
            ruta = await run_in_threadpool(import_text_book, bytes(data), formato, lenguaje or None,
                                           titulo.strip()[:150])
        except libros.BookError as exc:
            raise HTTPException(422, str(exc)) from exc
        except (OSError, ValueError):
            raise HTTPException(422, "route_create")
        RUTAS[ruta["id"]] = ruta
    return {"id": ruta["id"], "titulo": ruta["titulo"], "unidades": len(ruta["unidades"])}


@app.post("/api/rutas/libro/pdf")
async def ruta_desde_pdf(request: Request, lenguaje: str = "", titulo: str = ""):
    """The body is a four-byte big-endian JSON length, the JSON, and the original PDF."""
    exigir_origen(request)
    if lenguaje and lenguaje not in lenguajes.LENGUAJES:
        raise HTTPException(422, "route_create")
    data = await book_body(request, MAX_PDF + pdf_reader.MAX_JSON + pdf_reader.LENGTH_BYTES, "pdf_size")
    offset = pdf_reader.LENGTH_BYTES
    length = int.from_bytes(data[:offset], "big")
    if not 0 < length <= pdf_reader.MAX_JSON or offset + length >= len(data):
        raise HTTPException(422, "pdf_extraction_invalid")
    pdf_bytes = data[offset + length:]
    if len(pdf_bytes) > MAX_PDF:
        raise HTTPException(413, "pdf_size")
    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(400, "pdf_invalid")
    raw = bytes(data[offset:offset + length])
    extraction = await run_in_threadpool(parse_pdf_extraction, raw)
    if not await run_in_threadpool(extraction.has_useful_text):
        raise HTTPException(422, "pdf_no_text")
    settings = await run_in_threadpool(ia.status)
    if not settings["disponible"]:
        reason = settings["motivo"]
        return error_ai(request, ia.ErrorIA("proveedor" if reason == "configura_modelos" else reason))
    async with BOOK_IMPORT_LOCK:
        try:
            pdf, extraction = await run_in_threadpool(store_pdf, pdf_bytes, raw, extraction)
            ruta = await run_in_threadpool(creador_rutas.desde_libro, pdf, extraction, lenguaje or None,
                                           RUTAS, titulo.strip()[:150], idioma=request.state.language)
        except ia.ErrorIA as exc:
            return error_ai(request, exc)
        except (OSError, ValueError, KeyError):
            raise HTTPException(422, "route_create")
        RUTAS[ruta["id"]] = ruta
    return {"id": ruta["id"], "titulo": ruta["titulo"], "unidades": len(ruta["unidades"])}


def store_pdf(data, raw, extraction):
    books = data_dir() / "libros"
    books.mkdir(parents=True, exist_ok=True)
    pdf = books / f"{hashlib.sha256(data).hexdigest()}.pdf"
    if not pdf.is_file():
        pdf_reader.write_atomic(pdf, data)
    # Keep the first usable extraction for this immutable file.
    stored = pdf_reader.read(pdf)
    if stored is not None and stored.has_useful_text():
        return pdf, stored
    pdf_reader.save(pdf, raw)
    return pdf, extraction


def import_text_book(data: bytes, fmt: str, language: str | None, title: str) -> dict:
    book = libros.parse_book(data, fmt)
    directory = data_dir() / "libros"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{hashlib.sha256(data).hexdigest()}.{fmt}"
    # Replace atomically, so concurrent reads never see only part of the archive.
    if not path.is_file():
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=directory, delete=False) as output:
                temporary = Path(output.name)
                output.write(data)
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return creador_rutas.from_text_book(path, book, language, RUTAS, title)


class PeticionRutaIA(BaseModel):
    tema: str = Field(min_length=2, max_length=200)
    nivel: str = Field("", max_length=200)
    objetivo: str = Field("", max_length=400)
    lenguaje: str = Field("", max_length=30)


@app.post("/api/rutas/ia")
async def ruta_con_ia(peticion: PeticionRutaIA, request: Request):
    exigir_origen(request)
    try:
        ruta = await run_in_threadpool(creador_rutas.con_ia, peticion.tema, peticion.nivel,
                                       peticion.objetivo, peticion.lenguaje or None, RUTAS, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    except (ValueError, KeyError, TypeError):
        raise HTTPException(422, "route_create")
    RUTAS[ruta["id"]] = ruta
    return {"id": ruta["id"], "titulo": ruta["titulo"], "unidades": len(ruta["unidades"])}


# ---------- Retos e intentos ----------

@app.post(terminal.TERMINAL_PATH)
def pair_terminal(request: Request):
    exigir_origen(request)
    pairing = request.app.state.terminal
    try:
        pairing.save()
    except OSError:
        raise HTTPException(503, "terminal_unavailable") from None
    return JSONResponse({"token": pairing.token}, headers={"Cache-Control": "no-store"})


@app.get(terminal.BROWSER_PATH + "/comando")
@app.post(terminal.BROWSER_PATH + "/comando")
@app.delete(terminal.BROWSER_PATH + "/comando")
def configure_terminal_command(request: Request):
    if request.method != "GET":
        exigir_origen(request)
    try:
        with terminal_command.COMMAND_LOCK:
            command = terminal_command.installed_command()
            if command is None:
                return None
            if request.method == "POST":
                command.install()
            elif request.method == "DELETE":
                command.remove()
            return command.status()
    except terminal_command.CommandConflict:
        raise HTTPException(409, "terminal_command_conflict") from None
    except (OSError, UnicodeError):
        raise HTTPException(503, "terminal_command_write") from None


@app.get(terminal.TERMINAL_PATH + "/ping")
def terminal_ping(request: Request):
    # A stale port might belong to another process. The CLI checks this
    # fingerprint before sending the per-process credential to that port.
    return JSONResponse({"fingerprint": request.app.state.terminal.fingerprint},
                        headers={"Cache-Control": "no-store"})


@app.get("/api/retos")
def lista_retos(request: Request, ruta: str = ""):
    aprobados = PROGRESO.aprobados()
    campos = ("id", "titulo", "ruta", "unidad", "tema", "dificultad")
    lista = []
    for reto in RETOS.values():
        if ruta and reto["ruta"] != ruta:
            continue
        route = RUTAS.get(reto["ruta"])
        unit = modulo_rutas.challenge_unit(route, reto) if route else None
        lista.append({**{c: reto[c] for c in campos},
                      "unidad": unit["numero"] if unit else reto["unidad"],
                      "aprobado": reto["id"] in aprobados})
    return [i18n.content(item, request.state.language)
            for item in sorted(lista, key=lambda r: (r["unidad"], DIFFICULTY_ORDER.get(r["dificultad"], 1), r["id"]))]


@app.get("/api/retos/{reto_id}")
@app.get(terminal.TERMINAL_PATH + "/retos/{reto_id}")
def un_reto(reto_id: str, request: Request):
    reto = buscar_reto(reto_id)
    ruta = RUTAS.get(reto["ruta"])
    u = modulo_rutas.challenge_unit(ruta, reto) if ruta else None
    result = i18n.content({
        **modulo_retos.publica(reto),
        "unidad": u["numero"] if u else reto["unidad"],
        "lenguaje": ruta["lenguaje"] if ruta else "python",
    }, request.state.language)
    title, missing = i18n.resolver(u["titulo"] if u else "", request.state.language)
    result["unidad_titulo"] = title
    if missing:
        result["traduccion_faltante"] = True
    return result


class PeticionIntento(BaseModel):
    reto_id: str
    casos_ok: int = Field(ge=0)
    casos_total: int = Field(ge=1)
    error: str = Field("", max_length=MAX_TEXTO)


class TerminalAttempt(BaseModel):
    reto_id: str
    fingerprint: str = Field(pattern=r"^[a-f0-9]{64}$")


class TerminalSource(BaseModel, extra="forbid"):
    reto_id: str = Field(min_length=1, max_length=255)
    lenguaje: Literal["python", "cpp", "java", "rust"]
    codigo: str = Field(max_length=runner_rust.MAX_CODE)


class TerminalCaseResult(BaseModel, strict=True, extra="forbid"):
    salida: str = Field(max_length=terminal.MAX_OUTPUT)
    error: str = Field(max_length=terminal.MAX_DETAIL)
    compilacion: bool


class TerminalReply(BaseModel, strict=True, extra="forbid"):
    resultados: list[TerminalCaseResult] = Field(default_factory=list, max_length=runner_rust.MAX_CASES)
    error: str = Field(default="", max_length=terminal.MAX_DETAIL)


def challenge_language(reto):
    route = RUTAS.get(reto["ruta"])
    return route["lenguaje"] if route else "python"


@app.post(terminal.TERMINAL_PATH + "/comprobar")
async def terminal_check(request: Request):
    body = await bounded_body(request, MAX_CUERPO)
    try:
        source = TerminalSource.model_validate_json(body)
        if len(source.codigo.encode()) > runner_rust.MAX_CODE:
            raise ValueError
    except (ValidationError, ValueError):
        raise HTTPException(422, "invalid_request") from None
    reto = buscar_reto(source.reto_id)
    language = challenge_language(reto)
    cases = [{"entrada": list(case["entrada"]), "salida_esperada": case["salida_esperada"]}
             for case in reto["casos"]]
    if (language != source.lenguaje or not 1 <= len(cases) <= runner_rust.MAX_CASES
            or (language != "python" and any(
                sum(len(line.encode()) + 1 for line in case["entrada"]) > runner_rust.MAX_CASE_INPUT
                for case in cases))):
        raise HTTPException(422, "invalid_request")
    if request.app.state.terminal_check is not None:
        raise HTTPException(409, "terminal_busy")
    fingerprint = terminal.case_fingerprint(language, cases)
    job = terminal.Check.create(language, source.codigo, cases)
    request.app.state.terminal_check = job
    try:
        async with asyncio.timeout(terminal.CHECK_TIMEOUT):
            await asyncio.wait_for(job.claimed.wait(), terminal.CLAIM_TIMEOUT)
            # Drop abandoned requests without recording a late result.
            while not job.result.done():
                if await request.is_disconnected():
                    return Response(status_code=204)
                await asyncio.wait((job.result,), timeout=0.25)
            if await request.is_disconnected():
                return Response(status_code=204)
            reply = job.result.result()
        current = buscar_reto(source.reto_id)
        if fingerprint != terminal.case_fingerprint(challenge_language(current), current["casos"]):
            raise HTTPException(409, "terminal_changed")
        if reply.error:
            return {"error": reply.error, "resultados": [], "guardado": False}
        outcomes = []
        for result, case in zip(reply.resultados, cases, strict=True):
            if result.compilacion:
                outcomes = [("compile", result.error)]
                break
            detail = result.error or modulo_retos.output_difference(result.salida, case)
            outcomes.append(("fail", detail[:terminal.MAX_DETAIL]) if detail else ("ok", ""))
        passed = sum(kind == "ok" for kind, _ in outcomes)
        saved = passed == len(cases)
        if saved:
            record_attempt(PeticionIntento(reto_id=source.reto_id, casos_ok=passed,
                                           casos_total=len(cases)), request, current)
        return {"resultados": outcomes, "guardado": saved}
    except TimeoutError:
        raise HTTPException(504, "terminal_open_app") from None
    finally:
        request.app.state.terminal_check = None


@app.post(terminal.BROWSER_PATH + "/comprobar")
async def claim_terminal_check(request: Request):
    exigir_origen(request)
    job = request.app.state.terminal_check
    if job is None or job.claimed.is_set():
        return Response(status_code=204, headers={"Cache-Control": "no-store"})
    job.claimed.set()
    return JSONResponse({"id": job.id, "lenguaje": job.language, "codigo": job.code,
                         "casos": [{"entrada": case["entrada"]} for case in job.cases]},
                        headers={"Cache-Control": "no-store"})


@app.post(terminal.BROWSER_PATH + "/comprobar/{job_id}")
async def complete_terminal_check(job_id: str, request: Request):
    exigir_origen(request)
    body = await bounded_body(request, terminal.MAX_RESULTS_BODY)
    job = request.app.state.terminal_check
    if job is None or job.id != job_id or not job.claimed.is_set() or job.result.done():
        raise HTTPException(404, "not_found")
    try:
        reply = TerminalReply.model_validate_json(body)
        results = reply.resultados
        if reply.error:
            if results:
                raise ValueError
        elif len(results) != len(job.cases):
            raise ValueError
        if any(item.compilacion for item in results) and (
            job.language == "python" or not all(item.compilacion and item.error and not item.salida for item in results)
        ):
            raise ValueError
    except (ValidationError, ValueError):
        raise HTTPException(422, "invalid_request") from None
    job.result.set_result(reply)
    return {"ok": True}


@app.post(terminal.TERMINAL_PATH + "/intentos")
def terminal_attempt(attempt: TerminalAttempt, request: Request):
    if not ejecutor.hay_aislamiento():
        raise HTTPException(409, "terminal_open_app")
    reto = buscar_reto(attempt.reto_id)
    language = challenge_language(reto)
    cases = reto["casos"]
    if attempt.fingerprint != terminal.case_fingerprint(language, cases):
        raise HTTPException(409, "terminal_changed")
    result = PeticionIntento(reto_id=attempt.reto_id, casos_ok=len(cases), casos_total=len(cases))
    return record_attempt(result, request, reto)


@app.post("/api/intentos")
def guardar_intento(peticion: PeticionIntento, request: Request):
    exigir_origen(request)
    reto = buscar_reto(peticion.reto_id)
    return record_attempt(peticion, request, reto)


def record_attempt(peticion: PeticionIntento, request: Request, reto: dict):
    tipo = progreso.tipo_de_error(peticion.error)
    if not tipo and peticion.casos_ok < peticion.casos_total:
        tipo = "salida distinta"
    route = RUTAS.get(reto["ruta"])
    unit_id = modulo_rutas.challenge_unit_id(route, reto) if route else None
    aprobado = PROGRESO.guardar_intento(reto, min(peticion.casos_ok, peticion.casos_total),
                                        peticion.casos_total, tipo, unit_id)
    return {"aprobado": aprobado, "tipo_error": progreso.localized_error(tipo, request.state.language)}


# ---------- AI ----------

class PeticionAyuda(BaseModel):
    reto_id: str
    codigo: str = ""
    caso: int = 1             # número de caso que está mirando (desde 1)
    salida: str = ""
    error: str = ""
    nivel: int = Field(1, ge=1, le=3)
    pregunta: str = Field("", max_length=2000)   # vacío = «dame una pista de este nivel»
    historial: list[MensajeChat] = Field(default_factory=list, max_length=60)


@app.post("/api/ayuda")
async def ayuda(peticion: PeticionAyuda, request: Request):
    exigir_origen(request)
    reto = buscar_reto(peticion.reto_id)
    prompt = tutor.prompt_ayuda(reto, peticion.codigo[:MAX_TEXTO], peticion.caso,
                                peticion.salida[:MAX_TEXTO], peticion.error[:MAX_TEXTO],
                                peticion.nivel, RUTAS.get(reto["ruta"]), peticion.pregunta,
                                [m.model_dump() for m in peticion.historial], idioma=request.state.language)
    try:
        # subprocess bloquea: se corre en un hilo para no congelar el servidor.
        pista = await run_in_threadpool(tutor.pedir_pista, prompt, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    return {"pista": pista, "nivel": peticion.nivel}


class PeticionReto(BaseModel):
    reto_id: str


@app.post("/api/explicar")
async def explicar(peticion: PeticionReto, request: Request):
    exigir_origen(request)
    reto = buscar_reto(peticion.reto_id)
    prompt = tutor.prompt_explicar(reto, request.state.language)
    try:
        texto = await run_in_threadpool(tutor.pedir_pista, prompt, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    return {"explicacion": texto}


class PeticionRevisar(PeticionReto):
    codigo: str


@app.post("/api/revisar")
async def revisar(peticion: PeticionRevisar, request: Request):
    exigir_origen(request)
    reto = buscar_reto(peticion.reto_id)
    prompt = tutor.prompt_revision(reto, peticion.codigo[:MAX_TEXTO], RUTAS.get(reto["ruta"]), request.state.language)
    try:
        texto = await run_in_threadpool(tutor.revisar, prompt, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    return {"revision": texto}


@app.post("/api/rutas/{ruta_id}/unidades/{numero}/ejercicios")
async def import_book_exercises(ruta_id: str, numero: int, request: Request):
    exigir_origen(request)
    route = buscar_ruta(ruta_id)
    if modulo_rutas.unidad(route, numero) is None:
        raise HTTPException(404, "unit_missing")
    if route["lenguaje"] not in lenguajes.LENGUAJES:
        raise HTTPException(422, "challenge_invalid")
    if archivo_libro(route) is None:
        raise HTTPException(404, "book_missing")
    key = (ruta_id, numero)
    if key in BOOK_EXERCISES_RUNNING:
        raise HTTPException(409, "book_exercises_busy")
    BOOK_EXERCISES_RUNNING.add(key)
    saved = {}
    try:
        settings = await run_in_threadpool(ia.status)
        if not settings["disponible"]:
            reason = settings["motivo"]
            return error_ai(request, ia.ErrorIA("proveedor" if reason == "configura_modelos" else reason))
        sections = await run_in_threadpool(secciones_unidad, route, numero)
        return await run_in_threadpool(generador.book_exercises, route, numero, sections, RETOS.copy(),
                                       request.state.language, saved=saved)
    except libros.BookError as exc:
        raise HTTPException(422, str(exc)) from exc
    except ia.ErrorIA as exc:
        return error_ai(request, exc)
    except ejecutor.SinAislamiento:
        raise HTTPException(503, "generation_no_sandbox")
    finally:
        RETOS.update(saved)
        BOOK_EXERCISES_RUNNING.discard(key)


class PeticionGenerar(BaseModel):
    ruta_id: str
    unidad: int
    seccion: int | None = None      # índice de una sección del libro (botón del lector)
    tema: str = Field("", max_length=100)
    dificultad: str = Field("medio", pattern="^(facil|medio|dificil)$")


@app.post("/api/generar")
async def generar(peticion: PeticionGenerar, request: Request):
    exigir_origen(request)
    ruta = buscar_ruta(peticion.ruta_id)
    debiles = PROGRESO.puntos_debiles(RETOS, ruta["id"], language=request.state.language)
    seccion = None
    if peticion.seccion is not None:
        lista = await run_in_threadpool(secciones_unidad, ruta, peticion.unidad)
        if not 0 <= peticion.seccion < len(lista):
            raise HTTPException(404, "section_missing")
        seccion = lista[peticion.seccion]
    try:
        reto, notas = await run_in_threadpool(
            generador.generar, ruta, peticion.unidad, peticion.tema.strip() or
            (seccion["titulo"] if seccion else ""), peticion.dificultad, RETOS, debiles, seccion, request.state.language)
    except ia.ErrorIA as e:
        return error_ai(request, e)
    except (ValueError, KeyError, TypeError):
        raise HTTPException(422, "challenge_invalid")
    except ejecutor.SinAislamiento:
        raise HTTPException(503, "generation_no_sandbox")
    except Exception:   # Unexpected validation failure
        raise HTTPException(500, "challenge_validation")
    RETOS[reto["id"]] = reto
    return {"id": reto["id"], "titulo": reto["titulo"], "intentos_fallidos": [i18n.message("attempt_failed", request.state.language, number=i)
                                 for i in range(1, len(notas) + 1)]}


class StdinLine(BaseModel):
    linea: str = Field(max_length=modulo_stdin.MAX_LINE)


@app.post("/api/stdin")
def open_stdin(request: Request):
    exigir_origen(request)
    return {"token": modulo_stdin.open_session()}


# async: the stdin queues are asyncio objects and must only be touched from the event loop.
@app.post("/api/stdin/{token}", status_code=204)
async def send_stdin(token: str, line: StdinLine, request: Request):
    exigir_origen(request)
    if not modulo_stdin.send(token, line.linea):
        raise HTTPException(404, "not_found")


@app.delete("/api/stdin/{token}", status_code=204)
async def close_stdin(token: str, request: Request):
    exigir_origen(request)
    modulo_stdin.close(token)


# The Python worker waits here, on the runner origin, for the next input() line.
@app.get("/runner/stdin/{token}")
async def wait_stdin(token: str):
    line = await modulo_stdin.wait_line(token)
    if line is False:
        return Response(status_code=204, headers={"Cache-Control": "no-store"})
    if line is None:
        return Response(status_code=410, headers={"Cache-Control": "no-store"})
    return Response(line, media_type="text/plain; charset=utf-8", headers={"Cache-Control": "no-store"})


# Serve only the public assets from a checkout, where web/src also exists.
web_static = StaticFiles(directory=CARPETA_WEB)
web_dist = StaticFiles(directory=CARPETA_WEB / "dist", check_dir=False)


@app.api_route("/", methods=["GET", "HEAD"])
@app.api_route("/index.html", methods=["GET", "HEAD"])
async def web_index(request: Request):
    return await web_static.get_response("index.html", request.scope)


@app.api_route("/styles.css", methods=["GET", "HEAD"])
async def web_styles(request: Request):
    return await web_static.get_response("styles.css", request.scope)


@app.api_route("/dist/{name}.js", methods=["GET", "HEAD"])
async def web_module(name: str, request: Request):
    filename = f"{name}.js"
    if filename != Path(filename).name:
        raise HTTPException(404, "not_found")
    return await web_dist.get_response(filename, request.scope)


# Separate mounts keep path resolution inside each origin's module directories.
app.mount("/dist/runner", StaticFiles(directory=CARPETA_WEB / "dist/runner", check_dir=False), name="runner-dist")
app.mount("/dist/runners", StaticFiles(directory=CARPETA_WEB / "dist/runners", check_dir=False), name="runners-dist")
app.mount("/runner", StaticFiles(directory=CARPETA_WEB / "runner", html=True), name="runner")
app.mount("/vendor", StaticFiles(directory=CARPETA_WEB / "vendor", check_dir=False), name="vendor")
app.mount("/i18n", StaticFiles(directory=CARPETA_WEB / "i18n"), name="i18n")
app.mount("/assets", StaticFiles(directory=CARPETA_WEB / "assets"), name="assets")
