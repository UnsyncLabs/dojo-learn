// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// Worker de autocompletado: Jedi (el analizador de Python que usan muchos
// editores) corriendo en Pyodide. Va en un worker propio, no en el de Run:
// si un Run se cuelga y se mata su worker, Jedi no tiene que volver a cargar.
// Jedi y parso vienen en web/vendor/pyodide/ (herramientas/descargar_vendor.sh),
// así no hace falta internet.

import { loadPyodide } from "../vendor/pyodide/pyodide.mjs";

// jedi.Interpreter no lanza subprocesos (Script sí intentaría buscar otro
// Python en el sistema, cosa que no existe en el navegador).
const PREPARACION = `
import json
import jedi

def _dojo_completar(codigo, linea, columna):
    try:
        script = jedi.Interpreter(codigo, [{}])
        candidatos = script.complete(linea, columna)
    except Exception:
        return "[]"
    lista = []
    for c in candidatos:
        # Los nombres con _ sólo salen si ya empezaste a escribir el guion bajo.
        escrito = c.name[: len(c.name) - len(c.complete or "")]
        if c.name.startswith("_") and not escrito.startswith("_"):
            continue
        firma = ""
        if c.type in ("function", "class"):
            try:
                firmas = c.get_signatures()
                if firmas:
                    firma = firmas[0].to_string()
            except Exception:
                pass
        lista.append({"nombre": c.name, "resto": c.complete or "", "tipo": c.type, "firma": firma})
        if len(lista) >= 60:
            break
    return json.dumps(lista)
`;

let pyodide = null;
let completar = null;

const carga = loadPyodide({ indexURL: new URL("../vendor/pyodide/", import.meta.url).href })
  .then(async (p) => {
    pyodide = p;
    await pyodide.loadPackage("jedi", { messageCallback: () => {} });
    pyodide.runPython(PREPARACION);
    completar = pyodide.globals.get("_dojo_completar");
    completar("x = [1]\nx.", 2, 2);   // calienta la caché de Jedi (builtins)
    postMessage({ tipo: "listo" });
  })
  .catch((e) => postMessage({ tipo: "fallo_carga", mensaje: String(e) }));

// Mensaje: { id, codigo, linea (desde 1), columna (desde 0) }
// Respuesta: { tipo: "completado", id, lista: [{ nombre, resto, tipo, firma }] }
onmessage = async ({ data }) => {
  await carga;
  if (!completar) return postMessage({ tipo: "completado", id: data.id, lista: [] });
  const lista = JSON.parse(completar(data.codigo, data.linea, data.columna));
  postMessage({ tipo: "completado", id: data.id, lista });
};
