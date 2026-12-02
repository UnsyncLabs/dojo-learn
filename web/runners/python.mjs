// @ts-check
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// The iframe and its workers use the dedicated localhost origin.

import { localizedError, t } from "../i18n.mjs";

export const TIMEOUT_MS = 5000;
export const TIMEOUT_COMPLETAR_MS = 4000;
const LOAD_TIMEOUT_MS = 45_000;

class WorkerFrame {
  /**
   * @param {string} mode
   * @param {() => void} [onReady]
   * @param {(error: Error) => void} [onFailure]
   */
  constructor(mode, onReady = () => {}, onFailure = () => {}) {
    this.frame = document.createElement("iframe");
    this.frame.hidden = true;
    this.frame.title = t("pythonFrame");
    this.frame.setAttribute("sandbox", "allow-scripts allow-same-origin");
    const url = new URL("/runner/runner.html", location.href);
    url.hostname = "localhost";
    url.hash = mode;
    this.frame.src = url.href;
    this.origin = url.origin;

    this.ready = new Promise((resolve, reject) => {
      this.resolveReady = resolve;
      this.rejectReady = reject;
    });
    // Callers still see a rejection when awaiting ready, even if loading fails
    // before anyone invokes Run or autocomplete.
    this.ready.catch(() => {});
    this.onFailure = onFailure;
    this.onMessage = (event) => {
      if (event.origin !== this.origin || event.source !== this.frame.contentWindow) return;
      const message = event.data;
      if (message?.tipo === "listo") {
        clearTimeout(this.loadTimer);
        this.resolveReady();
        onReady();
      } else if (message?.tipo === "fallo_carga") {
        const detail = typeof message.mensaje === "string" ? message.mensaje : "";
        this.close(localizedError("pythonLoadFailed", { detail }));
      } else if (this.pending && message?.tipo === this.pending.type && message.id === this.pending.id) {
        const pending = this.pending;
        this.pending = null;
        clearTimeout(pending.timer);
        pending.resolve(message);
      }
    };
    this.loadTimer = setTimeout(() => this.close(localizedError("pythonLoadTimeout")),
      LOAD_TIMEOUT_MS);
    addEventListener("message", this.onMessage);
    document.body.append(this.frame);
  }

  async request(payload, type, timeout) {
    await this.ready;
    if (this.closed) throw this.closed;
    this.cancelPending(localizedError("requestReplaced"));
    const id = crypto.randomUUID();
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => this.close(new RequestTimeout()), timeout);
      this.pending = { id, type, resolve, reject, timer };
      this.frame.contentWindow.postMessage({ tipo: "peticion", payload: { ...payload, id } },
        this.origin);
    });
  }

  cancelPending(error) {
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
    this.cancelPending(error);
    removeEventListener("message", this.onMessage);
    this.frame.remove();
    if (notify) this.onFailure(error);
  }
}

class RequestTimeout extends Error {}

export class Runner {
  /** @param {RunnerStatus} alCambiarEstado */
  constructor(alCambiarEstado) {
    this.alCambiarEstado = alCambiarEstado;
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

  async correr(codigo, entrada) {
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
  async completar(codigo, linea, columna) {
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
