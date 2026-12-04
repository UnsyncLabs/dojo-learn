// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// The iframe and its workers use the dedicated localhost origin.

import { localizedError, t } from "../i18n.js";
import { RequestTimeout, WorkerFrame } from "./frame.js";

import type { LanguageRunner, RunResult, RunnerStatus } from "../types/runner.js";

export const TIMEOUT_MS = 5000;
export const TIMEOUT_COMPLETAR_MS = 4000;

export class Runner implements LanguageRunner {
  listo = false;
  private bridge!: WorkerFrame;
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
