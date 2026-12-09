// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

// App side of the book PDF viewer (web/src/runner/pdf-view.ts). The viewer
// frame lives on the runner origin and has no network, so the app downloads
// the book and hands its bytes over once per route.

import type { PdfHighlight, PdfHighlightRect, PdfViewMessage, PdfViewRequest } from "./types/runner.js";

const LOAD_TIMEOUT_MS = 20_000;
const OPEN_TIMEOUT_MS = 90_000;

export class PdfViewHost {
  private readonly url: string;
  private readonly origin: string;
  private ready: Promise<void> | null = null;
  private resolveReady: (() => void) | null = null;
  private route: string | null = null;
  private opening: { nav: number; resolve: () => void; reject: (error: Error) => void } | null = null;
  private request = 0;
  private nav = 0;          // the last open or jump sent; older replies are dropped
  lastPage: number | null = null;
  private cancelReady: (() => void) | null = null;
  onPage: (page: number) => void = () => {};
  onSelection: (text: string, page: number) => void = () => {};
  onHighlight: (text: string, page: number, rects: PdfHighlightRect[]) => void = () => {};

  constructor(private readonly frame: HTMLIFrameElement) {
    const url = new URL("/runner/pdf-view.html", location.href);
    url.hostname = "localhost";
    this.url = url.href;
    this.origin = url.origin;
    addEventListener("message", (event: MessageEvent<PdfViewMessage | null>) => {
      if (event.origin !== this.origin || event.source !== this.frame.contentWindow) return;
      const message = event.data;
      if (message?.tipo === "listo") {
        this.resolveReady?.();
        return;
      }
      if (!message || message.nav !== this.nav) return;
      if (message.tipo === "pagina" && Number.isInteger(message.pagina)) {
        this.lastPage = message.pagina;
        this.onPage(message.pagina);
      }
      else if (message?.tipo === "seleccion" && typeof message.texto === "string" && Number.isInteger(message.pagina)) {
        this.onSelection(message.texto.slice(0, 1500), message.pagina);
      } else if (message?.tipo === "subrayar" && typeof message.texto === "string"
        && Number.isInteger(message.pagina) && Array.isArray(message.rects)) {
        this.onHighlight(message.texto.slice(0, 1500), message.pagina, message.rects.slice(0, 60));
      } else if (message.tipo === "abierto" && this.opening?.nav === message.nav) this.opening.resolve();
      else if (message.tipo === "error" && this.opening?.nav === message.nav) this.opening.reject(new Error(message.codigo));
    });
  }

  private load() {
    if (!this.ready) {
      const ready = new Promise<void>((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error("pdfViewFailed")), LOAD_TIMEOUT_MS);
        this.cancelReady = () => clearTimeout(timer);
        this.resolveReady = () => {
          clearTimeout(timer);
          resolve();
        };
      });
      this.ready = ready;
      // Only a load that is still the current one may close the frame.
      ready.catch(() => {
        if (this.ready === ready) this.close();
      });
      this.frame.setAttribute("sandbox", "allow-scripts allow-same-origin");
      this.frame.src = this.url;
    }
    return this.ready;
  }

  private post(message: PdfViewRequest, transfer: Transferable[] = []) {
    this.frame.contentWindow?.postMessage(message, this.origin, transfer);
  }

  // Show the route's book at a page. The book is sent only when it changes.
  async show(routeId: string, page: number, labels: Record<string, string>) {
    const request = ++this.request;
    this.nav++;   // reports about the page shown before are stale from now on
    await this.load();
    if (request !== this.request) return;
    if (this.route === routeId) {
      this.go(page);
      return;
    }
    this.route = null;
    this.lastPage = null;
    const response = await fetch(`/api/rutas/${encodeURIComponent(routeId)}/libro`);
    if (!response.ok) throw new Error("pdfViewFailed");
    const bytes = await response.arrayBuffer();
    if (request !== this.request) return;
    // A newer open replaces this one: the older caller just returns.
    this.opening?.resolve();
    const nav = ++this.nav;
    const opened = new Promise<void>((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error("pdfViewFailed")), OPEN_TIMEOUT_MS);
      this.opening = {
        nav,
        resolve: () => { clearTimeout(timer); resolve(); },
        reject: (error) => { clearTimeout(timer); reject(error); },
      };
    });
    this.post({ tipo: "abrir", nav, bytes, pagina: page, etiquetas: labels }, [bytes]);
    try {
      await opened;
      if (request === this.request) this.route = routeId;
    } finally {
      if (this.opening?.nav === nav) this.opening = null;
    }
  }

  go(page: number) {
    if (this.route) this.post({ tipo: "ir", nav: ++this.nav, pagina: page });
  }

  get openRoute() {
    return this.route;
  }

  showHighlights(routeId: string, list: PdfHighlight[]) {
    if (this.route === routeId) this.post({ tipo: "subrayados", lista: list });
  }

  goToHighlight(item: PdfHighlight) {
    if (this.route) this.post({ tipo: "ir", nav: ++this.nav, pagina: item.pagina, resalte: item.id });
  }

  // Free the book's memory, for example when another route opens.
  close() {
    this.request++;
    this.nav++;
    this.opening?.resolve();
    this.route = null;
    this.lastPage = null;
    this.cancelReady?.();
    this.cancelReady = null;
    this.ready = null;
    this.resolveReady = null;
    this.frame.removeAttribute("src");
  }
}
