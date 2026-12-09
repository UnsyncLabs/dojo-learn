// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import { localizedError, t } from "./i18n.js";
import { supportsCppExceptions } from "./runners/cpp-exceptions.js";
import type { Api } from "./types/api.js";

export interface LanguageStatus {
  id: string;
  nombre: string;
  disponible: boolean;
  estado?: string;
  download_bytes?: number;
  cached_bytes?: number;
  installed_bytes?: number;
}

type Action = "download" | "remove";
type Activity = { action: Action; failed: boolean };

const managed = new Set(["python", "cpp", "java", "rust", "pdf"]);
const size = (bytes: number) => new Intl.NumberFormat(document.documentElement.lang,
  { maximumFractionDigits: 1 }).format(bytes / 1_000_000);

export function downloadEndpoint(id: string, exnref: boolean) {
  if (id === "pdf") return "/api/pdf-reader";
  return managed.has(id) ? `/api/${id}-wasm${id === "cpp" && exnref ? "?exnref=true" : ""}` : undefined;
}

export function downloadAction(language: LanguageStatus) {
  return language.estado === "downloadable" && managed.has(language.id) && language.download_bytes !== undefined;
}

function downloadLabel(language: LanguageStatus) {
  return t("languageDownload", { size: size(language.download_bytes ?? 0) });
}

function diskUsage(language: LanguageStatus) {
  return language.installed_bytes
    ? t("languageDiskUsage", { size: size(language.installed_bytes) })
    : "";
}

function button(label: string, click: () => void) {
  const control = document.createElement("button");
  control.type = "button";
  control.className = "btn";
  control.textContent = label;
  control.onclick = click;
  return control;
}

export class LanguageManager {
  readonly query = supportsCppExceptions() ? "?exnref=true" : "";
  private languages: LanguageStatus[] = [];
  private request = 0;
  private loadingFailed = false;
  private readonly activity = new Map<string, Activity>();

  constructor(private api: Api, private settings: HTMLElement, private dialog: HTMLDialogElement,
    private changed: (id?: string) => void) {}

  ready(id: string) {
    return this.languages.find((item) => item.id === id)?.disponible === true;
  }

  name(id: string | null) {
    return this.languages.find((item) => item.id === id)?.nombre ?? id ?? "";
  }

  async refresh() {
    const request = ++this.request;
    const list = await this.api<LanguageStatus[]>("/api/lenguajes?componentes=true" + (this.query ? "&exnref=true" : "")).catch(() => null);
    if (request === this.request) {
      this.loadingFailed = list === null;
      if (list) this.languages = list;
      this.renderSettings();
      this.changed();
    }
    return list ?? this.languages;
  }

  renderSettings() {
    const supported = this.languages.filter(({ id, estado }) => id !== "rust" || estado !== undefined);
    const nodes = supported.map((language) => {
      const row = document.createElement("div");
      const name = document.createElement("dt");
      name.textContent = language.nombre;
      const details = document.createElement("dd");
      const status = document.createElement("span");
      const actions = document.createElement("div");
      actions.className = "language-actions";
      const cached = language.cached_bytes;
      status.textContent = cached
        ? t("languageStored", { size: size(cached) })
        : t(language.disponible ? "environmentReady" : language.estado === "downloadable"
          ? "environmentDownload" : "environmentMissing");
      this.renderActions(actions, language, true);
      details.append(status, actions);
      row.append(name, details);
      return row;
    });
    this.settings.replaceChildren(...nodes);
    if (this.loadingFailed || !nodes.length) {
      const notice = document.createElement("div");
      notice.setAttribute("role", "status");
      notice.textContent = t(this.loadingFailed ? "environmentFailed" : "environmentLoading");
      if (this.loadingFailed) notice.append(button(t("retry"), () => { void this.refresh(); }));
      this.settings.append(notice);
    }
  }

  renderWelcome(id: string, target: HTMLElement) {
    const language = this.languages.find((item) => item.id === id);
    if (language) this.renderActions(target, language, false);
  }

  private renderActions(target: HTMLElement, language: LanguageStatus, settings: boolean) {
    const { id, nombre } = language;
    const activity = this.activity.get(id);
    if (activity) {
      const status = document.createElement("span");
      status.className = "nota language-status";
      status.setAttribute("role", "status");
      status.textContent = t(activity.failed
        ? activity.action === "download" ? "languageDownloadFailed" : "languageRemoveFailed"
        : activity.action === "download" ? "languageDownloading" : "languageRemoving");
      target.append(status);
      if (!activity.failed && activity.action === "download") {
        const progress = document.createElement("progress");
        progress.setAttribute("aria-label", status.textContent);
        target.append(progress);
      }
    }
    const pending = activity && !activity.failed;
    if (downloadAction(language) && !pending) {
      target.append(button(downloadLabel(language), () => {
        const consent = t("languageConsent", { language: nombre, download: downloadLabel(language) });
        const disk = diskUsage(language);
        if (window.confirm(disk ? `${consent}\n${disk}` : consent)) {
          void this.perform(language, "download");
        }
      }));
    }
    if (settings && managed.has(id) && language.cached_bytes && !pending) {
      target.append(button(t("languageRemove"), () => {
        if (window.confirm(t("languageRemoveConfirm", { language: nombre }))) {
          void this.perform(language, "remove");
        }
      }));
    }
  }

  private async perform(language: LanguageStatus, action: Action) {
    const { id } = language;
    if (this.activity.get(id)?.failed === false) return false;
    const endpoint = action === "download" ? downloadEndpoint(id, Boolean(this.query))
      : `/api/lenguajes/${id}/eliminar`;
    if (!endpoint) return false;
    this.activity.set(id, { action, failed: false });
    this.renderSettings();
    this.changed();
    try {
      await this.api(endpoint, { metodo: "POST" });
      await this.refresh();
      this.activity.delete(id);
      this.renderSettings();
      this.changed(id);
      return true;
    } catch {
      this.activity.set(id, { action, failed: true });
      this.renderSettings();
      this.changed();
      return false;
    }
  }

  async offer(id: string | null, isCurrent = () => true): Promise<boolean> {
    if (!id || !managed.has(id)) return true;
    const language = (await this.refresh()).find((item) => item.id === id);
    if (!isCurrent()) return false;
    if (id === "pdf" && !language) throw localizedError("environmentFailed");
    if (!language || !downloadAction(language)) return true;
    if (this.dialog.open) return false;
    const title = this.dialog.querySelector("h2")!;
    const download = this.dialog.querySelector<HTMLButtonElement>("[data-download]")!;
    const status = this.dialog.querySelector<HTMLElement>("[role=status]")!;
    const progress = this.dialog.querySelector("progress")!;
    const later = this.dialog.querySelector<HTMLButtonElement>("[data-later]")!;
    title.textContent = t(id === "pdf" ? "pdfDownloadTitle" : "languageRouteTitle", { language: language.nombre });
    const body = this.dialog.querySelector<HTMLElement>("[data-download-body]")!;
    const description = t(id === "pdf" ? "pdfDownloadBody" : "languageRouteBody");
    const disk = diskUsage(language);
    body.textContent = disk ? `${description} ${disk}` : description;
    download.textContent = downloadLabel(language);
    download.disabled = later.disabled = false;
    status.textContent = "";
    progress.hidden = true;
    this.dialog.returnValue = "";
    this.dialog.showModal();
    this.dialog.oncancel = (event) => { if (download.disabled) event.preventDefault(); };
    download.onclick = async () => {
      download.disabled = later.disabled = true;
      status.textContent = t("languageDownloading");
      progress.hidden = false;
      if (await this.perform(language, "download")) {
        this.dialog.close("downloaded");
      } else {
        progress.hidden = true;
        status.textContent = t("languageDownloadFailed");
        download.disabled = later.disabled = false;
        download.focus();
      }
    };
    return new Promise((resolve) => {
      this.dialog.addEventListener("close", () => resolve(Boolean(this.dialog.returnValue)), { once: true });
    });
  }
}
