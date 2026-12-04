// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { localizedError, t } from "../i18n.js";
import { Runner as NativeRunner } from "./compiled.js";
import { WorkerFrame } from "./frame.js";

import type { LanguageRunner, RunCase, RunResult, RunnerLanguage, RunnerState, RunnerStatus } from "../types/runner.js";

type CppStatus = { estado: "native" } | { estado: "available" | "downloadable"; assets: string };

export class Runner implements LanguageRunner {
  private controller = new AbortController();
  private native?: NativeRunner;
  private frame?: WorkerFrame;
  private ready = false;

  constructor(private onStatus: RunnerStatus, private language: RunnerLanguage, retry: boolean) {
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
    const translate = () => t(key, { language: "C++" });
    this.onStatus(translate(), state, translate);
  }

  private async load(retry: boolean) {
    const { signal } = this.controller;
    const lang = this.language();
    const params = new URLSearchParams();
    if (lang) params.set("lang", lang);
    if (retry) params.set("reintentar", "true");
    const query = params.size ? "?" + params.toString() : "";
    this.show("compiledChecking");
    try {
      const response = await fetch("/api/cpp-wasm" + query, { cache: "no-store", signal });
      if (!response.ok) throw new Error();
      const status: CppStatus = await response.json();
      signal.throwIfAborted();
      if (status.estado === "native") {
        this.native = new NativeRunner(this.onStatus, this.language, false, "cpp");
        return;
      }
      if (status.estado === "downloadable") {
        if (!retry || !window.confirm(t("cppWasmConsent"))) {
          this.show("cppWasmDownloadable", "downloadable");
          return;
        }
        this.show("cppWasmDownloading");
        const downloaded = await fetch("/api/cpp-wasm" + query, { method: "POST", signal });
        if (!downloaded.ok) {
          this.show("cppWasmDownloadFailed", "mal");
          return;
        }
        signal.throwIfAborted();
      }
      this.frame = new WorkerFrame("cpp", () => {
        this.ready = true;
        this.show("cppWasmReady", "ok");
      }, () => {
        this.ready = false;
        this.show("cppWasmFailed", "mal");
      }, status.assets);
    } catch {
      if (!signal.aborted) this.show("cppWasmFailed", "mal");
    }
  }

  async correr(codigo: string, entrada: string[]): Promise<RunResult> {
    return (await this.correrCasos(codigo, [{ entrada }]))[0];
  }

  async correrCasos(codigo: string, casos: RunCase[]): Promise<RunResult[]> {
    if (this.native) return this.native.correrCasos(codigo, casos);
    if (!this.frame) throw localizedError("cppWasmFailed");
    // The frame applies separate compile and case deadlines and terminates each worker.
    const { resultados } = await this.frame.request({ codigo, casos, inputExhausted: "" }, "resultado", 80_000);
    if (resultados.some(({ error }) => error === "cppWasmFailed")) {
      this.ready = false;
      this.show("cppWasmFailed", "mal");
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
