// Escrito con Codex (gpt-6.2-sol)

import { localizedError, t } from "../i18n.js";

import type { Status } from "../types/api.js";
import type { LanguageRunner, RunCase, RunResult, RunnerLanguage, RunnerState, RunnerStatus } from "../types/runner.js";

export type CompiledLanguage = "rust" | "cpp" | "java";

const names = { rust: "Rust", cpp: "C++", java: "Java" };

interface CompiledReply {
  codigo?: string;
  detail?: string;
  compilacion?: RunResult;
  casos: RunResult[];
}

const BUSY_RETRIES = 3;
const BUSY_DELAY_MS = 250;

export async function retryBusy<T>(request: () => Promise<T>, isBusy: (result: T) => boolean, signal: AbortSignal) {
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

  constructor(
    private onStatus: RunnerStatus,
    private getLanguage: RunnerLanguage = () => undefined,
    retry = false,
    private language: CompiledLanguage = "rust",
  ) {
    this.loadStatus(retry);
  }

  endpoint(path: string, query = new URLSearchParams()) {
    const language = this.getLanguage();
    if (language) query.set("lang", language);
    return query.size ? `${path}?${query}` : path;
  }

  showStatus(key: string, state: RunnerState) {
    const text = () => t(key, { language: names[this.language] });
    this.onStatus(text(), state, text);
  }

  messageKey(suffix: string) {
    return (this.language === "rust" ? "rust" : "compiled") + suffix;
  }

  async loadStatus(retry: boolean) {
    this.showStatus(this.messageKey("Checking"), "");
    try {
      const query = new URLSearchParams(retry ? { reintentar: "true" } : {});
      const { signal } = this.controller;
      const status = await retryBusy(async () => {
        const response = await fetch(this.endpoint("/api/estado", query), { cache: "no-store", signal });
        if (!response.ok) throw new Error();
        const { comprobaciones }: Status = await response.json();
        return comprobaciones[this.language];
      }, (status) => status.estado === "aviso", signal);
      if (signal.aborted) return;
      this.listo = status.estado === "ok";
      let unavailable = this.messageKey("Unavailable");
      if (status.codigo === "rust_no_sandbox" || status.codigo === "compiled_no_sandbox") {
        unavailable = this.messageKey("NoSandbox");
      } else if (status.rustc_instalado === false) {
        unavailable = "rustCompilerMissing";
      } else if (status.codigo === "cpp_missing" || status.codigo === "java_missing") {
        unavailable = status.codigo === "cpp_missing" ? "cppCompilerMissing" : "javaCompilerMissing";
      }
      const key = { ok: this.messageKey("Ready"), aviso: this.messageKey("CheckFailed"), falta: unavailable }[status.estado];
      this.showStatus(key, this.listo ? "ok" : "mal");
    } catch {
      if (!this.controller.signal.aborted) this.showStatus(this.messageKey("CheckFailed"), "mal");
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
    let data: CompiledReply;
    try {
      const { signal } = this.controller;
      const body = JSON.stringify({ lenguaje: this.language, codigo, casos });
      ({ response, data } = await retryBusy(async () => {
        const response = await fetch(this.endpoint("/api/ejecutar"), {
          method: "POST", headers: { "Content-Type": "application/json" }, body, signal,
        });
        return { response, data: await response.json() as CompiledReply };
      }, ({ response, data }) => response.status === 429 && (data.codigo === "rust_busy" || data.codigo === "compiled_busy"), signal));
    } catch {
      this.listo = false;
      if (!this.controller.signal.aborted) this.showStatus(this.messageKey("ConnectFailed"), "mal");
      throw localizedError(this.messageKey("ConnectFailed"), { language: names[this.language] });
    }
    if (response.status === 503) {
      this.listo = false;
      const missingSandbox = data.codigo === "rust_no_sandbox" || data.codigo === "compiled_no_sandbox";
      const key = this.messageKey(missingSandbox ? "NoSandbox" : "Unavailable");
      this.showStatus(key, "mal");
      throw new Error(data.detail || t(key, { language: names[this.language] }));
    }
    if (!response.ok) return failed(data.detail || t(this.messageKey("RunFailed"), { language: names[this.language] }));
    if (data.compilacion) return failed(data.compilacion.error, { ...data.compilacion, compilacion: true });
    return data.casos;
  }

  detener() {
    this.listo = false;
    this.controller.abort();
  }
}
