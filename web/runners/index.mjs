// @ts-check
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// Registro de runners por lenguaje. El id coincide con `runner_web` de
// servidor/lenguajes.py. Se cargan bajo demanda (import dinámico) para no
// bajar Pyodide si estás en una ruta de otro lenguaje.

const RUNNERS = {
  python: () => import("./python.mjs"),
  rust: () => import("./rust.mjs"),
};

export async function crearRunner(lenguaje, alCambiarEstado, getLanguage, retry) {
  const cargar = RUNNERS[lenguaje];
  if (!cargar) return null;
  const modulo = await cargar();
  return new modulo.Runner(alCambiarEstado, getLanguage, retry);
}

// Autocompletado del editor, si el lenguaje lo tiene. null si no.
export async function crearCompletador(lenguaje) {
  const cargar = RUNNERS[lenguaje];
  if (!cargar) return null;
  const modulo = await cargar();
  return modulo.Completador ? new modulo.Completador() : null;
}
