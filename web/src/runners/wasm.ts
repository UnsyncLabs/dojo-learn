// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { localizedError, t } from "../i18n.js";
import { Runner as NativeRunner } from "./compiled.js";
import { supportsCppExceptions } from "./cpp-exceptions.js";
import { WorkerFrame } from "./frame.js";

import type { LanguageRunner, RunCase, RunResult, RunnerLanguage, RunnerState, RunnerStatus } from "../types/runner.js";

type WasmStatus = { estado: "native" } | { estado: "available" | "downloadable"; assets: string };

export class WasmRunner implements LanguageRunner {
  private controller = new AbortController();
  private native?: NativeRunner;
  private frame?: WorkerFrame;
  private ready = false;

  constructor(private onStatus: RunnerStatus, private language: RunnerLanguage,
    retry: boolean, private tool: "cpp" | "java") {
    void this.load(retry);
  }

  get listo() {
    return this.native?.listo ?? this.ready;
  }

  get cancelar() {
    const frame = this.frame;
    return frame ? () => frame.cancel() : undefined;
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
    const checking = () => t("compiledChecking", { language: this.tool === "cpp" ? "C++" : "Java" });
    this.onStatus(checking(), "", checking);
    try {
      const response = await fetch(endpoint, { cache: "no-store", signal });
      if (!response.ok) throw new Error();
      const status: WasmStatus = await response.json();
      signal.throwIfAborted();
      if (status.estado === "native") {
        this.native = new NativeRunner(this.onStatus, this.language, false, this.tool);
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
      }, () => {
        this.ready = false;
        this.show(keys + "Failed", "mal");
      }, status.assets);
    } catch {
      if (!signal.aborted) this.show(keys + "Failed", "mal");
    }
  }

  async correr(codigo: string, entrada: string[]): Promise<RunResult> {
    return (await this.correrCasos(codigo, [{ entrada }]))[0];
  }

  async correrCasos(codigo: string, casos: RunCase[]): Promise<RunResult[]> {
    if (this.native) return this.native.correrCasos(codigo, casos);
    const keys = this.tool + "Wasm";
    if (!this.frame) throw localizedError(keys + "Failed");
    // The frame applies separate compile and case deadlines and terminates each worker.
    const { resultados } = await this.frame.request({ codigo, casos, inputExhausted: "" }, "resultado",
      this.tool === "cpp" ? 80_000 : 110_000);
    if (resultados.some(({ error }) => error === keys + "Failed")) {
      this.ready = false;
      this.show(keys + "Failed", "mal");
    }
    return resultados.map((result) => ({ ...result, error: result.error ? t(result.error) : "" }));
  }

  detener() {
    this.controller.abort();
    this.native?.detener();
    this.ready = false;
    this.frame?.close(undefined, false);
  }
}
