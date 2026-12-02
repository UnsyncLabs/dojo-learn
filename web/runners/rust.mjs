// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex

import { localizedError, t } from "../i18n.mjs";

export class Runner {
  constructor(alCambiarEstado, getLanguage = () => undefined, retry = false) {
    this.getLanguage = getLanguage;
    this.controller = new AbortController();
    this.onStatus = alCambiarEstado;
    this.listo = false;
    this.loadStatus(retry);
  }

  endpoint(path, query = new URLSearchParams()) {
    const language = this.getLanguage();
    if (language) query.set("lang", language);
    return query.size ? `${path}?${query}` : path;
  }

  showStatus(key, state) {
    this.onStatus(t(key), state, () => t(key));
  }

  async loadStatus(retry) {
    this.showStatus("rustChecking", "");
    try {
      const query = new URLSearchParams(retry ? { reintentar: "true" } : {});
      const response = await fetch(this.endpoint("/api/estado", query), {
        cache: "no-store",
        signal: this.controller.signal,
      });
      if (!response.ok) throw new Error();
      const { comprobaciones: { rust } } = await response.json();
      if (this.controller.signal.aborted) return;
      this.listo = rust.estado === "ok";
      const unavailable = rust.codigo === "rust_no_sandbox" ? "rustNoSandbox"
        : rust.rustc_instalado === false ? "rustCompilerMissing" : "rustUnavailable";
      const key = { ok: "rustReady", aviso: "rustBusy", falta: unavailable }[rust.estado];
      this.showStatus(key, this.listo ? "ok" : "mal");
    } catch {
      if (!this.controller.signal.aborted) this.showStatus("rustCheckFailed", "mal");
    }
  }

  async correr(codigo, entrada) {
    return (await this.correrCasos(codigo, [{ entrada }]))[0];
  }

  async correrCasos(codigo, casos) {
    const failed = (message, flags = {}) => casos.map(() => ({
      salida: "", stderr: "", cortada: false, agotado: false, ...flags, error: message,
    }));
    let response;
    let data;
    try {
      response = await fetch(this.endpoint("/api/ejecutar"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lenguaje: "rust", codigo, casos }),
        signal: this.controller.signal,
      });
      data = await response.json();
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
