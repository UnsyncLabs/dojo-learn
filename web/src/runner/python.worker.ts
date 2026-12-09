// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// Runner: ejecuta el código del alumno con Pyodide (CPython compilado a
// WebAssembly) dentro de un Web Worker, un hilo aparte del navegador.
// Por qué un worker: si el código entra en un bucle infinito, la página no se
// congela; el hilo principal espera 5 s y mata el worker con terminate().
// El código nunca sale del navegador: el servidor no ejecuta nada.

import type { Pyodide } from "../types/pyodide.js";
import { loadPython } from "./python-loader.js";
import type { ConsoleRequest, ConsoleResult, RunRequest, RunResult } from "../types/runner.js";

// Interactive input(): send the output so far, then block on a synchronous
// request until the page posts the learner's line. null means EOF.
function leerLinea(id: string, token: string, salida: string): string | null {
  postMessage({ tipo: "entrada", id, salida });
  for (;;) {
    const peticion = new XMLHttpRequest();
    try {
      peticion.open("GET", `/runner/stdin/${encodeURIComponent(token)}`, false);
      peticion.send();
    } catch {
      return null;
    }
    if (peticion.status === 200) return peticion.responseText;
    if (peticion.status !== 204) return null;
  }
}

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

def _dojo_run(codigo, entrada, input_exhausted, leer=None):
    entrada = list(entrada)
    enviado = 0
    def _input(prompt=""):
        nonlocal enviado
        if entrada:
            valor = entrada.pop(0)
            if leer is not None:  # interactive: show it as if it had been typed
                salida.write(str(prompt) + valor + "\\n")
            return valor
        if leer is None:
            raise EOFError(input_exhausted)
        # Interactive: show the prompt like a terminal and wait for the page.
        salida.write(str(prompt))
        texto = salida.getvalue()
        linea = leer(texto[enviado:])
        if linea is None:
            raise EOFError(input_exhausted)
        salida.write(linea + "\\n")  # the page already shows the typed line
        enviado = len(salida.getvalue())
        return linea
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

# Consola interactiva (>>>): la clase Console de Pyodide decide si una línea
# está completa, guarda las variables entre líneas y devuelve el valor de la
# última expresión. Su espacio de nombres es aparte del de _dojo_run.
_consola = None

def _dojo_consola_reiniciar():
    global _consola
    from pyodide.console import Console
    class _Consola(Console):
        async def runcode(self, source, code):
            try:
                return await super().runcode(source, code)
            except SystemExit:
                # exit() no debe cerrar Pyodide: en la consola no hace nada.
                return None
    _consola = _Consola({"__name__": "__main__", "__builtins__": builtins}, filename="<console>")

def _dojo_consola_error(e):
    # Sólo los marcos escritos en la consola, como en la terminal.
    te = traceback.TracebackException.from_exception(e)
    te.stack = traceback.StackSummary.from_list([f for f in te.stack if f.filename == "<console>"])
    return "".join(te.format())

async def _dojo_consola(linea, sin_input):
    if _consola is None:
        _dojo_consola_reiniciar()
    def _input(prompt=""):
        # El worker no puede esperar al teclado sin bloquear la página.
        raise RuntimeError(sin_input)
    salida, errores = _Salida(), io.StringIO()
    antes = sys.stdout, sys.stderr, builtins.input
    sys.stdout, sys.stderr, builtins.input = salida, errores, _input
    valor = error = ""
    try:
        futuro = _consola.push(linea)
        estado = futuro.syntax_check
        if estado == "syntax-error":
            futuro.exception()  # marca la excepción como leída
            error = futuro.formatted_error
        elif estado == "complete":
            try:
                resultado = await futuro
            except BaseException as e:
                error = _dojo_consola_error(e)
            else:
                if resultado is not None:
                    _consola.globals["_"] = resultado
                    valor = repr(resultado)
    finally:
        sys.stdout, sys.stderr, builtins.input = antes
    if len(valor) > LIMITE:
        valor, salida.cortada = valor[:LIMITE], True
    return json.dumps({
        "estado": {"complete": "completo", "incomplete": "incompleto"}.get(estado, "error_sintaxis"),
        "salida": salida.getvalue(),
        "stderr": errores.getvalue(),
        "valor": valor,
        "error": error,
        "cortada": salida.cortada,
    })
`;

let pyodide: Pyodide | null = null;

const carga = loadPython()
  .then((p) => {
    pyodide = p;
    pyodide.runPython(PREPARACION);
    postMessage({ tipo: "listo" });
  })
  .catch((e) => postMessage({ tipo: "fallo_carga", mensaje: String(e) }));

async function consola(data: ConsoleRequest & { id: string }) {
  if (data.reiniciar) {
    pyodide!.runPython("_dojo_consola_reiniciar()");
    postMessage({ tipo: "consola", id: data.id, resultado: null });
    return;
  }
  const ejecutar = pyodide!.globals.get("_dojo_consola");
  try {
    const resultado: ConsoleResult = JSON.parse(await ejecutar(data.linea ?? "", data.sinInput));
    postMessage({ tipo: "consola", id: data.id, resultado });
  } finally {
    ejecutar.destroy();
  }
}

// Mensaje de la consola: { id, linea, sinInput } o { id, reiniciar: true }
// Respuesta: { tipo: "consola", id, resultado: { estado, salida, stderr, valor, error, cortada } | null }
// Mensaje: { id, codigo, casos: [{ entrada: [...] }, ...] }
// Respuesta: { tipo: "resultado", id, resultados: [{ salida, stderr, error, cortada }, ...] }
self.onmessage = async ({ data }: MessageEvent<(RunRequest | ConsoleRequest) & { id: string }>) => {
  await carga;
  if (!pyodide) return;
  if (!("codigo" in data)) return consola(data);
  const ejecutar = pyodide.globals.get("_dojo_run");
  const resultados: RunResult[] = [];
  try {
    for (const caso of data.casos) {
      const entrada = pyodide.toPy(caso.entrada || []);
      try {
        const token = data.stdin;
        const leer = token ? (salida: string) => leerLinea(data.id, token, salida) : undefined;
        resultados.push(JSON.parse(ejecutar(data.codigo, entrada, data.inputExhausted || "", leer)));
      } finally {
        entrada.destroy();
      }
    }
    postMessage({ tipo: "resultado", id: data.id, resultados });
  } finally {
    ejecutar.destroy();
  }
};
