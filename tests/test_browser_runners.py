# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

import pytest

from libros_fixture import epub
from servidor import cpp_wasm, ejecutor, java_wasm, python_wasm
from servidor.paths import EXAMPLES, ROOT
from servidor.retos import cargar_retos


def can_bind_loopback():
    try:
        with socket.socket() as server:
            server.bind(("127.0.0.1", 0))
    except OSError:
        return False
    return True


CHROMEDRIVER = os.environ.get("DOJO_TEST_CHROMEDRIVER") or shutil.which("chromedriver")
CHROMIUM = os.environ.get("DOJO_TEST_CHROME") or shutil.which("chromium") or shutil.which("google-chrome")
BROWSER = os.environ.get("DOJO_TEST_BROWSER", "chromium")
SAFARI = BROWSER == "safari"
SAFARIDRIVER = "/usr/bin/safaridriver"
# WebKitGTK is the engine of the Linux desktop app. Its WebDriver starts MiniBrowser.
WEBKITGTK = BROWSER == "webkitgtk"
WEBKITDRIVER = os.environ.get("DOJO_TEST_WEBKITDRIVER") or shutil.which("WebKitWebDriver")
MINIBROWSER = os.environ.get("DOJO_TEST_MINIBROWSER")
WEBKIT = SAFARI or WEBKITGTK

if SAFARI:
    pytestmark = pytest.mark.skipif(
        sys.platform != "darwin" or not os.access(SAFARIDRIVER, os.X_OK) or not can_bind_loopback(),
        reason="requires macOS, safaridriver and loopback ports",
    )
elif WEBKITGTK:
    pytestmark = pytest.mark.skipif(
        not sys.platform.startswith("linux") or not WEBKITDRIVER or not can_bind_loopback(),
        reason="requires Linux, WebKitWebDriver and loopback ports",
    )
else:
    pytestmark = pytest.mark.skipif(
        not can_bind_loopback() or not CHROMIUM or not CHROMEDRIVER,
        reason="requiere puertos de loopback, Chromium y ChromeDriver",
    )

legacy_cpp = pytest.mark.skipif(WEBKIT, reason="requires the legacy Chromium C++ WASM profile")
native_rust = pytest.mark.skipif(
    SAFARI or not ejecutor.hay_aislamiento() or not shutil.which("rustc"),
    reason="requires rustc and a real Linux bubblewrap sandbox",
)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_http(url):
    for _ in range(100):
        try:
            with urlopen(url, timeout=1):
                return
        except URLError:
            time.sleep(0.1)
    pytest.fail(f"no respondió {url}")


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


@pytest.fixture
def browser_data(tmp_path, request):
    data = tmp_path / "data"
    data.mkdir()
    seen = "recorrido_visto: true\n" if getattr(request, "param", True) else ""
    (data / "perfil.yaml").write_text(
        f"idioma: es\nbuscar_actualizaciones: false\n{seen}", encoding="utf-8"
    )
    return data


@pytest.fixture
def cpp_cached_data(browser_data):
    override = os.environ.get("DOJO_CPP_WASM_TEST_CACHE")
    source = Path(override) if override else cpp_wasm.cache_dir()
    if not cpp_wasm.cached(source):
        pytest.skip("requiere activos verificados de C++ WASM en caché")
    target = browser_data / "cpp-wasm" / cpp_wasm.VERSION
    for name in cpp_wasm.ASSETS:
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, path)


@pytest.fixture
def cpp_exnref_cached_data(cpp_cached_data, browser_data):
    override = os.environ.get("DOJO_CPP_WASM_TEST_CACHE")
    source = Path(override).with_name(cpp_wasm.EXNREF_VERSION) if override else cpp_wasm.exnref_cache_dir()
    if not cpp_wasm.verified_exnref_sysroot(source / cpp_wasm.SYSROOT):
        pytest.skip("requires the verified C++ WASM exception sysroot in the cache")
    target = browser_data / "cpp-wasm" / cpp_wasm.EXNREF_VERSION / cpp_wasm.SYSROOT
    target.parent.mkdir(parents=True)
    shutil.copyfile(source / cpp_wasm.SYSROOT, target)


@pytest.fixture
def browser(browser_data, request):
    if SAFARI and getattr(request.config, "workerinput", None) is not None:
        pytest.fail("Safari allows a single WebDriver session. Run these tests without pytest-xdist workers.")

    app_port, driver_port = free_port(), free_port()
    while driver_port == app_port:
        driver_port = free_port()
    origin = f"http://127.0.0.1:{app_port}"
    driver = f"http://127.0.0.1:{driver_port}"
    env = {**os.environ, "DOJO_DATOS": str(browser_data), "DOJO_PUERTO": str(app_port)}
    for key in ("DOJO_RETOS", "DOJO_RUTAS"):
        env.pop(key, None)

    def command(path, data=None, method=None, *, timeout=150):
        body = json.dumps(data).encode() if data is not None else None
        request = Request(driver + path, data=body, method=method,
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=timeout) as response:
            return json.load(response)["value"]

    app_command = [sys.executable, "-m", "uvicorn", "servidor.app:app",
                   "--host", "127.0.0.1", "--port", str(app_port)]
    if getattr(request, "param", None) == "no-exnref":
        # Current Chromium still enables exnref with the old V8 flag disabled.
        # Override validation in both the editor and compile-worker realms.
        app_command = [sys.executable, "-c", r"""
import sys
import uvicorn
from fastapi.responses import Response
from servidor.app import app

@app.middleware("http")
async def simulate_legacy_wasm(request, call_next):
    response = await call_next(request)
    if response.status_code != 200 or request.url.path not in (
        "/dist/runners/cpp-exceptions.js", "/dist/runner/cpp.compile.worker.js",
    ):
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])
    headers = dict(response.headers)
    headers.pop("content-length", None)
    return Response(b"WebAssembly.validate = () => false;\n" + body, headers=headers)

uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]))
""", str(app_port)]

    if getattr(request, "param", None) == "python-download":
        source = ROOT / "web/vendor/pyodide"
        if not all(python_wasm.wasm_assets.verified(source / name, receipt)
                   for name, receipt in python_wasm.ASSETS.items()):
            pytest.skip("requires the pinned Pyodide files in web/vendor/pyodide")
        app_command = [sys.executable, "-c", r"""
import sys
from pathlib import Path

import httpx
import uvicorn

from servidor.app import app
from servidor import python_wasm, wasm_assets

# Seed an offline upstream for the real POST and disable development fallback.
python_wasm.DEV_VENDOR = None
source = Path(sys.argv[2])
client = httpx.Client

def upstream(request):
    name = str(request.url).removeprefix(python_wasm.BASE_URL)
    assert name in python_wasm.ASSETS
    return httpx.Response(200, content=(source / name).read_bytes())

wasm_assets.httpx.Client = lambda **kwargs: client(transport=httpx.MockTransport(upstream), **kwargs)
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]))
""", str(app_port), str(source)]

    if getattr(request, "param", None) in {"pdf-import", "pdf-import-no-outline"}:
        source = verified_pdf_cache()
        with (browser_data / "perfil.yaml").open("a", encoding="utf-8") as profile:
            profile.write("ia: {proveedor: falso}\n")
        app_command = [sys.executable, "-c", r"""
import sys
from pathlib import Path

import httpx
import uvicorn

sys.path.insert(0, "tests")
from ia_falsa import complete
from servidor import ia, pdf_reader, wasm_assets
from servidor.app import app

ia.PROVIDERS["falso"] = complete
ia.MODELS["falso"] = {"rapido": "fast-test", "listo": "smart-test"}
source = Path(sys.argv[2])
client = httpx.Client

def upstream(request):
    name = str(request.url).removeprefix(pdf_reader.BASE_URL)
    assert name in pdf_reader.ASSETS
    return httpx.Response(200, content=(source / name).read_bytes())

wasm_assets.httpx.Client = lambda **kwargs: client(transport=httpx.MockTransport(upstream), **kwargs)
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]))
""", str(app_port), str(source)]
        generated = browser_data / "generated.json"
        without_outline = request.param == "pdf-import-no-outline"
        titles = ["Watering schedule", "Unmatched chapter"] if without_outline else ["Seeds"]
        generated.write_text(json.dumps({
            "titulo": "PDF test path", "descripcion": "",
            "unidades": [{"numero": index, "titulo": title, "parte": "", "resumen": "",
                          "practica": [], "temas": ["Seed trays"]}
                         for index, title in enumerate(titles, 1)],
        }))
        env["DOJO_FALSO_RETO"] = str(generated)
        env["DOJO_FALSO_LOG"] = str(browser_data / "ai.jsonl")
        # Later structured replies: study exercises for the book.
        blank = {"pista": "Usa v = d / t", "solucion": "v = 5 m/s", "opciones": [], "correcta": -1,
                 "respuesta": 0, "unidad": "", "tolerancia": 0, "esperado": "",
                 "grafica": {"titulo": "", "eje_x": "", "eje_y": "", "series": []}}
        exercises = browser_data / "exercises.json"
        exercises.write_text(json.dumps({"ejercicios": [
            {**blank, "tipo": "numerico", "enunciado": "Con $v = \\frac{d}{t}$: ¿velocidad?", "respuesta": 5,
             "unidad": "m/s", "tolerancia": 2, "grafica": {"titulo": "Posición", "eje_x": "t (s)", "eje_y": "x (m)",
             "series": [{"nombre": "coche <img src=x onerror=alert(3)>", "puntos": [{"x": 0, "y": 0}, {"x": 20, "y": 100}]}]}},
            {**blank, "tipo": "opciones", "enunciado": "¿Qué riega? <img src=x onerror=alert(1)> "
             "$\\href{javascript:alert(1)}{x}$ **$\\url{javascript:alert(2)}$**",
             "opciones": ["Agua, $\\ce{H2O}$", "Arena"],
             "correcta": 0},
        ]}))
        env["DOJO_FALSO_RETO2"] = str(exercises)

    script_timeout = 300
    capabilities = {"browserName": "safari", "timeouts": {"script": script_timeout * 1_000, "pageLoad": 120_000}}
    if SAFARI:
        driver_command = [SAFARIDRIVER, "--port", str(driver_port)]
    elif WEBKITGTK:
        driver_command = [WEBKITDRIVER, f"--port={driver_port}"]
        # WebKitWebDriver matches browserName against the browser it launches;
        # leave it out and name MiniBrowser through its own options instead.
        capabilities.pop("browserName")
        capabilities["pageLoadStrategy"] = "eager"
        if MINIBROWSER:
            capabilities["webkitgtk:browserOptions"] = {"binary": MINIBROWSER, "args": ["--automation"]}
    else:
        driver_command = [CHROMEDRIVER, f"--port={driver_port}"]
        capabilities.update({
            "browserName": "chrome",
            # The tests wait for their app state after navigation. Do not wait
            # for every page resource to finish loading before checking it.
            "pageLoadStrategy": "eager",
            "goog:chromeOptions": {"binary": CHROMIUM,
                                   "args": ["--headless", "--disable-dev-shm-usage", "--no-proxy-server", "--lang=es",
                                            # GitHub runners block Chrome's sandbox.
                                            *(["--no-sandbox"] if os.environ.get("CI") else [])],
                                   "prefs": {"intl.accept_languages": "es"}},
        })

    with ExitStack() as resources:
        app = subprocess.Popen(app_command, cwd=ROOT, env=env)
        resources.callback(stop, app)
        webdriver = subprocess.Popen(driver_command)
        resources.callback(stop, webdriver)
        wait_http(origin + "/")
        wait_http(driver + "/status")
        try:
            session_info = command("/session", {"capabilities": {"alwaysMatch": capabilities}})
        except HTTPError as error:
            # Show the driver's reason (for example "session not created") instead of a bare 500.
            raise RuntimeError(f"WebDriver could not start a session: {error.read().decode(errors='replace')}") from None
        session = "/session/" + session_info["sessionId"]
        resources.callback(command, session, method="DELETE", timeout=15)
        if WEBKIT:
            version = session_info["capabilities"].get("browserVersion", "unknown")
            request.node.add_report_section("call", "WebDriver", f"{BROWSER} {version}")

        def navigate(path):
            command(session + "/url", {"url": origin + path})

        def evaluate(script, *args, frame=None):
            if frame:
                element = command(session + "/element", {"using": "css selector", "value": frame})
                command(session + "/frame", {"id": element})
            try:
                answer = command(session + "/execute/async", {"script": """
                    const args = Array.from(arguments);
                    const done = args.pop();
                    (async (...args) => {
                """ + script + """
                    })(...args).then(value => done({ value }), error => done({ error: {
                        name: error?.name ?? null,
                        message: error?.message || String(error),
                        stack: error?.stack ?? null,
                    } }));
                """, "args": args}, timeout=script_timeout + 15)
                assert "error" not in answer, answer
                return answer.get("value")
            finally:
                if frame:
                    command(session + "/frame", {"id": None})

        def cdp(name, **params):
            return command(session + "/goog/cdp/execute", {"cmd": name, "params": params})

        evaluate.cdp = cdp

        def press_key(value, modifier=None):
            actions = []
            if modifier:
                actions.append({"type": "keyDown", "value": modifier})
            actions.extend([{"type": "keyDown", "value": value}, {"type": "keyUp", "value": value}])
            if modifier:
                actions.append({"type": "keyUp", "value": modifier})
            return command(session + "/actions", {"actions": [{
                "type": "key", "id": "keyboard", "actions": actions,
            }]})

        def resize(width, height):
            if WEBKIT:
                command(session + "/window/rect", {"width": width, "height": height})
            else:
                cdp("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)

        evaluate.press_key = press_key
        evaluate.resize = resize
        yield origin, navigate, evaluate


WAIT_FOR_VIEW = """
    const pause = () => new Promise(resolve => setTimeout(resolve, 25));
    const until = async (predicate) => {
        for (let i = 0; i < 600; i++) {   // 15 s: WebKitGTK on CI can be slow
            const result = await predicate();
            if (result) return result;
            await pause();
        }
        throw new Error("Timeout waiting for draft: " + document.title + " · " + String(predicate).slice(0, 160));
    };
    const desk = document.getElementById("vista-lector");
    const editor = () => desk.querySelector(".CodeMirror").CodeMirror;
    const input = document.getElementById("mesa-entrada");
"""


FORCE_FULL_MOTION = """
    const forceFullMotion = () => {
        const full = document.getElementById("animaciones-completas");
        const canvas = document.getElementById("ambiente");
        const state = () => JSON.stringify({
            hidden: document.hidden,
            reduced: matchMedia("(prefers-reduced-motion: reduce)").matches,
            level: canvas.dataset.level,
        });
        if (full.disabled) throw new Error("Full motion control disabled: " + state());
        if (!full.checked) full.click();
        if (canvas.hidden) throw new Error("Full motion did not start: " + state());
    };
"""


@pytest.mark.skipif(os.name != "posix", reason="requires a POSIX mode-600 pairing file")
def test_settings_reveals_terminal_pairing_and_clears_it_on_close(browser, tmp_path):
    _, navigate, evaluate = browser
    navigate("/")
    evaluate(WAIT_FOR_VIEW + """
        const get = (id) => document.getElementById(id);
        const settings = get("btn-config-ia");
        await until(() => settings.onclick);
        settings.click();
        get("settings-tab-terminal").click();
        const pairing = get("terminal-pairing");
        const token = get("terminal-token");
        if (!pairing.hidden || token.value) throw new Error("Token was already visible");
        get("terminal-connect").click();
        await until(() => !pairing.hidden);
        if (!/^[A-Za-z0-9_-]{43}$/.test(token.value)) throw new Error("Invalid pairing token");
        get("ia-cerrar").click();
        await until(() => pairing.hidden && !token.value);
    """)
    assert (tmp_path / "data" / "terminal.json").stat().st_mode & 0o777 == 0o600


def test_settings_tabs_remember_the_selection_and_ai_shortcut_opens_ai(browser):
    _, navigate, evaluate = browser
    evaluate.resize(1000, 800)
    navigate("/#inicio")
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        await until(() => !get("vista-vacia").hidden && get("btn-config-ia").onclick);
        get("btn-config-ia").click();
        const dialog = get("dialogo-ia");
        const tabs = dialog.querySelector('[role="tablist"]');
        if (!dialog.open || tabs.getAttribute("aria-orientation") !== "vertical"
            || getComputedStyle(tabs).flexDirection !== "column") {
            throw new Error("Settings did not open with a sidebar");
        }
        if (get("settings-tab-general").getAttribute("aria-selected") !== "true") {
            throw new Error("Settings did not start in General");
        }
        const components = get("settings-tab-components");
        components.click();
        components.focus();
        if (!get("ajustes-lenguajes").getClientRects().length
            || get("animaciones-ajustes").getClientRects().length) {
            throw new Error("Click did not show only Components");
        }
    """)
    evaluate.press_key("\ue015")  # ArrowDown
    evaluate("""
        const dialog = document.getElementById("dialogo-ia");
        const ai = document.getElementById("settings-tab-ai");
        const visible = [...dialog.querySelectorAll('[role="tabpanel"]')].filter(panel => !panel.hidden);
        const selected = [...dialog.querySelectorAll('[role="tab"]')].filter(tab => tab.tabIndex === 0);
        if (ai.getAttribute("aria-selected") !== "true" || document.activeElement !== ai
            || selected.length !== 1 || selected[0] !== ai
            || visible.length !== 1 || visible[0].id !== ai.getAttribute("aria-controls")) {
            throw new Error("ArrowDown did not activate and focus AI");
        }
        if (!(document.getElementById("ia-prioridad").compareDocumentPosition(
            document.getElementById("ia-tarjetas")) & Node.DOCUMENT_POSITION_FOLLOWING)) {
            throw new Error("Provider cards precede the priority list");
        }
    """)
    evaluate.press_key("\ue013")  # ArrowUp
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        const components = get("settings-tab-components");
        if (document.activeElement !== components || get("settings-panel-components").hidden) {
            throw new Error("ArrowUp did not return to Components");
        }
        get("ia-cerrar").click();
        await pause();
        get("btn-config-ia").click();
        if (get("settings-panel-components").hidden) throw new Error("Settings forgot the selected tab");
        get("ia-cerrar").click();
        await pause();
        get("btn-bienvenida-ia").click();
        if (!get("dialogo-ia").open || get("settings-panel-ai").hidden) {
            throw new Error("The welcome AI shortcut did not open the AI panel");
        }
    """)
    evaluate.resize(650, 800)
    evaluate(WAIT_FOR_VIEW + """
        const tabs = document.querySelector('#dialogo-ia [role="tablist"]');
        await until(() => tabs.getAttribute("aria-orientation") === "horizontal");
        if (getComputedStyle(tabs).flexDirection !== "row") throw new Error("Expected a row of tabs");
    """)


def test_draft_survives_reload_without_local_storage_and_can_be_reset(browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    evaluate(WAIT_FOR_VIEW + """
        await until(() => !document.getElementById("vista-mapa").hidden);
        const response = await fetch("/api/rutas/activa", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ ruta_id: "python-start" }),
        });
        if (!response.ok) throw new Error("Could not activate Python");
        localStorage.setItem("dojo:mesa:python-start:1", "print('old local draft')");
    """)
    navigate("/?draft=migrate#leer=1")
    url = evaluate(WAIT_FOR_VIEW + """
        await until(() => !desk.hidden);
        if (editor().getValue() !== "print('old local draft')" ||
            localStorage.getItem("dojo:mesa:python-start:1") !== null) {
            throw new Error("Legacy draft was not migrated");
        }
        const route = await fetch("/api/rutas/python-start").then(response => response.json());
        const key = "leccion:python-start/" + encodeURIComponent(route.unidades.find(unit => unit.numero === 1).id);
        const url = "/api/borradores/" + encodeURIComponent(key);
        editor().setValue("print(input())");
        input.value = "answer";
        input.dispatchEvent(new Event("input"));
        const stored = await until(async () => {
            const draft = await fetch(url).then(response => response.json());
            return draft?.entrada === "answer" && draft;
        });
        if (stored.codigo !== "print(input())") throw new Error("Wrong server draft");
        localStorage.clear();
        return url;
    """)
    navigate("/?draft=restore#leer=1")
    actual = evaluate(WAIT_FOR_VIEW + """
        await until(() => !desk.hidden);
        const restored = [editor().getValue(), input.value];
        document.getElementById("btn-mesa-reiniciar").click();
        document.getElementById("dialogo-si").click();
        await until(() => document.getElementById("dialogo").hidden);
        const cleared = await fetch(args[0]).then(response => response.json()) === null;
        return [restored, cleared, editor().getValue(), input.value];
    """, url)
    assert actual == [["print(input())", "answer"], True, "", ""]


def test_locked_challenge_lines_survive_edits_draft_and_reset(browser):
    _, navigate, evaluate = browser
    path = "/#reto=py-00-fix-character"
    navigate(path)
    check = """
        const button = document.getElementById("btn-explicar");
        const cm = await until(() => {
            const cm = document.querySelector("#vista-practica .CodeMirror")?.CodeMirror;
            return cm?.getAllMarks().length === 2 && cm;
        });
        const locks = () => cm.getAllMarks().map(mark => mark.find().from.line);
        const at = (line, ch) => ({ line, ch });
    """
    initial, edited = evaluate(WAIT_FOR_VIEW + check + r"""
        const initial = cm.getValue();
        if (button.textContent !== "Explicar reto") throw new Error("Wrong explain label");
        button.click();
        if (!document.getElementById("dialogo-ia").open || document.getElementById("settings-panel-ai").hidden) {
            throw new Error("The challenge AI shortcut did not open the AI panel");
        }
        document.getElementById("dialogo-ia").close();
        if (document.querySelectorAll(".locked-line-icon").length !== 2) throw new Error("Missing locks");
        cm.replaceRange("bad", at(2, 1));
        cm.replaceRange("", at(2, 0), at(3, 0));
        cm.replaceRange("", at(1, cm.getLine(1).length), at(2, 0));
        cm.replaceRange("bad", at(2, cm.getLine(2).length));
        cm.replaceRange("paste", at(0, 0), at(5, 0));
        if (cm.getValue() !== initial) throw new Error("A locked line changed");
        // Insert a duplicate ahead of the locked original, then undo and redo.
        cm.replaceRange(cm.getLine(2) + "\n", at(2, 0));
        cm.undo();
        if (cm.getValue() !== initial || locks().join() !== "2,4") throw new Error("Undo moved the locks");
        cm.redo();
        if (locks().join() !== "3,5") throw new Error("Redo lost the locks");
        cm.replaceRange(")", at(4, cm.getLine(4).length));
        const edited = cm.getValue();
        await until(async () => {
            const draft = await fetch("/api/borradores/reto:py-00-fix-character").then(r => r.json());
            return draft?.codigo === edited;
        });
        return [initial, edited];
    """)
    assert edited != initial
    navigate("/?draft=restore#reto=py-00-fix-character")
    assert evaluate(WAIT_FOR_VIEW + check + """
        if (cm.getValue() !== args[0] || locks().join() !== "3,5") throw new Error("Draft restored the wrong locks");
        document.getElementById("btn-reiniciar").click();
        document.getElementById("dialogo-si").click();
        await until(() => document.getElementById("dialogo").hidden);
        return [cm.getValue(), locks(), document.querySelectorAll(".locked-line-icon").length];
    """, edited) == [initial, [2, 4], 2]

    # Drafts from before the challenge gained locks have no marker positions.
    evaluate(r"""
        const response = await fetch("/api/borradores/reto:py-00-fix-character", {
            method: "PUT", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ codigo: 'print("my draft")\nprint("Go")\n' }),
        });
        if (!response.ok) throw new Error("Could not store the earlier draft");
    """)
    navigate("/?draft=legacy#reto=py-00-fix-character")
    assert evaluate(WAIT_FOR_VIEW + check + """
        return [cm.getValue(), locks()];
    """) == ['print("my draft")\nprint("Ready")\nprint("Go")\n', [1, 2]]


@pytest.mark.parametrize("card,position,title,link,model", [
    ("gemini", 0, "Gratis con tu cuenta de Google", "https://aistudio.google.com/apikey", "gemini-4-hydrogen"),
    ("groq", 1, "Gratis y rápido: Groq", "https://console.groq.com/keys", "openai/gpt-oss-20b"),
])
def test_free_api_cards_are_ordered_and_save_before_testing(browser, card, position, title, link, model):
    _, navigate, evaluate = browser
    navigate("/")
    result = evaluate("""
        const [name, position, model] = args;
        const wait = async (predicate) => {
            for (let i = 0; i < 200; i++) {
                if (predicate()) return;
                await new Promise(resolve => setTimeout(resolve, 25));
            }
            throw new Error("AI wizard did not reach the expected state");
        };
        await wait(() => document.getElementById("btn-bienvenida-ia").onclick);
        const fetchActual = window.fetch;
        const posts = [];
        window.fetch = async (url, options) => {
            const target = new URL(url, location.origin);
            const path = target.pathname;
            if (path === "/api/ia" && options?.method === "POST") {
                posts.push([path, JSON.parse(options.body)]);
                // The test server keeps its data in a temporary folder.
                return fetchActual(url, options);
            }
            if (path === "/api/estado" && posts.length) {
                const state = await fetchActual(url, options).then(response => response.json());
                return new Response(JSON.stringify({ ...state, ia: { proveedor: name + "_api", disponible: true } }));
            }
            if (path === "/api/ia/probar" && options?.method === "POST") {
                posts.push([path, target.searchParams.get("proveedor")]);
                return new Response(JSON.stringify({ ok: true }));
            }
            return fetchActual(url, options);
        };
        document.getElementById("btn-bienvenida-ia").click();
        const card = document.getElementById("ia-tarjetas").children[position];
        const link = card.querySelector("a");
        const picker = card.querySelector("select");
        await wait(() => !picker.disabled && picker.options.length);
        const defaultModel = picker.value;
        picker.value = model;
        picker.dispatchEvent(new Event("change"));
        const input = card.querySelector("#ia-clave-" + name);
        input.value = "test-dojo-key";
        card.querySelector("form").requestSubmit();
        await wait(() => document.getElementById("ia-estado-" + name).textContent === "El proveedor respondió OK.");
        return {
            card: card.id, title: card.querySelector("h3").textContent,
            link: link.href, target: link.target, input: input.value,
            defaultModel, posts,
        };
    """, card, position, model)
    assert result == {
        "card": f"ia-tarjeta-{card}", "title": title, "link": link, "target": "_blank", "input": "",
        "defaultModel": "openai/gpt-oss-120b" if card == "groq" else model,
        "posts": [["/api/ia", {"proveedor": card + "_api", "agregar": True, "clave": "test-dojo-key", "modelo": model}],
                  ["/api/ia/probar", card + "_api"]],
    }


def test_openrouter_custom_model_and_keyboard_provider_priority(browser):
    _, navigate, evaluate = browser
    navigate("/")
    result = evaluate(WAIT_FOR_VIEW + """
        const get = (id) => document.getElementById(id);
        await until(() => get("btn-bienvenida-ia").onclick);
        await fetch("/api/ia", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ proveedor: "groq_api", clave: "test-dojo-groq", agregar: true }),
        });
        get("btn-bienvenida-ia").click();
        await until(() => !get("ia-guardar").disabled);
        const provider = get("ia-proveedor");
        provider.value = "openrouter_api";
        provider.dispatchEvent(new Event("change"));
        const picker = get("ia-modelo");
        const before = [picker.value, get("ia-cupo-openrouter").textContent, get("ia-cupo-openrouter").hidden];
        picker.value = "";
        picker.dispatchEvent(new Event("change"));
        get("ia-modelo-id").value = "vendor/custom-model:free";
        get("ia-clave").value = "test-dojo-openrouter-key";
        get("form-ia").requestSubmit();
        const up = await until(() => {
            const button = get("ai-priority-openrouter_api-up");
            return button && !button.disabled && button;
        });
        for (const selector of ["input", "button:first-of-type", "button:last-of-type"]) {
            const positions = [...get("ia-prioridad").querySelectorAll(selector)]
                .map(control => Math.round(control.getBoundingClientRect().x));
            if (new Set(positions).size !== 1) throw new Error("Priority controls are not aligned");
        }
        up.focus();
        return [...before, get("ia-modelo-id").value, document.activeElement.id, get("ia-destinatarios").textContent];
    """)
    assert result[:5] == ["openrouter/free", "50 peticiones gratis al día", False,
                         "vendor/custom-model:free", "ai-priority-openrouter_api-up"]
    assert "Groq → OpenRouter" in result[5]
    for key in ("\ue007", " "):
        evaluate.press_key(key)
        focused = evaluate(WAIT_FOR_VIEW + """
            const get = (id) => document.getElementById(id);
            await until(() => get("ai-priority-openrouter_api-up")?.disabled
                && document.activeElement.id === "ai-priority-openrouter_api-toggle");
            return document.activeElement.id;
        """)
        assert focused == "ai-priority-openrouter_api-toggle"
    priority = evaluate("""
        const settings = await fetch("/api/ia").then(response => response.json());
        return settings.prioridad;
    """)
    assert priority[:2] == [{"proveedor": "openrouter_api", "activo": False},
                            {"proveedor": "groq_api", "activo": True}]
    assert all(not entry["activo"] for entry in priority[2:])


@pytest.mark.parametrize("browser", ["python-download"], indirect=True)
def test_python_route_download_runs_a_challenge_and_can_remove_cache(browser, browser_data):
    _, navigate, evaluate = browser
    navigate("/")
    challenge_id, output = evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        const language = get("entorno-python");
        const offer = get("dialogo-descarga-lenguaje");
        const status = () => fetch("/api/python-wasm").then(response => response.json());
        await until(() => language.querySelector("button")?.textContent.includes("15,2 MB"));
        if ((await status()).estado !== "downloadable") throw new Error("Python is already installed");
        get("btn-probar-reto").click();
        await until(() => offer.open);
        if (!get("vista-practica").hidden) throw new Error("Challenge opened before consent");
        offer.querySelector("[data-download]").click();
        await until(() => !offer.open && !get("vista-practica").hidden && !get("btn-run").disabled);
        if ((await status()).estado !== "available") throw new Error("Python cache missing");
        const id = decodeURIComponent(location.hash.slice("#reto=".length));
        get("vista-practica").querySelector(".CodeMirror").CodeMirror.setValue("print('offline')");
        get("btn-run").click();
        await until(() => !get("btn-run").disabled);
        const output = get("salida-tuya").textContent;

        get("btn-config-ia").click();
        get("settings-tab-components").click();
        const settings = get("ajustes-lenguajes");
        const row = () => [...settings.children].find(item => item.querySelector("dt")?.textContent === "Python");
        await until(() => row()?.textContent.includes("15,2 MB en caché"));
        let confirm = false;
        window.confirm = () => confirm;
        row().querySelector("button").click();
        if ((await status()).estado !== "available") throw new Error("Cache removed without consent");
        confirm = true;
        row().querySelector("button").click();
        await until(async () => (await status()).estado === "downloadable" && get("btn-run").disabled);
        return [id, output];
    """)
    assert challenge_id in cargar_retos(EXAMPLES / "retos")
    assert "offline" in output
    assert not (browser_data / "python-wasm").exists()


def test_python_run_fetch_and_jedi_in_the_browser(browser):
    origin, navigate, evaluate = browser
    navigate("/")
    probe = f"""
import asyncio
import builtins
from js import fetch

builtins._dojo_test_fetch = dict()

async def check(url):
    try:
        response = await fetch(url)
        builtins._dojo_test_fetch[url] = str(response.status)
    except Exception:
        builtins._dojo_test_fetch[url] = "blocked"

for url in ({origin + '/api/rutas'!r}, "/api/rutas"):
    asyncio.ensure_future(check(url))
print(input())
"""
    result = evaluate(r"""
        const { Runner, Completador } = await import("/dist/runners/python.js");
        const runner = new Runner(() => {});
        const completion = new Completador();
        try {
            await runner.promesaListo;
            const run = await runner.correr(args[0], ["normal"]);
            let check;
            for (let i = 0; i < 30; i++) {
                check = await runner.correr(args[1], []);
                if (check.salida.includes("blocked") && check.salida.includes("403")) break;
                await new Promise(resolve => setTimeout(resolve, 100));
            }
            const candidates = await completion.completar("xs = [1]\nxs.ap", 2, 5);
            return { run, check, candidates };
        } finally {
            runner.detener();
            completion.detener();
        }
    """, probe,
        "import builtins, json\nprint(json.dumps(builtins._dojo_test_fetch))")
    assert result["run"]["salida"] == "normal\n", result
    outcomes = json.loads(result["check"]["salida"])
    assert outcomes.pop("/api/rutas", None) == "403"
    # Safari can leave the CSP-blocked fetch pending past the bounded polling window.
    blocked = outcomes.pop(origin + "/api/rutas", "pending")
    assert blocked == "blocked" or (WEBKIT and blocked == "pending"), blocked
    assert not outcomes, outcomes
    assert any(item["nombre"] == "append" for item in result["candidates"])


def test_python_console_keeps_variables_and_matches_the_terminal(browser):
    _, navigate, evaluate = browser
    navigate("/")
    result = evaluate(r"""
        const { Runner } = await import("/dist/runners/python.js");
        const runner = new Runner(() => {});
        const lines = [
            "int(7.7)", "int(7.7) + 1", "x = 5", "x * 2", "_", "print('hola')", "'hola'",
            "def f(a):", "    return a * 3", "", "f(2)", "1/0", "input()", "exit()", "x",
        ];
        try {
            await runner.promesaListo;
            const console = [];
            for (const line of lines) {
                const r = await runner.consola(line);
                console.push([r.estado, r.salida, r.valor, r.error.trim().split("\n").at(-1) || ""]);
            }
            const program = await runner.correr("print(x)", []);
            const stillThere = (await runner.consola("x")).valor;
            await runner.reiniciarConsola();
            const afterRestart = (await runner.consola("x")).error.trim().split("\n").at(-1);
            await runner.consola("y = 1");
            const open = (await runner.consola("while True: pass")).estado;
            const timeout = await runner.consola("");
            await runner.promesaListo;
            const afterTimeout = (await runner.consola("y")).error.trim().split("\n").at(-1);
            return { console, program: program.error.trim().split("\n").at(-1), stillThere, afterRestart,
                open, timeout: timeout.reiniciada === true, afterTimeout };
        } finally {
            runner.detener();
        }
    """)
    no_input = "RuntimeError: input() no funciona en la consola. Usa la pestaña Programa y escribe los datos en su caja."
    assert result == {
        "console": [
            ["completo", "", "7", ""],
            ["completo", "", "8", ""],
            ["completo", "", "", ""],
            ["completo", "", "10", ""],
            ["completo", "", "10", ""],
            ["completo", "hola\n", "", ""],
            ["completo", "", "'hola'", ""],
            ["incompleto", "", "", ""],
            ["incompleto", "", "", ""],
            ["completo", "", "", ""],
            ["completo", "", "6", ""],
            ["completo", "", "", "ZeroDivisionError: division by zero"],
            ["completo", "", "", no_input],
            ["completo", "", "", ""],
            ["completo", "", "5", ""],
        ],
        "program": "NameError: name 'x' is not defined",
        "stillThere": "5",
        "afterRestart": "NameError: name 'x' is not defined",
        "open": "incompleto",
        "timeout": True,
        "afterTimeout": "NameError: name 'y' is not defined",
    }


def test_python_console_tab_in_the_practice_desk(browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    actual = evaluate(r"""
        const until = async (predicate) => {
            const deadline = Date.now() + 45_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + document.title);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        const byId = (id) => document.getElementById(id);
        const routeSelect = byId("selector-ruta");
        await until(() => !byId("vista-mapa").hidden);
        if (routeSelect.value !== "python-start") {
            routeSelect.value = "python-start";
            routeSelect.dispatchEvent(new Event("change"));
        }
        await until(() => byId("mapa-titulo").textContent === "Python desde cero");
        byId("mapa-unidades").querySelector('details[data-numero="1"] summary').click();
        [...byId("mapa-unidades").querySelectorAll('.unidad[data-numero="1"] button')]
            .find((button) => button.textContent.includes("Leer y practicar")).click();
        await until(() => !byId("vista-lector").hidden && !byId("btn-mesa-run").disabled);
        const tabsShown = !byId("mesa-modos").hidden;
        byId("mesa-modo-consola").click();
        const input = byId("consola-entrada");
        const log = byId("consola-registro");
        const switched = byId("mesa-programa").hidden && !byId("mesa-consola").hidden;
        await until(() => !input.disabled);
        const enter = () => input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));
        input.value = "int(7.7)\nfor i in range(2):\n    print(i)\n";
        enter();
        await until(() => !input.disabled && log.textContent.endsWith("1\n"));
        const text = log.textContent;
        input.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowUp", bubbles: true }));
        const recalled = input.value;
        input.value = "";
        byId("btn-consola-limpiar").click();
        const cleared = log.textContent === "";
        byId("mesa-modo-programa").click();
        return { tabsShown, switched, text, recalled, cleared,
            back: !byId("mesa-programa").hidden && byId("mesa-consola").hidden,
            label: byId("mesa-entrada-etiqueta").textContent };
    """)
    assert actual == {
        "tabsShown": True,
        "switched": True,
        "text": ">>> int(7.7)\n7\n>>> for i in range(2):\n...     print(i)\n... \n0\n1\n",
        "recalled": "    print(i)",
        "cleared": True,
        "back": True,
        "label": "Datos para input(), uno por línea (opcional: si faltan, se te pedirán al ejecutar)",
    }


@pytest.mark.skipif(WEBKIT, reason="Uses Chromium DevTools to fake a modest computer")
def test_modest_computer_starts_without_animations(browser):
    _, navigate, evaluate = browser
    evaluate.cdp("Page.addScriptToEvaluateOnNewDocument", source="""
        Object.defineProperty(Navigator.prototype, "hardwareConcurrency", { get: () => 2 });
    """)
    navigate("/")
    state = evaluate(WAIT_FOR_VIEW + """
        const notice = document.getElementById("aviso-animaciones");
        await until(() => document.documentElement.dataset.animaciones && !notice.hidden && notice.textContent.includes("modesto"));
        return { animations: document.documentElement.dataset.animaciones, notice: notice.textContent,
                 toggle: document.getElementById("animaciones-ajustes").checked };
    """)
    assert state == {"animations": "false", "toggle": False,
                     "notice": "Animaciones apagadas porque este equipo parece modesto. Puedes activarlas en Ajustes."}

def test_study_goal_archives_the_rest_of_the_route(browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    state = evaluate(WAIT_FOR_VIEW + """
        const get = (id) => document.getElementById(id);
        await until(() => !get("vista-mapa").hidden && get("mapa-meta").options.length > 2);
        const goal = get("mapa-meta");
        const total = document.querySelectorAll("#mapa-unidades details.unidad-caja").length;
        goal.value = goal.options[2].value;
        goal.dispatchEvent(new Event("change"));
        await until(() => document.querySelector(".fuera-meta"));
        const archive = document.querySelector(".fuera-meta");
        const inside = document.querySelectorAll("#mapa-unidades > .unidad").length;
        const result = { total, inside, archived: archive.querySelectorAll(".unidad").length,
                         open: archive.open, label: archive.querySelector("summary").textContent,
                         count: get("mapa-cuenta").textContent };
        goal.value = "";
        goal.dispatchEvent(new Event("change"));
        await until(() => !document.querySelector(".fuera-meta"));
        return result;
    """)
    assert state["inside"] == 2 and state["archived"] == state["total"] - 2 and not state["open"]
    assert state["label"] == f"{state['total'] - 2} unidades fuera de tu meta"
    assert state["count"].startswith("0 de 2 unidades hechas"), state

def test_python_console_follows_the_learner_into_practice(browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    actual = evaluate(r"""
        const until = async (predicate) => {
            const deadline = Date.now() + 45_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + document.title);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        const byId = (id) => document.getElementById(id);
        const routeSelect = byId("selector-ruta");
        await until(() => !byId("vista-mapa").hidden);
        if (routeSelect.value !== "python-start") {
            routeSelect.value = "python-start";
            routeSelect.dispatchEvent(new Event("change"));
        }
        await until(() => byId("mapa-titulo").textContent === "Python desde cero");
        byId("mapa-unidades").querySelector('details[data-numero="1"] summary').click();
        [...byId("mapa-unidades").querySelectorAll('.unidad[data-numero="1"] button')]
            .find((button) => button.textContent.includes("Leer y practicar")).click();
        await until(() => !byId("vista-lector").hidden && !byId("btn-mesa-run").disabled);
        const input = byId("consola-entrada");
        const log = byId("consola-registro");
        const enter = () => input.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));
        byId("mesa-modo-consola").click();
        await until(() => !input.disabled);
        input.value = "x = 5";
        enter();
        await until(() => !input.disabled && log.textContent.includes(">>> x = 5"));

        byId("lector-retos").querySelector(".reto-enlace").click();
        await until(() => !byId("vista-practica").hidden && !byId("btn-run").disabled);
        const tab = byId("pestana-consola");
        const tabShown = !tab.hidden;
        tab.click();
        const inPractice = byId("panel-consola").contains(log) && !byId("panel-consola").hidden
            && byId("panel-resultado").hidden;
        const focused = document.activeElement === input;
        const kept = log.textContent;
        input.value = "x * 2";
        enter();
        await until(() => !input.disabled && log.textContent.endsWith("10\n"));
        const practiceLog = log.textContent;
        byId("btn-run").click();
        await until(() => !byId("btn-run").disabled && !byId("panel-resultado").hidden);
        const runShowsResult = byId("panel-consola").hidden;

        byId("btn-leer").click();
        await until(() => !byId("vista-lector").hidden);
        return { tabShown, inPractice, focused, kept, practiceLog, runShowsResult,
            backInRead: byId("mesa-consola").contains(log) && log.textContent === practiceLog,
            copies: document.querySelectorAll("#consola-registro").length };
    """)
    assert actual == {
        "tabShown": True,
        "inPractice": True,
        "focused": True,
        "kept": ">>> x = 5\n",
        "practiceLog": ">>> x = 5\n>>> x * 2\n10\n",
        "runShowsResult": True,
        "backInRead": True,
        "copies": 1,
    }


@native_rust
def test_rust_challenge_passes_through_the_run_button(browser):
    _, navigate, evaluate = browser
    challenge = cargar_retos(EXAMPLES / "retos")["rs-02-card-allocation"]
    navigate("/#reto=" + challenge["id"])
    status = evaluate("""
        const until = async (predicate, deadline) => {
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout en " + document.title);
                await new Promise(resolve => setTimeout(resolve, 50));
            }
        };
        const run = document.getElementById("btn-run");
        const status = document.getElementById("estado-run");
        await until(() => !run.disabled && !document.getElementById("vista-practica").hidden,
            Date.now() + 45_000);
        document.querySelector("#vista-practica .CodeMirror").CodeMirror.setValue(args[0]);
        run.click();
        await until(() => !run.disabled, Date.now() + 40_000);
        return status.textContent + " " + document.getElementById("error").textContent;
    """, challenge["solucion"])
    count = len(challenge["casos"])
    assert f"Correcto ({count}/{count} casos)" in status, status


@pytest.mark.parametrize("language, initial_output", [
    ("python", "Stage\n\nLights ready"),
    pytest.param("rust", "A\nB", marks=native_rust),
])
def test_lesson_run_and_language_switch_keep_the_draft(browser, language, initial_output):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    actual = evaluate(r"""
        const until = async (predicate) => {
            const deadline = Date.now() + 45_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + document.title);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        const byId = (id) => document.getElementById(id);
        const route = args[0] + "-start";
        const routeSelect = byId("selector-ruta");
        await until(() => !byId("vista-mapa").hidden);
        if (routeSelect.value !== route) {
            routeSelect.value = route;
            routeSelect.dispatchEvent(new Event("change"));
        }
        await until(() => byId("mapa-titulo").textContent ===
            (args[0] === "rust" ? "Rust desde cero" : "Python desde cero"));
        byId("mapa-unidades").querySelector('details[data-numero="1"] summary').click();
        const read = [...byId("mapa-unidades").querySelectorAll('.unidad[data-numero="1"] button')]
            .find((button) => button.textContent.includes("Leer y practicar"));
        read.click();
        const lesson = byId("lector-leccion");
        const run = byId("btn-mesa-run");
        await until(() => !byId("vista-lector").hidden && !run.disabled &&
            lesson.querySelector("[data-run-example]") &&
            byId("estado-mesa-run").textContent.startsWith(args[0] === "rust" ? "Rust " : "Python "));
        const sections = byId("lector-seccion");
        const sectionCount = sections.options.length;
        const startsInSpanish = lesson.textContent.includes("Errores típicos");
        const example = lesson.querySelector("[data-run-example]");
        example.nextElementSibling.click();
        const editor = byId("vista-lector").querySelector(".CodeMirror").CodeMirror;
        const copied = editor.getValue() === example.textContent;
        run.click();
        await until(() => !run.disabled);
        const output = byId("mesa-salida").textContent.trim();
        const response = await fetch(`/api/rutas/${route}/unidades/1`, {
            method: "POST", headers: { "Content-Type": "application/json" }, body: '{"estado":"hecha"}',
        });
        editor.setValue(editor.getValue() + "\n");
        const draft = editor.getValue();
        const hash = location.hash;
        const picker = byId("selector-idioma");
        picker.value = "en";
        picker.dispatchEvent(new Event("change"));
        await until(() => !picker.disabled && document.documentElement.lang === "en");
        const map = await (await fetch("/api/rutas/" + route)).json();
        return {
            copied, sectionCount, output, progress: response.ok && map.unidades.find(unit => unit.numero === 1).estado,
            translated: startsInSpanish && lesson.textContent.includes("Common errors"),
            draftKept: editor.getValue() === draft,
            hashKept: hash === location.hash && !byId("vista-lector").hidden,
        };
    """, language)
    assert actual == {
        "copied": True, "sectionCount": 7, "output": initial_output, "progress": "hecha",
        "translated": True, "draftKept": True, "hashKept": True,
    }


def test_first_visit_welcome_and_continue_are_connected(browser):
    _, navigate, evaluate = browser
    navigate("/")
    actual = evaluate("""
        const byId = id => document.getElementById(id);
        const until = async (predicate) => {
            const deadline = Date.now() + 45_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + document.title);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        await until(() => !byId("vista-vacia").hidden && !byId("entorno-componentes").hidden);
        const ai = byId("entorno-ia").textContent;
        document.dispatchEvent(new KeyboardEvent("keydown", { key: "?", cancelable: true }));
        const shortcuts = byId("dialogo-atajos").open;
        byId("dialogo-atajos").querySelector('button[data-i18n="aiClose"]').click();
        await until(() => !byId("dialogo-atajos").open);
        byId("btn-probar-reto").click();
        await until(() => !byId("vista-practica").hidden);
        const practice = byId("selector").value && byId("btn-practicar").getAttribute("aria-current");
        byId("btn-mapa").click();
        for (const number of [0, 1]) {
            const response = await fetch(`/api/rutas/python-start/unidades/${number}`, {
                method: "POST", headers: { "Content-Type": "application/json" }, body: '{"estado":"hecha"}',
            });
            if (!response.ok) throw new Error("Could not record progress for unit " + number);
        }
        return { ai, shortcuts, practice };
    """)
    assert actual == {"ai": "Sin configurar", "shortcuts": True, "practice": "page"}
    navigate("/?case=continue#mapa")
    assert evaluate("""
        const map = document.getElementById("vista-mapa");
        const until = async (predicate) => {
            const deadline = Date.now() + 45_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + document.title);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        await until(() => !map.hidden);
        document.getElementById("btn-continuar").click();
        await until(() => !document.getElementById("vista-lector").hidden);
        return location.hash;
    """) == "#leer=2"


@pytest.mark.parametrize("browser_data", [False], indirect=True)
def test_walkthrough_keyboard_skip_reopen_and_animation_persistence(browser):
    _, navigate, evaluate = browser
    navigate("/")
    evaluate(WAIT_FOR_VIEW + """
        const tour = document.getElementById("dialogo-recorrido");
        await until(() => tour.open && tour.dataset.step === "1");
        if (!tour.contains(document.activeElement)) throw new Error("Focus escaped tour");
        if (document.getElementById("recorrido-idioma").hidden) throw new Error("The tour does not start with the language");
    """)

    for key in ("\ue014", "\ue012", "\ue007"):  # Right, Left, Enter
        evaluate.press_key(key)
    assert evaluate('return document.getElementById("dialogo-recorrido").dataset.step;') == "2"
    evaluate("""
        window._dojoKeys = [];
        document.addEventListener("keydown", (event) => window._dojoKeys.push(
            [event.key, event.code, event.shiftKey, document.activeElement.id || document.activeElement.tagName]), true);
    """)
    evaluate.press_key("\ue004", modifier="\ue008")  # Shift+Tab
    focused = evaluate("return [document.activeElement.id, window._dojoKeys];")
    assert focused[0] == "recorrido-siguiente", focused
    evaluate.press_key("\ue004")  # Tab
    assert evaluate("return document.activeElement.id;") == "recorrido-saltar"
    evaluate.press_key("\ue00c")  # Escape
    evaluate(WAIT_FOR_VIEW + """
        await until(() => !document.getElementById("dialogo-recorrido").open);
        const profile = await fetch("/api/perfil").then(response => response.json());
        if (!profile.recorrido_visto) throw new Error("Escape did not save progress");
    """)

    navigate("/?reloaded")
    evaluate(WAIT_FOR_VIEW + FORCE_FULL_MOTION + """
        const get = id => document.getElementById(id);
        const dialog = get("dialogo-recorrido");
        await until(() => !get("vista-vacia").hidden);
        if (dialog.open) throw new Error("Tour reopened after skipping");
        forceFullMotion();
        get("btn-atajos").click();
        get("btn-recorrido").click();
        if (!dialog.open || dialog.dataset.step !== "1") throw new Error("Tour did not reopen");
        for (let i = 0; i < 5; i++) get("recorrido-siguiente").click();
        const canvas = get("ambiente");
        if (canvas.hidden) throw new Error("Missing live preview");
        const raf = window.requestAnimationFrame.bind(window);
        const cancel = window.cancelAnimationFrame.bind(window);
        const pending = new Set();
        let requests = 0;
        let scheduled;
        const nextFrame = new Promise(resolve => { scheduled = resolve; });
        window.requestAnimationFrame = callback => {
            requests++;
            const id = raf(time => {
                pending.delete(id);
                callback(time);
            });
            pending.add(id);
            scheduled();
            return id;
        };
        window.cancelAnimationFrame = id => {
            pending.delete(id);
            cancel(id);
        };
        await Promise.race([
            nextFrame,
            new Promise((_, reject) => setTimeout(() => reject(new Error("No ambient frame")), 4000)),
        ]);
        Object.defineProperty(document, "hidden", {value: true, configurable: true});
        document.dispatchEvent(new Event("visibilitychange"));
        if (!canvas.hidden || pending.size) throw new Error("Hidden tab left a frame scheduled");
        delete document.hidden;
        document.dispatchEvent(new Event("visibilitychange"));
        if (pending.size !== 1) throw new Error("Visible tab did not restart effects");
        get("recorrido-siguiente").click();
        await until(() => !dialog.open);
        get("btn-config-ia").click();
        get("settings-tab-general").click();
        get("animaciones-ajustes").click();
        if (!canvas.hidden || pending.size) throw new Error("Disabled motion left a frame scheduled");
        const afterDisable = requests;
        await new Promise(resolve => setTimeout(resolve, 120));
        if (requests !== afterDisable) throw new Error("A deferred frame restarted disabled motion");
        await until(async () => !(await fetch("/api/perfil").then(r => r.json())).animaciones);
    """)

    navigate("/?animations=disabled")
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        await until(() => !get("vista-vacia").hidden);
        get("btn-config-ia").click();
        get("settings-tab-general").click();
        const toggle = get("animaciones-ajustes");
        if (toggle.checked || !get("ambiente").hidden || get("dialogo-recorrido").open) {
            throw new Error("Preferences did not persist");
        }
        toggle.click();
        await until(async () => (await fetch("/api/perfil").then(r => r.json())).animaciones);
    """)
    # WebDriver has no standard command to override the OS motion preference.
    if not WEBKIT:
        evaluate.cdp("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
        evaluate(WAIT_FOR_VIEW + """
            const canvas = document.getElementById("ambiente");
            const toggle = document.getElementById("animaciones-ajustes");
            await until(() => toggle.disabled);
            if (!canvas.hidden || toggle.checked) throw new Error("System motion preference did not win");
            if (!(await fetch("/api/perfil").then(r => r.json())).animaciones) {
                throw new Error("System preference overwrote the saved toggle");
            }
        """)
    evaluate("""
        const get = id => document.getElementById(id);
        get("dialogo-ia").close();
        get("btn-atajos").click();
        get("btn-recorrido").click();
        get("recorrido-saltar").click();
        await new Promise(resolve => setTimeout(resolve, 0));
        if (get("dialogo-recorrido").open) throw new Error("Skip button did not close tour");
    """)


def test_logo_opens_welcome_and_history_restores_the_map(browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        const logo = get("btn-inicio");
        await until(() => !get("vista-mapa").hidden && logo.onclick);
        if (!(logo instanceof HTMLButtonElement) || logo.getAttribute("aria-label") !== "Dojo: abrir la bienvenida") {
            throw new Error("The logo is missing its accessible welcome action");
        }
        logo.click();
        await until(() => !get("vista-vacia").hidden && !get("entorno-componentes").hidden);
        // Preferences are kept by the server (the desktop app loses localStorage).
        const visited = await until(async () => (await (await fetch("/api/almacen")).json()).valores.visited);
        if (location.hash !== "#inicio" || visited !== "yes" || localStorage.getItem("dojo:visited") !== null) {
            throw new Error("Welcome changed visit history");
        }
        history.back();
        await until(() => location.hash === "#mapa" && !get("vista-mapa").hidden);
        history.forward();
        await until(() => location.hash === "#inicio" && !get("vista-vacia").hidden);
    """)
    navigate("/?reload=welcome#inicio")
    evaluate(WAIT_FOR_VIEW + """
        await until(() => !document.getElementById("vista-vacia").hidden);
    """)


def test_old_browser_data_moves_to_the_server_once(browser):
    # Chats and preferences used to live in localStorage, which the desktop app
    # loses on every start. An older Dojo's data is moved to the server once.
    _, navigate, evaluate = browser
    navigate("/#mapa")
    evaluate(WAIT_FOR_VIEW + """
        await until(() => !document.getElementById("vista-mapa").hidden);
        localStorage.setItem("dojo:chat:reto-viejo", JSON.stringify([{ rol: "alumno", texto: "pregunta vieja" }]));
        localStorage.setItem("dojo:autocompletar", "no");
        localStorage.setItem("dojo:mesa:python-start:1", "print('draft stays for the drafts module')");
        // The mark is per browser: each browser profile moves its own data.
        localStorage.removeItem("dojo:almacen-movido");
    """)
    navigate("/?reload=store#mapa")
    moved = evaluate(WAIT_FOR_VIEW + """
        await until(() => !document.getElementById("vista-mapa").hidden);
        const get = async (key) => (await (await fetch("/api/almacen/" + encodeURIComponent(key))).json()).valor;
        await until(() => localStorage.getItem("dojo:almacen-movido") === "yes");
        return [await get("chat:reto-viejo"), await get("autocompletar"), await get("mesa:python-start:1")];
    """)
    assert moved == ['[{"rol":"alumno","texto":"pregunta vieja"}]', "no", None]
    # Without the browser copy the preference still holds.
    evaluate("localStorage.clear(); return 1;")
    navigate("/?reload=store2#mapa")
    kept = evaluate(WAIT_FOR_VIEW + """
        await until(() => !document.getElementById("vista-mapa").hidden);
        return (await (await fetch("/api/almacen")).json()).valores.autocompletar;
    """)
    assert kept == "no"


def test_spaced_review_asks_due_cards_and_grades_them(browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        await until(() => !get("vista-mapa").hidden);
        const { activa } = await (await fetch("/api/rutas")).json();
        const post = (body) => fetch(`/api/rutas/${encodeURIComponent(activa)}/tarjetas`, {
            method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
        await post({ ejercicio: { tipo: "numerico", enunciado: "¿Cuánto es $2 + 2$?", pista: "suma", solucion: "4",
                                  respuesta: 4, unidad: "", tolerancia: 1 } });
        await post({ frente: "¿Qué mide $v$?", reverso: "La **velocidad**." });
    """)
    navigate("/?reload=review#mapa")
    result = evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        await until(() => !get("vista-mapa").hidden);
        const { activa } = await (await fetch("/api/rutas")).json();
        const button = await until(() => !get("btn-repaso").hidden && get("btn-repaso"));
        const label = button.textContent;
        button.click();
        const dialog = get("dialogo-repaso");
        await until(() => dialog.open && get("repaso-tarjeta").children.length);
        const seen = [];
        for (let round = 0; round < 2; round++) {
            const box = get("repaso-tarjeta");
            if (box.querySelector("input")) {
                seen.push("exercise");
                box.querySelector("input").value = "4";
                [...box.querySelectorAll("button")].find(b => b.textContent === "Comprobar").click();
                await until(() => !get("repaso-notas").hidden);
                const suggested = get("repaso-notas").querySelector(".btn-run").dataset.nota;
                seen.push("suggested " + suggested);
                get("repaso-notas").querySelector('[data-nota="3"]').click();
            } else {
                seen.push("question:" + (box.querySelector(".msg-texto .katex") !== null));
                [...box.querySelectorAll("button")].find(b => b.textContent === "Ver respuesta").click();
                await until(() => !get("repaso-notas").hidden);
                seen.push("back:" + box.querySelector(".tarjeta-reverso strong")?.textContent);
                // Key 4: easy.
                dialog.dispatchEvent(new KeyboardEvent("keydown", { key: "4", bubbles: true }));
            }
            await until(() => get("repaso-notas").hidden);
        }
        const done = await until(() => get("repaso-cuenta").textContent.startsWith("Repaso hecho") && get("repaso-cuenta").textContent);
        // Practice exam: both cards, one missed. The miss is due again today and listed.
        dialog.querySelector('[data-modo="simulacro"]').click();
        const five = await until(() => [...get("repaso-tarjeta").querySelectorAll("button")].find(b => b.textContent === "5 preguntas"));
        five.click();
        for (let round = 0; round < 2; round++) {
            await until(() => get("repaso-cuenta").textContent.startsWith("Pregunta " + (round + 1)));
            const box = get("repaso-tarjeta");
            if (box.querySelector("input")) {
                box.querySelector("input").value = "9";
                [...box.querySelectorAll("button")].find(b => b.textContent === "Comprobar").click();
                const next = await until(() => [...get("repaso-notas").querySelectorAll("button")].find(b => b.textContent === "Siguiente"));
                next.click();
            } else {
                [...box.querySelectorAll("button")].find(b => b.textContent === "Ver respuesta").click();
                const knew = await until(() => [...get("repaso-notas").querySelectorAll("button")].find(b => b.textContent === "La sabía"));
                knew.click();
            }
        }
        const score = await until(() => get("repaso-cuenta").textContent.startsWith("Nota") && get("repaso-cuenta").textContent);
        const missedNote = get("repaso-tarjeta").querySelector(".nota").textContent;
        dialog.querySelector('[data-modo="errores"]').click();
        const mistakes = await until(() => get("repaso-tarjeta").querySelectorAll(".lista-errores li").length
            && [...get("repaso-tarjeta").querySelectorAll(".lista-errores .nota")].map(n => n.textContent));
        dialog.close();
        const after = await until(() => get("btn-repaso").textContent !== label && get("btn-repaso").textContent);
        const waits = await (await fetch(`/api/rutas/${encodeURIComponent(activa)}/repaso`)).json();
        return { label, seen: seen.sort(), done, due: waits.pendientes, total: waits.total, after, score, missedNote, mistakes };
    """)
    assert result["label"] == "Repasar (2)"
    assert result["seen"] == ["back:velocidad", "exercise", "question:true", "suggested 3"]
    assert result["done"].startswith("Repaso hecho: 2 respuestas.")
    assert (result["due"], result["total"]) == (1, 2)   # the exam miss is due today
    assert result["score"] == "Nota: 1 de 2 (50 %)."
    assert result["missedNote"] == "Lo que fallaste (1) ya está en tu repaso de hoy."
    assert result["mistakes"] == ["Sin capítulo · fallos: 1"]
    # The missed exercise is due again today.
    assert result["after"] == "Repasar (1)"


def test_help_and_settings_have_distinct_controls(browser):
    _, navigate, evaluate = browser
    evaluate.resize(1440, 900)
    navigate("/#mapa")
    evaluate(WAIT_FOR_VIEW + FORCE_FULL_MOTION + """
        const get = id => document.getElementById(id);
        await until(() => !get("vista-mapa").hidden);
        get("btn-atajos").click();
        const help = get("dialogo-atajos");
        if (!help.open || help.querySelector("h2").textContent !== "Ayuda" || help.querySelector("input, #ajustes-lenguajes")
            || get("dialogo-recorrido").querySelector("input")) {
            throw new Error("Help or the walkthrough contains settings");
        }
        help.close();
        get("btn-config-ia").click();
        get("settings-tab-general").click();
        const dialog = get("dialogo-ia");
        const settings = get("animaciones-ajustes");
        if (dialog.querySelector("h2").textContent !== "Ajustes" || get("ajustes-lenguajes").getClientRects().length
            || !get("buscar-actualizaciones").getClientRects().length
            || get("settings-version").textContent !== get("version-dojo").textContent) {
            throw new Error("General should show updates and the version while hiding Components");
        }
        const full = get("animaciones-completas");
        const canvas = get("ambiente");
        if (!dialog.open) throw new Error("Settings did not open");
        forceFullMotion();
        if (!settings.checked) throw new Error("Animations were not enabled in Settings");
        settings.click();
        if (!canvas.hidden || !full.disabled) {
            throw new Error("Settings did not turn off all animation controls");
        }
        await until(() => settings.getAttribute("aria-disabled") === "false");
        if ((await fetch("/api/perfil").then(response => response.json())).animaciones) {
            throw new Error("Settings did not save the animation preference");
        }
        const branch = get("vista-mapa").querySelector(".mapa-sakura");
        if (getComputedStyle(branch).display === "none") {
            throw new Error("Disabling motion hid the static branch");
        }
    """)
    evaluate.resize(700, 900)
    # Only Chromium can emulate the OS preference. Check responsive CSS in every browser.
    if not WEBKIT:
        evaluate.cdp("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        if (args[0]) {
            await until(() => !get("movimiento-ajustes").hidden && get("animaciones-ajustes").disabled);
        }
        await until(() => getComputedStyle(get("vista-mapa").querySelector(".mapa-sakura")).display === "none");
    """, not WEBKIT)


def test_map_and_editor_display_language_names_and_lesson_only(browser):
    _, navigate, evaluate = browser
    navigate("/#reto=cpp-00-hello-dojo")
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        await until(() => !get("vista-practica").hidden);
        if (get("lenguaje-editor").textContent !== "C++") throw new Error("Editor used the language id");
        if (get("btn-run").textContent.trim() !== "Ejecutar") throw new Error("Run button is not translated");
        get("btn-mapa").click();
        await until(() => !get("vista-mapa").hidden);
        if (!get("mapa-fuente").textContent.endsWith(" · C++")) throw new Error("Map used the language id");
        const unit = () => get("mapa-unidades").querySelector('.unidad[data-numero="13"] summary');
        if (!unit().textContent.includes("Solo lección")) throw new Error("Missing Spanish lesson-only label");
        const picker = get("selector-idioma");
        picker.value = "en";
        picker.dispatchEvent(new Event("change"));
        await until(() => !picker.disabled && document.documentElement.lang === "en");
        if (!unit().textContent.includes("Lesson only")) throw new Error("Missing English lesson-only label");
    """)


def test_manually_completed_unit_warns_about_pending_challenges(browser):
    _, navigate, evaluate = browser
    navigate("/#reto=py-01-museum-door")
    evaluate(WAIT_FOR_VIEW + """
        const get = id => document.getElementById(id);
        const unit = () => get("mapa-unidades").querySelector('.unidad[data-numero="1"]');
        const warning = () => unit()?.querySelector(".unidad-retos-pendientes");
        await until(() => !get("vista-practica").hidden);
        get("btn-mapa").click();
        await until(() => unit());
        if (warning()) throw new Error("Incomplete unit already shows a warning");
        unit().querySelector("summary").click();
        const select = unit().querySelector("select");
        const total = unit().querySelectorAll(".reto-enlace").length;
        if (total < 2) throw new Error("The test needs a unit with multiple unpassed challenges");
        select.value = "hecha";
        select.dispatchEvent(new Event("change"));
        await until(() => warning()?.textContent === `${total} retos pendientes`);
        const gold = document.createElement("span");
        gold.style.color = "var(--color-gold)";
        document.body.append(gold);
        if (!unit().classList.contains("hecha") || getComputedStyle(warning()).color !== getComputedStyle(gold).color) {
            throw new Error("The completed unit should keep its status and show a gold warning");
        }
        gold.remove();
        const picker = get("selector-idioma");
        picker.value = "en";
        picker.dispatchEvent(new Event("change"));
        await until(() => warning()?.textContent === `${total} pending challenges`);
        const response = await fetch("/api/rutas/python-start");
        const route = await response.json();
        if (route.unidades.find(unit => unit.numero === 1).estado !== "hecha") {
            throw new Error("The manually selected status was not saved");
        }
    """)


@pytest.fixture
def book_catalog(browser_data):
    fixtures = Path(__file__).parent / "fixtures"
    for kind in ("rutas", "retos"):
        shutil.copytree(fixtures / kind, browser_data / kind)


def test_sakura_map_keeps_unit_actions_and_stops_animations_in_work_views(book_catalog, browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    evaluate(WAIT_FOR_VIEW + FORCE_FULL_MOTION + """
        const get = id => document.getElementById(id);
        const select = get("selector-ruta");
        await until(() => !get("vista-mapa").hidden);
        select.value = "python-start";
        select.dispatchEvent(new Event("change"));
        await until(() => get("mapa-titulo").textContent === "Python desde cero");
        get("btn-nueva-ruta").click();
        await until(() => !get("dialogo-ruta").hidden);
        get("ruta-cancelar").click();
        const unit = get("mapa-unidades").querySelector(".unidad.actual");
        unit.querySelector("summary").click();
        if (!unit.querySelector("details").open || !unit.querySelector(".reto-enlace")) {
            throw new Error("Unit did not expand with its challenges");
        }
        const canvas = get("ambiente");
        forceFullMotion();
        const request = window.requestAnimationFrame.bind(window);
        let frames = 0;
        window.requestAnimationFrame = callback => request(time => { frames++; callback(time); });
        const paused = async id => {
            await until(() => !get(id).hidden);
            await new Promise(resolve => setTimeout(resolve, 100));
            const count = frames;
            await new Promise(resolve => setTimeout(resolve, 100));
            if (!canvas.hidden || frames !== count) throw new Error("Effects active in " + id);
        };
        get("btn-continuar").click();
        await paused("vista-lector");
        get("lector-mapa").click();
        await until(() => !canvas.hidden);
        get("mapa-retos-actuales").querySelector("button").click();
        await paused("vista-practica");
        const post = async (path, body) => {
            const result = await fetch(path, {
                method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
            });
            if (!result.ok) throw new Error("HTTP " + result.status);
        };
        await post("/api/intentos", {
            reto_id: "u04-convertir-entradas", casos_ok: 0, casos_total: 1, error: "ValueError: fixture",
        });
        await post("/api/intentos", {reto_id: "u04-convertir-entradas", casos_ok: 1, casos_total: 1});
        select.value = "cuaderno-python";
        select.dispatchEvent(new Event("change"));
        await until(() => get("mapa-titulo").textContent === "Cuaderno de práctica" && !canvas.hidden);
        if (get("mapa-pdf-falta").hidden || !get("mapa-debiles").textContent.includes("ValueError") ||
            !get("mapa-retos-actuales").querySelector(".mapa-chip.hecha")) {
            throw new Error("Missing book warning, weak areas or completed challenge");
        }
    """)


def test_reader_opens_epub_in_an_opaque_sandbox(browser):
    _, navigate, evaluate = browser
    fixture = epub(chapter="""<h1>Numbers</h1><h2 id="drills">Exercises</h2><p>Practice here.</p>
      <script>document.documentElement.dataset.bookScript = "executed";</script>
      <img src="../img/dot.png" alt="One dot">
      <a href="https://example.test/help">Reference</a>""")
    navigate("/#mapa")
    evaluate(
        WAIT_FOR_VIEW + """
        const book = Uint8Array.from(atob(args[0]), char => char.charCodeAt(0));
        const result = await fetch("/api/rutas/libro?formato=epub", { method: "POST", body: book });
        if (!result.ok) throw new Error(await result.text());
        const route = await result.json();
        const active = await fetch("/api/rutas/activa", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ ruta_id: route.id }),
        });
        if (!active.ok) throw new Error(await active.text());
        """,
        base64.b64encode(fixture).decode(),
    )
    navigate("/?read=epub#leer=1")
    chapter_url = evaluate(WAIT_FOR_VIEW + """
        await until(() => !desk.hidden);
        const frame = document.getElementById("lector-libro-html");
        const select = document.getElementById("lector-seccion");
        const links = document.getElementById("lector-enlaces");
        await until(() => frame.src && select.options.length === 2 && !links.hidden);
        if (frame.hidden || frame.getAttribute("sandbox") !== "" ||
            new URL(frame.src).hostname !== "localhost" || frame.contentDocument !== null) {
            throw new Error("Chapter frame is not in an opaque sandbox");
        }
        if (select.options[1].text !== "Exercises" ||
            !links.querySelector("a[rel~=noopener][target=_blank]")) {
            throw new Error("The chapter is missing sections or external links");
        }
        select.value = "0";
        select.dispatchEvent(new Event("change"));
        await until(() => frame.src.endsWith("#section-0"));
        return frame.src;
    """)
    if WEBKIT:
        # Safari WebDriver can hang when injecting a script into this scriptless frame.
        # The parent checks the browser's isolation and navigation. Inspect the served
        # chapter and image over HTTP without running script in the frame.
        with urlopen(chapter_url, timeout=5) as response:
            chapter = response.read().decode()
        assert "<h1>Numbers</h1>" in chapter
        assert "<script" not in chapter and "bookScript" not in chapter
        assert 'src="../assets/0"' in chapter
        with urlopen(urljoin(chapter_url, "../assets/0"), timeout=5) as response:
            assert response.headers.get_content_type() == "image/png"
        return
    actual = evaluate(WAIT_FOR_VIEW + """
        const image = await until(() => document.querySelector("img")?.naturalWidth);
        return [document.querySelector("h1").textContent, image,
                document.documentElement.dataset.bookScript ?? null, document.scripts.length];
    """, frame="#lector-libro-html")
    assert actual == ["Numbers", 1, None, 0]


EXNREF_RUNS = ("exnref",)


@pytest.mark.parametrize("exnref", [
    pytest.param(False, id="legacy", marks=legacy_cpp),
    *(pytest.param(True, id=run) for run in EXNREF_RUNS),
])
def test_cpp_wasm_challenges_pass_through_the_run_button(cpp_cached_data, browser, request, exnref):
    if exnref:
        request.getfixturevalue("cpp_exnref_cached_data")
    _, navigate, evaluate = browser
    challenges = cargar_retos(EXAMPLES / "retos", EXAMPLES / "rutas")
    navigate("/")
    actual = evaluate(r"""
        const realFetch = window.fetch.bind(window);
        window.fetch = (input, options) => {
            if (new URL(input, location.href).pathname === "/api/cpp-wasm") {
                if (options?.method === "POST") throw new Error("Unexpected download");
                return Promise.resolve(Response.json({ estado: "available", assets: args[0] }));
            }
            if (new URL(input, location.href).pathname === "/api/ejecutar") {
                throw new Error("Unexpected native execution");
            }
            return realFetch(input, options);
        };
        const get = id => document.getElementById(id);
        const run = get("btn-run");
        const wait = async condition => {
            const deadline = performance.now() + 35_000;
            while (!condition()) {
                if (performance.now() > deadline) throw new Error(get("estado-python").textContent);
                await new Promise(resolve => setTimeout(resolve, 25));
            }
        };
        await wait(() => !get("vista-vacia").hidden || !get("vista-mapa").hidden);
        const statuses = [];
        for (const [id, source] of args[1]) {
            location.hash = "reto=" + id;
            await wait(() => get("selector").value === id && !run.disabled && !get("vista-practica").hidden);
            document.querySelector("#vista-practica .CodeMirror").CodeMirror.setValue(source);
            const started = performance.now();
            run.click();
            await wait(() => get("btn-cancelar-run").hidden);
            statuses.push({
                status: get("estado-run").textContent + " " + get("error").textContent,
                elapsedMs: Math.round(performance.now() - started),
            });
        }
        const { crearRunner } = await import("/dist/runners/index.js");
        let ready;
        const loaded = new Promise(resolve => { ready = resolve; });
        const runner = await crearRunner("cpp", (_text, state) => {
            if (state) ready(state);
        }, () => "es", false);
        try {
            if (await loaded !== "ok") throw new Error("Could not start C++ WASM");
            const source = [
                "#include <iostream>",
                "static_assert(__cplusplus == 201703L);",
                "int main() { while (std::cin.get() != 'q') {} std::cerr << \"done\\n\"; }",
            ].join("\n");
            const cases = await runner.correrCasos(source, [{entrada:["q"]}, {entrada:[]}, {entrada:["q"]}]);
            const cancelled = runner.correr(source, []).then(() => null, error => error.message);
            await new Promise(resolve => setTimeout(resolve, 100));
            runner.cancelar();
            return { statuses, cases, cancelled: await cancelled };
        } finally {
            runner.detener();
        }
    """, (cpp_wasm.EXNREF_RUNNER_PREFIX if exnref else cpp_wasm.RUNNER_PREFIX) + "assets/", [
        (key, challenges[key]["solucion"]) for key in
        ("cpp-01-ticket", "cpp-08-email-parts", "cpp-12-class-stats")
    ])
    for key, run in zip(("cpp-01-ticket", "cpp-08-email-parts", "cpp-12-class-stats"), actual["statuses"], strict=True):
        count = len(challenges[key]["casos"])
        assert f"Correcto ({count}/{count} casos)" in run["status"], (key, actual["statuses"])
    first, timed_out, last = actual["cases"]
    assert first == last == {"salida": "", "stderr": "done\n", "error": "", "cortada": False}
    assert timed_out["agotado"] and "ejecución" in timed_out["error"], actual
    assert "canceló" in actual["cancelled"]


CPP_EXCEPTION_PROGRAMS = [
    (r"""
        #include <iostream>
        #include <stdexcept>
        int main() {
            try { throw std::runtime_error("dojo"); }
            catch (const std::runtime_error& e) { std::cout << "caught: " << e.what() << '\n'; }
        }
    """, [], "caught: dojo\n"),
    (r"""
        #include <iostream>
        #include <stdexcept>
        #include <string>
        int main() {
            std::string input;
            std::cin >> input;
            try { std::cout << std::stoi(input) << '\n'; }
            catch (const std::invalid_argument&) { std::cout << "caught: invalid_argument\n"; }
        }
    """, ["invalid"], "caught: invalid_argument\n"),
]


@pytest.mark.parametrize(("browser", "exnref"), [
    *(pytest.param(None, True, id=run) for run in EXNREF_RUNS),
    pytest.param("no-exnref", False, id="no-exnref", marks=legacy_cpp),
], indirect=["browser"])
def test_cpp_wasm_exceptions_select_profile_and_localize_errors(cpp_cached_data, browser, request, exnref):
    if exnref:
        request.getfixturevalue("cpp_exnref_cached_data")
    _, navigate, evaluate = browser
    navigate("/")
    requests = evaluate("""
        const [prefix] = args;
        const requests = [];
        const realFetch = window.fetch.bind(window);
        window.fetch = (input, options) => {
            const url = new URL(input, location.href);
            if (url.pathname === "/api/cpp-wasm") {
                if (options?.method === "POST") throw new Error("Unexpected download");
                requests.push(url.searchParams.get("exnref"));
                return Promise.resolve(Response.json({ estado: "available", assets: prefix + "assets/" }));
            }
            return realFetch(input, options);
        };
        const { crearRunner } = await import("/dist/runners/index.js");
        let ready;
        const loaded = new Promise(resolve => { ready = resolve; });
        window.dojoCppTestRunner = await crearRunner("cpp", (_text, state) => {
            if (state) ready(state);
        }, () => "es", false);
        if (await loaded !== "ok") throw new Error("Could not start C++ WASM");
        return requests;
    """, cpp_wasm.EXNREF_RUNNER_PREFIX if exnref else cpp_wasm.RUNNER_PREFIX)
    assert requests == (["true"] if exnref else [None])

    results = []
    for i, (source, inputs, _) in enumerate(CPP_EXCEPTION_PROGRAMS):
        language = ("es", "en")[i]
        request.node.add_report_section("call", "C++ WASM", f"Starting {language} run")
        result = evaluate("""
            const [source, input, language, last] = args;
            const { loadMessages, setMessages } = await import("/dist/i18n.js");
            const runner = window.dojoCppTestRunner;
            try {
                setMessages(await loadMessages(language));
                const started = performance.now();
                return { output: await runner.correr(source, input), elapsedMs: Math.round(performance.now() - started) };
            } finally {
                if (last) runner.detener();
            }
        """, source, inputs, language, i == len(CPP_EXCEPTION_PROGRAMS) - 1)
        request.node.add_report_section("call", "C++ WASM", f"{language}: {result['elapsedMs']} ms")
        if exnref and result["output"]["error"]:
            pytest.fail(f"C++ exception program ({language}, {result['elapsedMs']} ms): {result['output']!r}")
        results.append(result["output"])

    if exnref:
        assert results == [{"salida": expected, "stderr": "", "error": "", "cortada": False}
                           for _, _, expected in CPP_EXCEPTION_PROGRAMS]
    else:
        assert [result["error"] for result in results] == [
            "Este motor no soporta excepciones de C++. Actualiza el sistema o usa Linux con g++.",
            "This engine does not support C++ exceptions. Update your system or use Linux with g++.",
        ]


@pytest.fixture
def java_cached_data(browser_data):
    override = os.environ.get("DOJO_JAVA_WASM_TEST_CACHE")
    source = Path(override) if override else java_wasm.cache_dir()
    if not java_wasm.cached(source):
        pytest.skip("requires verified Java WASM assets in the cache")
    shutil.copytree(source, browser_data / "java-wasm" / java_wasm.VERSION)


def test_java_wasm_challenges_pass_through_the_run_button(java_cached_data, browser):
    _, navigate, evaluate = browser
    ids = ("java-03-sum-two", "java-09-rectangle", "java-10-safe-divide")
    challenges = cargar_retos(EXAMPLES / "retos", EXAMPLES / "rutas")
    navigate("/")
    actual = evaluate("""
        const [assets, challenges] = args;
        const realFetch = window.fetch.bind(window);
        window.fetch = (input, options) => {
            const path = new URL(input, location.href).pathname;
            if (path === "/api/java-wasm" && !options?.method) {
                return Promise.resolve(Response.json({ estado: "available", assets }));
            }
            if (path === "/api/java-wasm" || path === "/api/ejecutar") throw new Error("Expected cached WASM");
            return realFetch(input, options);
        };
        const get = id => document.getElementById(id);
        const button = get("btn-run");
        const wait = async condition => {
            const deadline = performance.now() + 35_000;
            while (!condition()) {
                if (performance.now() > deadline) throw new Error(get("estado-python").textContent);
                await new Promise(resolve => setTimeout(resolve, 25));
            }
        };
        await wait(() => !get("vista-vacia").hidden || !get("vista-mapa").hidden);
        const statuses = [];
        for (const [id, source] of challenges) {
            location.hash = "reto=" + id;
            await wait(() => get("selector").value === id && !button.disabled && !get("vista-practica").hidden);
            document.querySelector("#vista-practica .CodeMirror").CodeMirror.setValue(source);
            button.click();
            await wait(() => !button.disabled);
            statuses.push(get("estado-run").textContent + " " + get("error").textContent);
        }
        const { crearRunner } = await import("/dist/runners/index.js");
        let ready;
        const loaded = new Promise(resolve => { ready = resolve; });
        const runner = await crearRunner("java", (_text, state) => {
            if (state) ready(state);
        }, () => "es", false);
        try {
            if (await loaded !== "ok") throw new Error("Could not start Java WASM");
            const source = `public class Main {
                record Line(String text) {}
                public static void main(String[] args) {
                    var in = new java.util.Scanner(System.in);
                    if (!in.hasNextLine()) while (true) {}
                    System.out.println(switch (new Line(in.nextLine())) {
                        case Line(String text) -> text;
                    });
                    System.err.println("ok");
                }
            }`;
            const cases = await runner.correrCasos(source, [{entrada:["ñ"]}, {entrada:[]}, {entrada:["é"]}]);
            const compile = await runner.correr("public class Main { syntax error }", []);
            const cancelled = runner.correr(source, []).then(() => null, error => error.message);
            await new Promise(resolve => setTimeout(resolve, 100));
            runner.cancelar();
            return { statuses, cases, compile, cancelled: await cancelled };
        } finally {
            runner.detener();
        }
    """, java_wasm.RUNNER_PREFIX + "engine/dist/", [(key, challenges[key]["solucion"]) for key in ids])
    for key, status in zip(ids, actual["statuses"], strict=True):
        count = len(challenges[key]["casos"])
        assert f"Correcto ({count}/{count} casos)" in status, (key, status)
    first, timed_out, last = actual["cases"]
    assert first == {"salida": "ñ\n", "stderr": "ok\n", "error": "", "cortada": False}
    assert last == {**first, "salida": "é\n"}
    assert timed_out["agotado"] and "ejecución" in timed_out["error"], actual
    assert actual["compile"]["stderr"] and "compilación" in actual["compile"]["error"], actual
    assert "canceló" in actual["cancelled"]


@pytest.mark.parametrize("real_compiler", [
    pytest.param(False, id="fixture"),
    pytest.param(True, id="windows", marks=pytest.mark.skipif(
        sys.platform != "win32" or os.environ.get("DOJO_TEST_RUST_WASI") != "1",
        reason="Requires Windows and DOJO_TEST_RUST_WASI=1",
    )),
])
def test_rust_wasi_download_and_run_challenge(browser, real_compiler):
    _, navigate, evaluate = browser
    challenge = cargar_retos(EXAMPLES / "retos", EXAMPLES / "rutas")["rs-02-card-allocation"]
    fixture = Path(__file__).parent / "fixtures" / "rust-card-allocation.wasm"
    wasm = None if real_compiler else base64.b64encode(fixture.read_bytes()).decode("ascii")
    navigate("/")
    result = evaluate("""
        const [id, source, wasm] = args;
        const actualFetch = window.fetch.bind(window);
        const download = "/api/rust-wasm";
        let consent = false;
        let downloads = 0;
        let prompts = 0;
        window.confirm = text => {
            if (!text.includes("100 MB")) throw new Error("Missing download size");
            prompts++;
            return consent;
        };
        window.fetch = async (input, options) => {
            const path = new URL(input, location.href).pathname;
            if (path === download && options?.method === "POST") downloads++;
            if (path === "/api/ejecutar") throw new Error("Unexpected native runner");
            if (wasm && path === download) {
                if (options?.method === "POST") return Response.json({ ok: true });
                return Response.json({ estado: downloads ? "available" : "downloadable" });
            }
            if (wasm && path === download + "/compile") return Response.json({ wasm });
            return actualFetch(input, options);
        };
        const get = id => document.getElementById(id);
        const wait = async (condition, timeout = 15_000) => {
            const end = performance.now() + timeout;
            while (!condition()) {
                if (performance.now() > end) throw new Error(get("estado-python").textContent);
                await new Promise(resolve => setTimeout(resolve, 25));
            }
        };
        location.hash = "reto=" + id;
        const retry = get("btn-reintentar");
        const run = get("btn-run");
        await wait(() => !retry.hidden && retry.textContent.includes("Descargar compilador de Rust"));
        retry.click();
        await wait(() => prompts === 1 && !retry.hidden);
        if (downloads) throw new Error("Started download without consent");
        consent = true;
        retry.click();
        await wait(() => !run.disabled, 150_000);
        const editor = document.querySelector("#vista-practica .CodeMirror").CodeMirror;
        editor.setValue(source);
        run.click();
        await wait(() => !run.disabled);
        return { status: get("estado-run").textContent, error: get("error").textContent, downloads };
    """, challenge["id"], challenge["solucion"], wasm)
    size = len(challenge["casos"])
    assert f"Correcto ({size}/{size} casos)" in result["status"], result
    assert not result["error"] and result["downloads"] == 1, result


def verified_pdf_cache():
    from servidor import pdf_reader

    source = Path(os.environ.get("DOJO_PDF_TEST_CACHE", pdf_reader.cache_dir()))
    if not all(pdf_reader.wasm_assets.verified(source / name, receipt)
               for name, receipt in pdf_reader.ASSETS.items()):
        pytest.skip("PDF.js browser tests need the pinned files in DOJO_PDF_TEST_CACHE")
    return source


@pytest.fixture
def pdf_cached_data(browser_data):
    from servidor import pdf_reader

    source = verified_pdf_cache()
    target = browser_data / "pdf-reader" / pdf_reader.VERSION
    target.mkdir(parents=True)
    for name in pdf_reader.ASSETS:
        with (source / name).open("rb") as asset:
            notice = asset.read(1024)
        assert b"Copyright 2024 Mozilla Foundation" in notice
        assert b"Licensed under the Apache License, Version 2.0" in notice
        shutil.copyfile(source / name, target / name)


@pytest.mark.parametrize("outline, gap", [
    (None, 48), ("direct", 48), ("named", 48), ("direct", 30),
    ("password", 48), ("encrypted", 48), ("drm", 48),
])
def test_pdf_worker_extracts_book_in_isolated_origin(pdf_cached_data, browser, outline, gap, tmp_path):
    from pdf_fixture import BOOKMARKS, HEADINGS, pdf_book
    from servidor import creador_rutas, pdf_reader

    origin, navigate, evaluate = browser
    navigate("/")
    protected = outline in {"password", "encrypted"}
    pdf = ((ROOT / f"tests/fixtures/pdf-{outline}.pdf").read_bytes()
           if protected else pdf_book(None if outline == "drm" else outline, gap, drm=outline == "drm"))
    result = evaluate("""
        const { extractPdf } = await import("/dist/pdf-reader.js");
        try {
            const blob = new Blob([Uint8Array.from(atob(args[0]), ch => ch.charCodeAt(0))]);
            return JSON.parse(new TextDecoder().decode(await extractPdf(blob)));
        } catch (error) {
            return { error: error.message };
        }
    """, base64.b64encode(pdf).decode())
    if protected or outline == "drm":
        assert result == {"error": "Dojo no admite PDF cifrados o protegidos con DRM."}
        return

    extraction = pdf_reader.Extraction.model_validate(result)
    assert extraction.pages == 3
    assert creador_rutas.marcadores(extraction) == (list(zip(BOOKMARKS, (1, 2, 3))) if outline else [])
    if outline:
        assert [(item.title, item.page, item.depth) for item in extraction.outline if item.depth] == [
            ("Child section", 1, 1),
        ]
    assert [(section["titulo"], section["pagina"]) for section in creador_rutas.secciones(extraction, 1, 3)] == (
        list(zip(HEADINGS, (1, 2, 3))) if gap == 48 else []
    )
    # Compare the route inputs against the former Linux tools when installed.
    if shutil.which("qpdf") and shutil.which("pdftotext"):
        sample = tmp_path / "book.pdf"
        sample.write_bytes(pdf)
        native = json.loads(subprocess.check_output(["qpdf", "--json", "--json-key=outlines", sample]))
        text = subprocess.check_output(["pdftotext", sample, "-"]).decode().removesuffix("\f")
        previous = pdf_reader.Extraction.model_validate({
            "pages": 3, "text": text,
            "outline": [{"title": item["title"], "page": item["destpageposfrom1"], "depth": 0}
                        for item in native["outlines"]],
        })
        assert creador_rutas.marcadores(extraction) == creador_rutas.marcadores(previous)
        assert creador_rutas.secciones(extraction, 1, 3) == creador_rutas.secciones(previous, 1, 3)
        if outline:
            assert creador_rutas.digerir_libro(extraction) == creador_rutas.digerir_libro(previous)

    runner = origin.replace("127.0.0.1", "localhost")
    with urlopen(runner + "/dist/runner/pdf.worker.js", timeout=5) as response:
        assert "connect-src 'none'" in response.headers["Content-Security-Policy"]
    # The book viewer page draws untrusted PDFs: no network and only its own scripts.
    with urlopen(runner + "/runner/pdf-view.html", timeout=5) as response:
        policy = response.headers["Content-Security-Policy"]
        assert "connect-src 'none'" in policy and "script-src 'self';" in policy and "frame-ancestors" in policy


@pytest.mark.parametrize("browser, outline", [("pdf-import", "named"), ("pdf-import-no-outline", None)],
                         indirect=["browser"])
def test_pdf_route_downloads_reader_then_imports_book(browser, browser_data, outline):
    from pdf_fixture import pdf_book

    _, navigate, evaluate = browser
    pdf = pdf_book(outline)
    navigate("/")
    result = evaluate(WAIT_FOR_VIEW + """
        await until(() => document.getElementById("btn-nueva-ruta").onclick);
        await until(() => document.getElementById("ruta-pdf-privacidad").textContent.includes("fragmentos del libro"));
        document.getElementById("btn-nueva-ruta").click();
        await until(() => !document.getElementById("dialogo-ruta").hidden);
        const language = document.getElementById("ruta-lenguaje");
        if ([...language.options].some(option => option.value === "pdf")) {
            throw new Error("The PDF reader appeared as a programming language");
        }
        language.value = "";
        const request = window.fetch.bind(window);
        window.fetch = async (input, options) => {
            const response = await request(input, options);
            if (new URL(input, location.href).pathname !== "/api/rutas/libro/pdf" || !response.ok) return response;
            const headers = new Headers(response.headers);
            headers.set("X-Dojo-AI-Notice", encodeURIComponent("Respondió Groq."));
            return new Response(response.body, { status: response.status, headers });
        };
        const upload = new DataTransfer();
        upload.items.add(new File([Uint8Array.from(atob(args[0]), ch => ch.charCodeAt(0))], "book.pdf"));
        const fileInput = document.getElementById("ruta-pdf");
        fileInput.files = upload.files;
        fileInput.dispatchEvent(new Event("change"));
        document.getElementById("ruta-ok").click();
        const dialog = document.getElementById("dialogo-descarga-lenguaje");
        await until(() => dialog.open);
        const title = dialog.querySelector("h2").textContent;
        const beforeDownload = (await fetch("/api/rutas/pdf-test-path")).ok;
        dialog.querySelector("[data-download]").click();
        const route = await until(async () => {
            const response = await fetch("/api/rutas/pdf-test-path");
            if (response.ok) return response.json();
            if (!document.getElementById("ruta-ok").disabled) {
                throw new Error(document.getElementById("ruta-estado").textContent);
            }
        });
        const sections = await (await fetch("/api/rutas/pdf-test-path/unidades/1/secciones")).json();
        const get = id => document.getElementById(id);
        if (get("aviso-ia").hidden || get("aviso-ia").textContent !== "Respondió Groq.") {
            throw new Error("Provider notice did not appear");
        }
        // Dojo's PDF viewer reports the page on screen to the app.
        const viewer = get("lector-pdf-visor");
        const shown = [];
        addEventListener("message", (event) => {
            if (event.source === viewer.contentWindow && event.data?.tipo === "pagina") shown.push(event.data.pagina);
        });
        const openPage = async (unit, page) => {
            await until(() => !get("vista-mapa").hidden);
            shown.length = 0;
            const card = document.querySelector(`details[data-numero="${unit}"]`);
            card.open = true;
            card.querySelector(".unidad-acciones button").click();
            try {
                await until(() => !desk.hidden && !viewer.hidden && get("lector-pdf").hidden && shown.at(-1) === page);
            } catch (error) {
                throw new Error(`Viewer state: ${JSON.stringify({ unit, page, shown, viewerHidden: viewer.hidden,
                    nativeHidden: get("lector-pdf").hidden, src: viewer.src, deskHidden: desk.hidden })}`);
            }
            if (!get("lector-vacio").hidden) throw new Error("Reader reports missing material");
        };
        await openPage(1, args[1] ? 1 : 2);
        // Move inside the viewer: the app remembers the page for this chapter.
        viewer.contentWindow.postMessage({ tipo: "ir", pagina: 3 }, new URL(viewer.src).origin);
        await until(() => shown.at(-1) === 3);
        // Page reports that do not come from the viewer frame are ignored.
        const sectionBefore = get("lector-seccion").value;
        window.postMessage({ tipo: "pagina", nav: 0, pagina: 1 }, "*");
        for (let n = 0; n < 50; n++) window.postMessage({ tipo: "pagina", nav: n, pagina: 1 }, "*");
        await new Promise(r => setTimeout(r, 200));
        if (get("lector-seccion").value !== sectionBefore) throw new Error("A forged page report was accepted");
        // Saved in the progress database (localStorage does not survive desktop restarts).
        let saved = null;
        for (let i = 0; i < 200 && saved !== 3; i++) {
            saved = (await (await fetch("/api/rutas/pdf-test-path")).json()).paginas?.["1"] ?? null;
            if (saved !== 3) await new Promise(r => setTimeout(r, 25));
        }
        if (saved !== 3) throw new Error("Page not saved: " + saved);
        if (Object.keys(localStorage).some(key => key.includes("pdf-pagina"))) throw new Error("Page kept in localStorage");
        if (!args[1]) {
            get("lector-mapa").click();
            await openPage(2, 1);
            // Back to chapter 1: it opens where the learner left it, not at its start.
            get("lector-mapa").click();
            await openPage(1, 3);
        }
        await until(() => get("aviso-ia").hidden);
        return [title, beforeDownload, route.unidades.map(unit => unit.pagina), sections[0]?.titulo];
    """, base64.b64encode(pdf).decode(), outline)
    expected = [[1], "Seed trays"] if outline else [[2, None], "Soil preparation"]
    assert result == ["Descargar el lector de PDF", False, *expected]
    # A route without a programming language keeps the AI chat next to the
    # book, and selected book text can be quoted into it.
    desk = evaluate("""
        const panel = document.querySelector(".lector-mesa");
        return { hidden: panel.hidden, study: panel.classList.contains("solo-chat"),
                 editor: panel.querySelector(".mesa-editor").offsetParent !== null,
                 placeholder: document.getElementById("mesa-pregunta").placeholder };
    """)
    assert desk == {"hidden": False, "study": True, "editor": False,
                    "placeholder": "¿Qué no entiendes? La IA ve la sección que estás leyendo. (Enter manda)"}
    selected = evaluate("""
        const until = async (predicate) => {
            for (let i = 0; i < 200; i++) { const value = predicate(); if (value) return value; await new Promise(r => setTimeout(r, 25)); }
            throw new Error("Timeout in the PDF viewer");
        };
        const span = await until(() => [...document.querySelectorAll(".pagina[data-n='3'] .textLayer span")]
            .find(item => item.textContent.includes("Soil preparation")));
        const range = document.createRange();
        range.selectNodeContents(span);
        getSelection().removeAllRanges();
        getSelection().addRange(range);
        const button = document.getElementById("preguntar");
        await until(() => !button.hidden);
        const label = button.textContent;
        button.click();
        return label;
    """, frame="#lector-pdf-visor")
    assert selected == "Preguntar a la IA"
    question = evaluate("""
        const box = document.getElementById("mesa-pregunta");
        for (let i = 0; i < 200 && !box.value; i++) await new Promise(r => setTimeout(r, 25));
        return { value: box.value, focused: document.activeElement === box };
    """)
    assert question == {"value": "Sobre este fragmento del libro (p. 3):\n«Soil preparation»\n\nMi duda: ", "focused": True}
    # Highlight the same words: saved, drawn on the page, listed, deleted.
    offset = evaluate("""
        const until = async (predicate) => {
            for (let i = 0; i < 200; i++) { const value = predicate(); if (value) return value; await new Promise(r => setTimeout(r, 25)); }
            throw new Error("Timeout in the PDF viewer");
        };
        const span = [...document.querySelectorAll(".pagina[data-n='3'] .textLayer span")]
            .find(item => item.textContent.includes("Soil preparation"));
        const range = document.createRange();
        range.selectNodeContents(span);
        getSelection().removeAllRanges();
        getSelection().addRange(range);
        const button = document.getElementById("subrayar");
        await until(() => !document.getElementById("seleccion").hidden);
        button.click();
        const mark = await until(() => document.querySelector(".pagina[data-n='3'] .resaltes div"));
        // The mark covers the selected words.
        const a = mark.getBoundingClientRect(), b = span.getBoundingClientRect();
        return Math.max(Math.abs(a.left - b.left), Math.abs(a.top - b.top), Math.abs(a.right - b.right), Math.abs(a.bottom - b.bottom));
    """, frame="#lector-pdf-visor")
    assert offset < 2, offset
    tray = evaluate("""
        const tray = document.getElementById("lector-subrayados");
        for (let i = 0; i < 200 && tray.hidden; i++) await new Promise(r => setTimeout(r, 25));
        const items = [...document.querySelectorAll("#lector-lista-subrayados li")];
        const result = { summary: tray.querySelector("summary").textContent, item: items[0]?.firstChild.textContent };
        items[0].lastChild.click();
        for (let i = 0; i < 200 && !tray.hidden; i++) await new Promise(r => setTimeout(r, 25));
        return { ...result, hiddenAfterDelete: tray.hidden };
    """)
    assert tray == {"summary": "Subrayados (1)", "item": "p. 3 · Soil preparation", "hiddenAfterDelete": True}
    remaining = evaluate("""
        for (let i = 0; i < 200 && document.querySelector(".resaltes div"); i++) await new Promise(r => setTimeout(r, 25));
        return document.querySelectorAll(".resaltes div").length;
    """, frame="#lector-pdf-visor")
    assert remaining == 0
    # Guided reading: the AI explains the section one step at a time, and an
    # answer to its check question keeps the guide going.
    guide = evaluate("""
        const wait = async (predicate) => {
            for (let i = 0; i < 400; i++) { const value = predicate(); if (value) return value; await new Promise(r => setTimeout(r, 25)); }
            throw new Error("Timeout in the guided reading");
        };
        const button = document.getElementById("btn-mesa-guia");
        const list = document.getElementById("mesa-chat-lista");
        const before = button.textContent;
        button.click();
        await wait(() => list.querySelectorAll(".msg-claude.guia").length === 1);
        const during = button.textContent;
        document.getElementById("mesa-pregunta").value = "Es la división";
        document.getElementById("btn-mesa-ayuda").click();
        await wait(() => list.querySelectorAll(".msg-claude.guia").length === 2);
        const after = button.textContent;
        const label = list.querySelector(".msg-alumno small").textContent;
        // Moving to another section ends the guide, and coming back does not restart it.
        const select = document.getElementById("lector-seccion");
        const home = select.value;
        // The test book has one section here; "no section" (the page before it) is the other place.
        let other = [...select.options].find(o => o.value !== home);
        if (!other) { other = new Option("-", ""); select.prepend(other); }
        let awayAndBack = "no other section";
        {
            select.value = other.value; select.dispatchEvent(new Event("change"));
            await wait(() => button.textContent === "Guíame" || null);
            select.value = home; select.dispatchEvent(new Event("change"));
            await new Promise(r => setTimeout(r, 300));
            awayAndBack = button.textContent;
            // Start again in the original section so the rest of the test has a guide.
            button.click();
            await wait(() => list.querySelectorAll(".msg-claude.guia").length === 3);
        }
        // End guide: a normal question afterwards is not a guide step.
        const end = document.getElementById("btn-mesa-guia-fin");
        const endShown = !end.hidden;
        end.click();
        const ended = [button.textContent, end.hidden];
        document.getElementById("btn-mesa-chat-nuevo").click();
        await wait(() => button.textContent === "Guíame" || null);
        return [before, label, during, after, awayAndBack, endShown, ended, button.textContent];
    """)
    assert guide == ["Guíame", "Guíame", "Siguiente paso", "Siguiente paso", "Guíame", True, ["Guíame", True], "Guíame"]
    # A normal question is remembered for this book.
    memory = evaluate("""
        const panel = document.getElementById("mesa-memoria");
        const hiddenBefore = panel.hidden;
        document.getElementById("mesa-pregunta").value = "¿Qué es el riego?";
        document.getElementById("btn-mesa-ayuda").click();
        for (let i = 0; i < 400 && panel.hidden; i++) await new Promise(r => setTimeout(r, 25));
        return [hiddenBefore, panel.querySelector("summary").textContent, document.getElementById("mesa-memoria-dudas").textContent];
    """)
    assert memory == [True, "Lo que Dojo recuerda de este libro · preguntas: 1 · subrayados: 0", "¿Qué es el riego?"]
    # Study practice: exercises checked in the browser, kept after a reload.
    practice = evaluate("""
        const wait = async (predicate) => {
            for (let i = 0; i < 400; i++) { const value = predicate(); if (value) return value; await new Promise(r => setTimeout(r, 25)); }
            throw new Error("Timeout in study practice");
        };
        document.getElementById("btn-mesa-practicar").click();
        const cards = await wait(() => {
            const found = document.querySelectorAll(".ejercicio-estudio");
            return found.length === 2 && found;
        });
        const [numeric, choice] = cards;
        const result = (card) => card.querySelector(".ejercicio-resultado");
        const checkButton = (card) => card.querySelector(".ejercicio-acciones .btn-run");
        const solution = numeric.querySelectorAll(".ejercicio-acciones button")[2];
        const hiddenSolution = solution.hidden;
        numeric.querySelector("input").value = "7";
        checkButton(numeric).click();
        await wait(() => result(numeric).classList.contains("mal"));
        // A wrong answer goes to the spaced review on its own.
        const addedNote = await wait(() => document.getElementById("mesa-ejercicios-estado").textContent);
        const addButton = [...numeric.querySelectorAll(".ejercicio-acciones button")].at(-1);
        const reviewAfterWrong = [addedNote, addButton.textContent, addButton.disabled];
        numeric.querySelector("input").value = "5.02";
        checkButton(numeric).click();
        await wait(() => result(numeric).classList.contains("ok"));
        choice.querySelector("input[value='0']").checked = true;
        checkButton(choice).click();
        await wait(() => result(choice).classList.contains("ok"));
        return { hiddenSolution, solutionAfter: !solution.hidden, unit: numeric.querySelector(".ejercicio-respuesta span").textContent,
                 formula: !!numeric.querySelector(".msg-texto .katex .mfrac"),
                 // Without the mhchem extension KaTeX marks \\ce as an error.
                 chemistry: !!choice.querySelector("label .katex") && !choice.querySelector("label .katex-error"),
                 // Book and AI text never becomes markup or a javascript: link, even through KaTeX.
                 inert: !document.querySelector(".ejercicio-estudio img, .ejercicio-estudio a[href], .ejercicio-estudio script")
                        && choice.querySelector(".msg-texto").textContent.includes("<img src=x"),
                 chart: [numeric.querySelectorAll(".grafica-estudio circle").length,
                         numeric.querySelector(".grafica-estudio figcaption").textContent,
                         numeric.querySelectorAll(".grafica-estudio tbody tr").length],
                 numeric: result(numeric).textContent, choice: result(choice).textContent, reviewAfterWrong };
    """)
    assert practice.pop("reviewAfterWrong") == ["Se añadió al repaso para practicarlo otra vez.", "En el repaso", True]
    assert practice == {"hiddenSolution": True, "solutionAfter": True, "unit": "m/s",
                        "formula": True, "chart": [2, "Posición", 2], "chemistry": True, "inert": True,
                        "numeric": "Correcto.", "choice": "Correcto."}
    [stored] = (browser_data / "libros").glob("*.pdf")
    assert stored.read_bytes() == pdf


def test_end_of_unit_appears_at_the_end_and_leads_on(browser):
    _, navigate, evaluate = browser
    navigate("/#mapa")
    state = evaluate(r"""
        const until = async (predicate) => {
            const deadline = Date.now() + 15_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + predicate);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        const byId = (id) => document.getElementById(id);
        await until(() => !byId("vista-mapa").hidden);
        const routeSelect = byId("selector-ruta");
        if (routeSelect.value !== "python-start") {
            routeSelect.value = "python-start";
            routeSelect.dispatchEvent(new Event("change"));
        }
        await until(() => byId("mapa-titulo").textContent === "Python desde cero");
        location.hash = "#leer=5";
        const lesson = byId("lector-leccion");
        const end = byId("lector-fin");
        await until(() => !byId("vista-lector").hidden && lesson.querySelector("h2"));
        await new Promise(resolve => setTimeout(resolve, 300));
        const hiddenAtStart = end.hidden;
        // Keep scrolling like a reader would: Safari can still grow the
        // lesson (fonts, formulas) after the first jump to the bottom.
        await until(() => {
            lesson.scrollTop = lesson.scrollHeight;
            return !end.hidden;
        });
        const buttons = [...byId("lector-fin-botones").querySelectorAll("button")].map(b => b.textContent);
        buttons.length && byId("lector-fin-botones").querySelectorAll("button")[1].click();
        await until(() => byId("lector-titulo").textContent.startsWith("6."));
        await new Promise(resolve => setTimeout(resolve, 300));
        const hiddenInNextUnit = end.hidden;
        const sections = byId("lector-seccion");
        sections.value = String(sections.options.length - 2);
        sections.dispatchEvent(new Event("change"));
        byId("lector-siguiente").click();
        await until(() => !end.hidden);
        return { hiddenAtStart, buttons, hiddenInNextUnit,
                 focused: document.activeElement?.parentElement?.id };
    """)
    assert state["hiddenAtStart"] is True
    assert state["buttons"][0] == "Ir a los retos de la unidad"
    assert state["buttons"][1].startswith("Siguiente unidad: ")
    assert state["hiddenInNextUnit"] is True
    assert state["focused"] == "lector-fin-botones"


def test_empty_practice_offers_the_next_challenge(browser):
    _, navigate, evaluate = browser
    navigate("/#practicar")
    state = evaluate(r"""
        const until = async (predicate) => {
            const deadline = Date.now() + 15_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + predicate);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        const byId = (id) => document.getElementById(id);
        const next = byId("practica-siguiente");
        await until(() => !byId("practica-vacia").hidden && !next.hidden);
        const label = next.textContent;
        next.click();
        await until(() => byId("practica-vacia").hidden && byId("titulo").textContent !== "…");
        return { label, title: byId("titulo").textContent };
    """)
    assert state["label"].startswith("Seguir con: ")
    assert state["label"].endswith(state["title"])


def test_practice_dividers_resize_and_remember(browser):
    _, navigate, evaluate = browser
    evaluate.resize(1400, 900)
    navigate("/#reto=py-01-museum-door")
    script = r"""
        const until = async (predicate) => {
            const deadline = Date.now() + 15_000;
            while (!predicate()) {
                if (Date.now() > deadline) throw new Error("Timeout: " + predicate);
                await new Promise(resolve => setTimeout(resolve, 40));
            }
        };
        const byId = (id) => document.getElementById(id);
        await until(() => !byId("vista-practica").hidden && !byId("divisor-practica").hidden);
        const statement = () => document.querySelector("#vista-practica > .leccion").getBoundingClientRect().width;
        const editor = () => document.querySelector(".editor-caja > .CodeMirror").getBoundingClientRect().height;
        const key = (id, name) => byId(id).dispatchEvent(new KeyboardEvent("keydown", { key: name, shiftKey: true, bubbles: true }));
        return { statement, editor, key, byId };
    """
    state = evaluate(script.replace("return { statement, editor, key, byId };", r"""
        const before = { width: statement(), height: editor() };
        key("divisor-practica", "ArrowRight");
        key("divisor-editor", "ArrowDown");
        // Wait until both sizes reach the server, so a new page load sees them.
        const saved = async (key) => {
            const answer = await fetch("/api/almacen/" + key);
            return answer.ok && (await answer.json()).valor === byId(key === "practice-editor-height"
                ? "divisor-editor" : "divisor-practica").getAttribute("aria-valuenow");
        };
        const deadline = Date.now() + 15_000;
        while (!(await saved("practice-statement-width") && await saved("practice-editor-height"))) {
            if (Date.now() > deadline) throw new Error("Sizes were not saved");
            await new Promise(resolve => setTimeout(resolve, 100));
        }
        return { before, after: { width: statement(), height: editor() },
                 role: byId("divisor-editor").getAttribute("role") };
    """))
    assert state["role"] == "separator"
    assert state["after"]["width"] > state["before"]["width"] + 40
    assert state["after"]["height"] > state["before"]["height"] + 40

    # A new URL loads the page again (a hash change alone does not in WebKitGTK).
    navigate("/?again=1#reto=py-01-museum-door")
    kept = evaluate(script.replace("return { statement, editor, key, byId };", r"""
        await new Promise(resolve => setTimeout(resolve, 300));
        const kept = { width: statement(), height: editor() };
        byId("divisor-practica").dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
        byId("divisor-editor").dispatchEvent(new MouseEvent("dblclick", { bubbles: true }));
        await new Promise(resolve => setTimeout(resolve, 300));
        return { kept, reset: { width: statement(), height: editor() } };
    """))
    assert abs(kept["kept"]["width"] - state["after"]["width"]) < 2
    assert abs(kept["kept"]["height"] - state["after"]["height"]) < 2
    assert abs(kept["reset"]["width"] - state["before"]["width"]) < 2
    assert abs(kept["reset"]["height"] - state["before"]["height"]) < 2
