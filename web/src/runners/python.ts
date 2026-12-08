// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// The iframe and its workers use the dedicated localhost origin.

import { localizedError, t } from "../i18n.js";
import { RequestTimeout, WorkerFrame } from "./frame.js";

import type { ConsoleResult, LanguageRunner, RunResult, RunnerStatus } from "../types/runner.js";

export const TIMEOUT_MS = 5000;
export const TIMEOUT_COMPLETAR_MS = 4000;

export class Runner implements LanguageRunner {
  listo = false;
  private bridge!: WorkerFrame;
  private stdin: string | null = null;
  promesaListo!: Promise<void>;

  constructor(private alCambiarEstado: RunnerStatus) {
    this.createFrame();
  }

  createFrame() {
    this.listo = false;
    this.alCambiarEstado(t("pythonLoading"), "", () => t("pythonLoading"));
    this.bridge = new WorkerFrame("run", () => {
      this.listo = true;
      this.alCambiarEstado(t("pythonReady"), "ok", () => t("pythonReady"));
    }, (error) => {
      this.listo = false;
      if (error instanceof RequestTimeout) this.createFrame();
      else this.alCambiarEstado(error.message, "mal", () => error.message);
    });
    this.promesaListo = this.bridge.ready;
  }

  async correr(codigo: string, entrada: string[]): Promise<RunResult> {
    try {
      const { resultados } = await this.bridge.request({ codigo, casos: [{ entrada }], inputExhausted: t("inputExhausted") },
        "resultado", TIMEOUT_MS);
      return resultados[0];
    } catch (error) {
      if (!(error instanceof RequestTimeout)) throw error;
      return { salida: "", stderr: "", cortada: false, agotado: true,
        error: t("pythonTimeout", { seconds: TIMEOUT_MS / 1000 }) };
    }
  }

  // Run with a live input(): lines from the box first, then the learner types
  // the rest while the program waits. alEsperar gets the output printed so far.
  async correrInteractivo(codigo: string, entrada: string[], alEsperar: (salida: string) => void): Promise<RunResult> {
    let token: string;
    try {
      const respuesta = await fetch("/api/stdin", { method: "POST" });
      if (!respuesta.ok) throw new Error(String(respuesta.status));
      ({ token } = await respuesta.json());
    } catch {
      return this.correr(codigo, entrada);
    }
    this.stdin = token;
    try {
      const { resultados } = await this.bridge.request({ codigo, casos: [{ entrada }],
        inputExhausted: t("inputExhausted"), stdin: token }, "resultado", TIMEOUT_MS, [],
      (mensaje) => alEsperar(mensaje.salida));
      return resultados[0];
    } catch (error) {
      if (!(error instanceof RequestTimeout)) throw error;
      return { salida: "", stderr: "", cortada: false, agotado: true,
        error: t("pythonTimeout", { seconds: TIMEOUT_MS / 1000 }) };
    } finally {
      this.stdin = null;
      void fetch(`/api/stdin/${encodeURIComponent(token)}`, { method: "DELETE" }).catch(() => {});
    }
  }

  async enviarLinea(linea: string) {
    if (!this.stdin) return false;
    this.bridge.resumeTimer();
    const respuesta = await fetch(`/api/stdin/${encodeURIComponent(this.stdin)}`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ linea }),
    });
    return respuesta.ok;
  }

  // Stop button: replace the worker, which also ends a program waiting in input().
  cancelar = () => {
    this.bridge.close(localizedError("pythonStopped"), false);
    this.createFrame();
  };

  // One line of the interactive console. A line that runs out of time
  // replaces the worker, so the console's variables are gone.
  async consola(linea: string): Promise<ConsoleResult> {
    try {
      const { resultado } = await this.bridge.request({ linea, sinInput: t("consoleNoInput") }, "consola", TIMEOUT_MS);
      return resultado!;
    } catch (error) {
      if (!(error instanceof RequestTimeout)) throw error;
      return { estado: "completo", salida: "", stderr: "", valor: "", cortada: false, reiniciada: true,
        error: t("consoleTimeout", { seconds: TIMEOUT_MS / 1000 }) };
    }
  }

  async reiniciarConsola() {
    await this.bridge.request({ reiniciar: true, sinInput: "" }, "consola", TIMEOUT_MS);
  }

  detener() {
    this.listo = false;
    this.bridge.close(undefined, false);
  }
}

export class Completador {
  private stopped = false;
  private bridge?: WorkerFrame;

  async completar(codigo: string, linea: number, columna: number) {
    if (this.stopped) return [];
    if (!this.bridge || this.bridge.closed) this.bridge = new WorkerFrame("complete");
    try {
      const { lista } = await this.bridge.request({ codigo, linea, columna },
        "completado", TIMEOUT_COMPLETAR_MS);
      return lista;
    } catch {
      return [];
    }
  }

  detener() {
    this.stopped = true;
    this.bridge?.close(undefined, false);
  }
}
