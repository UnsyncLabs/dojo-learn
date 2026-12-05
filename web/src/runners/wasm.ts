// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { localizedError, t } from "../i18n.js";
import { Runner as NativeRunner, retryBusy, type CompiledLanguage } from "./compiled.js";
import { supportsCppExceptions } from "./cpp-exceptions.js";
import { RequestTimeout, WorkerFrame } from "./frame.js";
import { wasmRequestTimeout } from "./wasm-limits.js";

import type { LanguageRunner, RunCase, RunResult, RunnerLanguage, RunnerState, RunnerStatus } from "../types/runner.js";

type WasmStatus = { estado: "native" } | { estado: "available" | "downloadable"; assets?: string };
type RustReply = { wasm?: string; compilacion?: Omit<RunResult, "salida">; detail?: string };
const names = { cpp: "C++", java: "Java", rust: "Rust" };

export class WasmRunner implements LanguageRunner {
  private controller = new AbortController();
  private native?: NativeRunner;
  private frame?: WorkerFrame;
  private ready = false;
  private compileJob?: AbortController;

  constructor(private onStatus: RunnerStatus, private language: RunnerLanguage,
    retry: boolean, private tool: CompiledLanguage) {
    void this.load(retry);
  }

  get listo() {
    return this.native?.listo ?? this.ready;
  }

  get cancelar() {
    const frame = this.frame;
    return frame ? () => {
      this.compileJob?.abort(localizedError("rustWasmCancelled"));
      frame.cancel();
    } : undefined;
  }

  private show(key: string, state: RunnerState = "") {
    const translate = () => t(key);
    this.onStatus(translate(), state, translate);
  }

  private async load(retry: boolean) {
    const { signal } = this.controller;
    const lang = this.language();
    const params = new URLSearchParams();
    if (lang) params.set("lang", lang);
    if (retry) params.set("reintentar", "true");
    const exnref = this.tool === "cpp" && supportsCppExceptions();
    if (exnref) params.set("exnref", "true");
    const query = params.size ? "?" + params.toString() : "";
    const endpoint = `/api/${this.tool}-wasm${query}`;
    const keys = this.tool + "Wasm";
    const checking = () => t("compiledChecking", { language: names[this.tool] });
    this.onStatus(checking(), "", checking);
    try {
      const response = await fetch(endpoint, { cache: "no-store", signal });
      if (!response.ok) {
        if (this.tool === "rust" && response.status === 503) {
          const { codigo } = await response.json();
          if (!signal.aborted) this.show(codigo === "rust_macos_pending" ? "rustMacosPending" : keys + "Failed", "mal");
          return;
        }
        throw new Error();
      }
      const status: WasmStatus = await response.json();
      signal.throwIfAborted();
      if (status.estado === "native") {
        this.native = new NativeRunner(this.onStatus, this.language, this.tool === "rust" && retry, this.tool);
        return;
      }
      if (status.estado === "downloadable") {
        if (!retry || !window.confirm(t(exnref ? "cppWasmExnrefConsent" : keys + "Consent"))) {
          this.show(keys + "Downloadable", "downloadable");
          return;
        }
        this.show(keys + "Downloading");
        const downloaded = await fetch(endpoint, { method: "POST", signal });
        if (!downloaded.ok) {
          this.show(keys + "DownloadFailed", "mal");
          return;
        }
        signal.throwIfAborted();
      }
      this.frame = new WorkerFrame(this.tool, () => {
        this.ready = true;
        this.show(keys + "Ready", "ok");
      }, (error) => {
        if (error instanceof RequestTimeout) console.error(error);
        this.ready = false;
        this.show(keys + "Failed", "mal");
      }, status.assets);
    } catch {
      if (!signal.aborted) this.show(keys + "Failed", "mal");
    }
  }

  private async compileRust(codigo: string, signal: AbortSignal): Promise<Uint8Array | RunResult> {
    const url = new URL("/api/rust-wasm/compile", location.href);
    const lang = this.language();
    if (lang) url.searchParams.set("lang", lang);
    const reply = await retryBusy(() => fetch(url, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ codigo }), signal,
    }), (response) => response.status === 429, signal);
    const data: RustReply = await reply.json();
    signal.throwIfAborted();
    if (data.compilacion) return { salida: "", ...data.compilacion, compilacion: true };
    if (!reply.ok) return { salida: "", stderr: "", cortada: false, error: data.detail || t("rustWasmFailed") };
    if (!data.wasm) throw localizedError("rustWasmFailed");
    const binary = atob(data.wasm);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }

  async correr(codigo: string, entrada: string[]): Promise<RunResult> {
    return (await this.correrCasos(codigo, [{ entrada }]))[0];
  }

  async correrCasos(codigo: string, casos: RunCase[]): Promise<RunResult[]> {
    if (this.native) return this.native.correrCasos(codigo, casos);
    const keys = this.tool + "Wasm";
    if (!this.frame) throw localizedError(keys + "Failed");
    let wasm: Uint8Array | undefined;
    if (this.tool === "rust") {
      this.compileJob?.abort(localizedError("requestReplaced"));
      this.frame.cancel(localizedError("requestReplaced"));
      const job = new AbortController();
      this.compileJob = job;
      try {
        const compiled = await this.compileRust(codigo, job.signal);
        if (!(compiled instanceof Uint8Array)) return casos.map(() => ({ ...compiled }));
        wasm = compiled;
      } catch (error) {
        if (job.signal.aborted) throw job.signal.reason;
        throw error;
      } finally {
        if (this.compileJob === job) this.compileJob = undefined;
      }
    }
    // The frame applies separate compile and case deadlines and terminates each worker.
    const { resultados } = await this.frame.request({ codigo: wasm ? "" : codigo, casos, inputExhausted: "", wasm },
      "resultado", wasmRequestTimeout(this.tool, casos.length));
    for (const diagnostic of new Set(resultados.map((result) => result.diagnostic))) {
      if (diagnostic) console.error(`${names[this.tool]} WebAssembly:\n${diagnostic}`);
    }
    if (resultados.some(({ error }) => error === keys + "Failed")) {
      this.ready = false;
      this.show(keys + "Failed", "mal");
    }
    return resultados.map((result) => ({ ...result, error: result.error ? t(result.error) : "" }));
  }

  detener() {
    this.controller.abort();
    this.compileJob?.abort(localizedError("rustWasmCancelled"));
    this.native?.detener();
    this.ready = false;
    this.frame?.close(undefined, false);
  }
}
