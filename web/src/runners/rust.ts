// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { localizedError, t } from "../i18n.js";

import type { Status } from "../types/api.js";
import type { LanguageRunner, RunCase, RunResult, RunnerLanguage, RunnerState, RunnerStatus } from "../types/runner.js";

interface RustReply {
  codigo?: string;
  detail?: string;
  compilacion?: RunResult;
  casos: RunResult[];
}

const BUSY_RETRIES = 3;
const BUSY_DELAY_MS = 250;

async function retryBusy<T>(request: () => Promise<T>, isBusy: (result: T) => boolean, signal: AbortSignal) {
  signal.throwIfAborted();
  let result = await request();
  for (let retry = 0; retry < BUSY_RETRIES && isBusy(result); retry++) {
    await new Promise((resolve) => setTimeout(resolve, BUSY_DELAY_MS));
    signal.throwIfAborted();
    result = await request();
  }
  return result;
}

export class Runner implements LanguageRunner {
  private controller = new AbortController();
  listo = false;

  constructor(private onStatus: RunnerStatus, private getLanguage: RunnerLanguage = () => undefined, retry = false) {
    this.loadStatus(retry);
  }

  endpoint(path: string, query = new URLSearchParams()) {
    const language = this.getLanguage();
    if (language) query.set("lang", language);
    return query.size ? `${path}?${query}` : path;
  }

  showStatus(key: string, state: RunnerState) {
    this.onStatus(t(key), state, () => t(key));
  }

  async loadStatus(retry: boolean) {
    this.showStatus("rustChecking", "");
    try {
      const query = new URLSearchParams(retry ? { reintentar: "true" } : {});
      const { signal } = this.controller;
      const rust = await retryBusy(async () => {
        const response = await fetch(this.endpoint("/api/estado", query), { cache: "no-store", signal });
        if (!response.ok) throw new Error();
        const { comprobaciones }: Status = await response.json();
        return comprobaciones.rust;
      }, (status) => status.estado === "aviso", signal);
      if (signal.aborted) return;
      this.listo = rust.estado === "ok";
      const unavailable = rust.codigo === "rust_no_sandbox" ? "rustNoSandbox"
        : rust.rustc_instalado === false ? "rustCompilerMissing" : "rustUnavailable";
      const key = { ok: "rustReady", aviso: "rustCheckFailed", falta: unavailable }[rust.estado];
      this.showStatus(key, this.listo ? "ok" : "mal");
    } catch {
      if (!this.controller.signal.aborted) this.showStatus("rustCheckFailed", "mal");
    }
  }

  async correr(codigo: string, entrada: string[]) {
    return (await this.correrCasos(codigo, [{ entrada }]))[0];
  }

  async correrCasos(codigo: string, casos: RunCase[]): Promise<RunResult[]> {
    const failed = (message: string, flags: Partial<RunResult> = {}) => casos.map(() => ({
      salida: "", stderr: "", cortada: false, agotado: false, ...flags, error: message,
    }));
    let response: Response;
    let data: RustReply;
    try {
      const { signal } = this.controller;
      const body = JSON.stringify({ lenguaje: "rust", codigo, casos });
      ({ response, data } = await retryBusy(async () => {
        const response = await fetch(this.endpoint("/api/ejecutar"), {
          method: "POST", headers: { "Content-Type": "application/json" }, body, signal,
        });
        return { response, data: await response.json() as RustReply };
      }, ({ response, data }) => response.status === 429 && data.codigo === "rust_busy", signal));
    } catch {
      this.listo = false;
      if (!this.controller.signal.aborted) this.showStatus("rustConnectFailed", "mal");
      throw localizedError("rustConnectFailed");
    }
    if (response.status === 503) {
      this.listo = false;
      this.showStatus(data.codigo === "rust_no_sandbox" ? "rustNoSandbox" : "rustUnavailable", "mal");
      throw new Error(data.detail || t("rustUnavailable"));
    }
    if (!response.ok) return failed(data.detail || t("rustRunFailed"));
    if (data.compilacion) return failed(data.compilacion.error, data.compilacion);
    return data.casos;
  }

  detener() {
    this.listo = false;
    this.controller.abort();
  }
}
