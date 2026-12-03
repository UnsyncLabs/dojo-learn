// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// Registro de runners por lenguaje. El id coincide con `runner_web` de
// servidor/lenguajes.py. Se cargan bajo demanda (import dinámico) para no
// bajar Pyodide si estás en una ruta de otro lenguaje.

import type { CompiledLanguage } from "./compiled.js";
import type { LanguageRunner, RunnerLanguage, RunnerStatus } from "../types/runner.js";

const RUNNERS: Partial<Record<string, () => Promise<RunnerModule>>> = {
  python: () => import("./python.js"),
  rust: () => import("./rust.js"),
  cpp: () => import("./compiled.js"),
  java: () => import("./compiled.js"),
};

interface RunnerModule {
  Runner: new (status: RunnerStatus, language: RunnerLanguage, retry: boolean, compiled?: CompiledLanguage) => LanguageRunner;
  Completador?: typeof import("./python.js").Completador;
}

export async function crearRunner(lenguaje: string, alCambiarEstado: RunnerStatus,
  getLanguage: RunnerLanguage, retry: boolean) {
  const cargar = RUNNERS[lenguaje];
  if (!cargar) return null;
  const modulo = await cargar();
  const compiled = lenguaje === "cpp" || lenguaje === "java" ? lenguaje : undefined;
  return new modulo.Runner(alCambiarEstado, getLanguage, retry, compiled);
}

// Autocompletado del editor, si el lenguaje lo tiene. null si no.
export async function crearCompletador(lenguaje: string) {
  const cargar = RUNNERS[lenguaje];
  if (!cargar) return null;
  const modulo = await cargar();
  return modulo.Completador ? new modulo.Completador() : null;
}
