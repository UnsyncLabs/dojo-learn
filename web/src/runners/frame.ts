// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// The iframe and its workers use the dedicated localhost origin.

import { localizedError, t } from "../i18n.js";

import type { InputRequest, RequestType, WorkerMessage, WorkerProtocol, WorkerReply } from "../types/runner.js";

const LOAD_TIMEOUT_MS = 45_000;

interface PendingRequest {
  id: string;
  type: RequestType;
  resolve: (message: WorkerMessage) => void;
  reject: (error: Error) => void;
  timer: ReturnType<typeof setTimeout>;
  timeout: number;
  onInput?: (message: InputRequest) => void;
}

export class WorkerFrame {
  private frame: HTMLIFrameElement;
  private origin: string;
  readonly ready: Promise<void>;
  // The Promise executor assigns both handlers synchronously.
  private resolveReady!: () => void;
  private rejectReady!: (error: Error) => void;
  private loadTimer: ReturnType<typeof setTimeout>;
  private pending: PendingRequest | null = null;
  private onMessage: (event: MessageEvent<WorkerMessage | null>) => void;
  closed?: Error;

  constructor(private mode: "run" | "complete" | "cpp" | "java" | "rust" | "pdf", onReady: () => void = () => {},
    private onFailure: (error: Error) => void = () => {}, assets?: string) {
    const compiled = mode !== "run" && mode !== "complete";
    this.frame = document.createElement("iframe");
    this.frame.hidden = true;
    this.frame.title = t(compiled ? mode + "Frame" : "pythonFrame");
    this.frame.setAttribute("sandbox", "allow-scripts allow-same-origin");
    const url = new URL("/runner/runner.html", location.href);
    url.hostname = "localhost";
    url.hash = assets ? new URLSearchParams({ [mode]: assets }).toString() : mode;
    this.frame.src = url.href;
    this.origin = url.origin;

    this.ready = new Promise((resolve, reject) => {
      this.resolveReady = resolve;
      this.rejectReady = reject;
    });
    // Callers still see a rejection when awaiting ready, even if loading fails
    // before anyone invokes Run or autocomplete.
    this.ready.catch(() => {});
    this.onMessage = (event) => {
      if (event.origin !== this.origin || event.source !== this.frame.contentWindow) return;
      const message = event.data;
      if (message?.tipo === "listo") {
        clearTimeout(this.loadTimer);
        this.resolveReady();
        onReady();
      } else if (message?.tipo === "fallo_carga") {
        const detail = typeof message.mensaje === "string" ? message.mensaje : "";
        this.close(localizedError(compiled ? mode + "WasmFailed" : "pythonLoadFailed", { detail }));
      } else if (this.pending && message?.tipo === "entrada" && message.id === this.pending.id) {
        // The worker waits for the learner: no time limit until the next line arrives.
        clearTimeout(this.pending.timer);
        this.pending.onInput?.(message);
      } else if (this.pending && message?.tipo === this.pending.type && message.id === this.pending.id) {
        const pending = this.pending;
        this.pending = null;
        clearTimeout(pending.timer);
        pending.resolve(message);
      }
    };
    this.loadTimer = setTimeout(() => this.close(localizedError(compiled ? mode + "WasmLoadTimeout" : "pythonLoadTimeout")),
      LOAD_TIMEOUT_MS);
    addEventListener("message", this.onMessage);
    document.body.append(this.frame);
  }

  async request<T extends RequestType>(payload: WorkerProtocol[T]["request"], type: T, timeout: number,
    transfer: Transferable[] = [], onInput?: (message: InputRequest) => void) {
    await this.ready;
    if (this.closed) throw this.closed;
    this.cancelPending(localizedError("requestReplaced"));
    const id = crypto.randomUUID();
    return new Promise<WorkerReply<T>>((resolve, reject) => {
      const timer = setTimeout(() => this.close(new RequestTimeout(timeout, this.mode)), timeout);
      this.pending = { id, type, resolve: (message) => resolve(message as WorkerMessage & WorkerReply<T>), reject, timer,
        timeout, onInput };
      this.frame.contentWindow!.postMessage({ tipo: "peticion", payload: { ...payload, id } },
        this.origin, transfer);
    });
  }

  // The learner answered input(): the program runs again under the time limit.
  resumeTimer() {
    const pending = this.pending;
    if (!pending) return;
    clearTimeout(pending.timer);
    pending.timer = setTimeout(() => this.close(new RequestTimeout(pending.timeout, this.mode)), pending.timeout);
  }

  cancel(error = localizedError(this.mode + "WasmCancelled")) {
    if (this.pending && this.mode !== "run" && this.mode !== "complete") {
      this.frame.contentWindow?.postMessage({ tipo: "cancelar" }, this.origin);
    }
    this.cancelPending(error);
  }

  private cancelPending(error: Error) {
    if (!this.pending) return;
    clearTimeout(this.pending.timer);
    this.pending.reject(error);
    this.pending = null;
  }

  close(error = localizedError("pythonStopped"), notify = true) {
    if (this.closed) return;
    this.closed = error;
    clearTimeout(this.loadTimer);
    this.rejectReady(error);
    if (this.mode === "cpp" || this.mode === "rust") this.cancel(error);
    else this.cancelPending(error);
    removeEventListener("message", this.onMessage);
    this.frame.remove();
    if (notify) this.onFailure(error);
  }
}

export class RequestTimeout extends Error {
  constructor(timeout: number, mode: string) {
    super(`The ${mode} runner did not respond within ${timeout / 1_000} seconds.`);
    this.name = "RequestTimeout";
  }
}
