// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// Runner: ejecuta el código del alumno con Pyodide (CPython compilado a
// WebAssembly) dentro de un Web Worker, un hilo aparte del navegador.
// Por qué un worker: si el código entra en un bucle infinito, la página no se
// congela; el hilo principal espera 5 s y mata el worker con terminate().
// El código nunca sale del navegador: el servidor no ejecuta nada.

import { loadPyodide, type Pyodide } from "../../vendor/pyodide/pyodide.mjs";
import type { RunRequest, RunResult } from "../types/runner.js";

// Código Python que prepara cada ejecución: captura print(), sustituye
// input() y recorta el traceback para que sólo muestre líneas del alumno.
const PREPARACION = `
import builtins, io, json, sys, traceback

LIMITE = 100_000  # caracteres de salida como máximo

class _Salida(io.StringIO):
    cortada = False
    def write(self, s):
        if self.tell() + len(s) > LIMITE:
            s = s[: max(0, LIMITE - self.tell())]
            self.cortada = True
        return super().write(s)

def _dojo_run(codigo, entrada, input_exhausted):
    entrada = list(entrada)
    def _input(prompt=""):
        if not entrada:
            raise EOFError(input_exhausted)
        return entrada.pop(0)
    salida, errores = _Salida(), io.StringIO()
    antes = sys.stdout, sys.stderr, builtins.input
    sys.stdout, sys.stderr, builtins.input = salida, errores, _input
    error = ""
    try:
        exec(compile(codigo, "<main>", "exec"), {"__name__": "__main__"})
    except SystemExit:
        pass  # exit() o sys.exit(): el programa terminó, no es un error
    except BaseException as e:
        tb = e.__traceback__
        # Salta los marcos de este preparador: sólo interesan los del alumno.
        while tb is not None and tb.tb_frame.f_code.co_filename != "<main>":
            tb = tb.tb_next
        error = "".join(traceback.format_exception(type(e), e, tb))
    finally:
        sys.stdout, sys.stderr, builtins.input = antes
    texto = salida.getvalue()
    lineas = texto.split("\\n")
    if len(lineas) > 2000:
        texto = "\\n".join(lineas[:2000])
        salida.cortada = True
    return json.dumps({
        "salida": texto,
        "stderr": errores.getvalue(),
        "error": error,
        "cortada": salida.cortada,
    })
`;

let pyodide: Pyodide | null = null;

const carga = loadPyodide({ indexURL: new URL("../../vendor/pyodide/", import.meta.url).href })
  .then((p) => {
    pyodide = p;
    pyodide.runPython(PREPARACION);
    postMessage({ tipo: "listo" });
  })
  .catch((e) => postMessage({ tipo: "fallo_carga", mensaje: String(e) }));

// Mensaje: { id, codigo, casos: [{ entrada: [...] }, ...] }
// Respuesta: { tipo: "resultado", id, resultados: [{ salida, stderr, error, cortada }, ...] }
self.onmessage = async ({ data }: MessageEvent<RunRequest & { id: string }>) => {
  await carga;
  if (!pyodide) return;
  const ejecutar = pyodide.globals.get("_dojo_run");
  const resultados: RunResult[] = [];
  try {
    for (const caso of data.casos) {
      const entrada = pyodide.toPy(caso.entrada || []);
      try {
        resultados.push(JSON.parse(ejecutar(data.codigo, entrada, data.inputExhausted || "")));
      } finally {
        entrada.destroy();
      }
    }
    postMessage({ tipo: "resultado", id: data.id, resultados });
  } finally {
    ejecutar.destroy();
  }
};
