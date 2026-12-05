# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
# Usage: from the repo root, with chromedriver and ffmpeg installed:
#   .venv/bin/python herramientas/capturas.py
# Pass --map-only to refresh just the ES and EN map screenshots.
# Writes the README screenshots and GIF to docs/capturas/.
# Capture real Dojo screenshots for the README (run from ~/Claude/Dojo with .venv python).
import argparse, base64, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from urllib.request import Request, urlopen

sys.path.insert(0, ".")
from servidor import paths
from servidor.retos import cargar_retos

OUT = Path("docs/capturas")
FRAMES = Path(tempfile.gettempdir()) / "dojo-capturas-gif"
RETOS = cargar_retos(paths.EXAMPLES / "rutas")
PORT, DPORT = int(os.environ.get("DOJO_CAPTURE_PORT", 8825)), 9735
W, H = 1440, 1043  # headless keeps ~143 px for browser chrome: viewport 1440x900


def call(path, data=None, method=None):
    r = Request(f"http://127.0.0.1:{DPORT}{path}", method=method,
                data=json.dumps(data).encode() if data is not None else None,
                headers={"Content-Type": "application/json"})
    return json.load(urlopen(r, timeout=180))["value"]


def js(s, script, *args):
    return call(f"/session/{s}/execute/async", {"script": """
        const done = arguments[arguments.length - 1];
        const args = Array.from(arguments).slice(0, -1);
        const until = async (p, ms = 60000) => { const t = Date.now() + ms;
          while (!p()) { if (Date.now() > t) throw new Error("timeout"); await new Promise(r => setTimeout(r, 100)); } };
        const visibleEditor = () => [...document.querySelectorAll('.CodeMirror')].find(e => e.offsetParent !== null).CodeMirror;
        (async () => {""" + script + """})().then(v => done({v}), e => done({e: String(e)}));""", "args": list(args)})


def shot(s, name):
    time.sleep(0.6)
    js(s, "if (document.activeElement && document.activeElement.matches('button, select')) document.activeElement.blur();")
    (OUT / name).write_bytes(base64.b64decode(call(f"/session/{s}/screenshot")))
    print("ok", name)


def run_challenge(s, reto_id, hint=True):
    call(f"/session/{s}/url", {"url": f"http://127.0.0.1:{PORT}/?v={time.time_ns()}#reto={reto_id}"})
    r = js(s, """
        const run = document.getElementById('btn-run');
        await until(() => !run.disabled && !document.getElementById('vista-practica').hidden, 90000);
        visibleEditor().setValue(args[0]);
        run.click();
        await new Promise(r => setTimeout(r, 300));
        await until(() => !run.disabled, 90000);
        if (args[1]) { const h = document.querySelector('#vista-practica .pista, #pistas button, [data-pista]'); if (h) h.click(); }
        return document.getElementById('estado-run').textContent;""", RETOS[reto_id]["solucion"], hint)
    print(reto_id, r)


def session(lang):
    return call("/session", {"capabilities": {"alwaysMatch": {"browserName": "chrome",
        "goog:chromeOptions": {"args": ["--headless", f"--window-size={W},{H}", "--force-device-scale-factor=1",
                                        f"--lang={lang}", "--password-store=basic", "--hide-scrollbars"],
                               "prefs": {"intl.accept_languages": lang}},
        "timeouts": {"script": 180000}}}})["sessionId"]


def capture_map(s, base, lang):
    call(f"/session/{s}/url", {"url": base + f"?map={time.time_ns()}#mapa"})
    result = js(s, """
        const map = document.getElementById('vista-mapa');
        const branch = map.querySelector('.mapa-sakura');
        await until(() => !map.hidden && document.documentElement.lang === args[0] && branch?.naturalWidth);
        if (getComputedStyle(branch).display === "none") throw new Error("Map branch is hidden");
    """, lang)
    if "e" in result:
        raise RuntimeError(result["e"])
    shot(s, f"{lang}-02-map.png")


def main():
    parser = argparse.ArgumentParser(description="Capture Dojo for the README")
    parser.add_argument("--map-only", action="store_true", help="refresh just the two map screenshots")
    map_only = parser.parse_args().map_only
    OUT.mkdir(parents=True, exist_ok=True)
    if not map_only:
        shutil.rmtree(FRAMES, ignore_errors=True); FRAMES.mkdir(parents=True)
    driver = subprocess.Popen(["chromedriver", f"--port={DPORT}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    try:
        for lang in ("en", "es"):
            data = tempfile.mkdtemp(prefix="dojo-shots-")
            env = {**os.environ, "DOJO_DATOS": data, "DOJO_PUERTO": str(PORT)}
            server = subprocess.Popen(["./dojo.sh"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            time.sleep(4)
            s = session(lang)
            try:
                base = f"http://127.0.0.1:{PORT}/"
                call(f"/session/{s}/url", {"url": base})
                setup = js(s, """
                    const post = async (url, body) => {
                        const response = await fetch(url, {
                            method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body),
                        });
                        if (!response.ok) throw new Error(url + ": " + response.status);
                    };
                    await post("/api/perfil", {idioma: args[0], recorrido_visto: true, buscar_actualizaciones: false});
                    if (args[1]) {
                        await post("/api/rutas/activa", {ruta_id: "python-start"});
                        await post("/api/rutas/python-start/unidades/0", {estado: "hecha"});
                    }
                """, lang, map_only)
                if "e" in setup:
                    raise RuntimeError(setup["e"])
                if map_only:
                    capture_map(s, base, lang)
                    continue
                call(f"/session/{s}/url", {"url": base}); time.sleep(3)
                shot(s, f"{lang}-01-welcome.png")
                run_challenge(s, "py-01-scoreboard", hint=False)   # some progress for the map
                capture_map(s, base, lang)
                call(f"/session/{s}/url", {"url": base + f"?v={time.time_ns()}#leer=1"})
                print(js(s, """
                    await until(() => document.querySelector('#btn-mesa-run') && !document.getElementById('btn-mesa-run').disabled, 90000);
                    visibleEditor().setValue('name = "Dojo"\\nprint("Hello,", name)');
                    document.getElementById('btn-mesa-run').click();
                    await new Promise(r => setTimeout(r, 2500));"""))
                shot(s, f"{lang}-03-lesson.png")
                run_challenge(s, "py-05-battery-log")
                shot(s, f"{lang}-04-python-challenge.png")
                run_challenge(s, "rs-04-kayak-rental")
                shot(s, f"{lang}-05-rust-challenge.png")
                call(f"/session/{s}/url", {"url": base + f"?v={time.time_ns()}"}); time.sleep(3)
                js(s, "document.getElementById('btn-config-ia').click();")
                shot(s, f"{lang}-06-connect-ai.png")
                if lang == "en":
                    gif(s, base)
            finally:
                call(f"/session/{s}", method="DELETE")
                server.terminate(); server.wait()
                shutil.rmtree(data, ignore_errors=True)
                time.sleep(1)
    finally:
        driver.terminate()


def gif(s, base):
    reto = "py-03-market-checkout"
    code = RETOS[reto]["solucion"]
    call(f"/session/{s}/url", {"url": base + f"?v={time.time_ns()}#reto=" + reto})
    js(s, "const run = document.getElementById('btn-run'); await until(() => !run.disabled && !document.getElementById('vista-practica').hidden, 90000); visibleEditor().setValue('');")
    n = 0
    def frame(repeat=1):
        nonlocal n
        png = base64.b64decode(call(f"/session/{s}/screenshot"))
        for _ in range(repeat):
            (FRAMES / f"{n:04d}.png").write_bytes(png); n += 1
    frame(6)
    step = max(1, len(code) // 30)
    for i in range(step, len(code) + step, step):
        js(s, "visibleEditor().setValue(args[0]);", code[:i]); frame()
    frame(4)
    js(s, "document.getElementById('btn-run').click();")
    for _ in range(6):
        time.sleep(0.4); frame()
    js(s, "const run = document.getElementById('btn-run'); await until(() => !run.disabled, 60000);")
    frame(14)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "6", "-i", str(FRAMES / "%04d.png"),
                    "-vf", "scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer",
                    str(OUT / "en-solve-challenge.gif")], check=True)
    print("ok gif")


if __name__ == "__main__":
    main()
