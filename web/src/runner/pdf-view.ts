// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

// Book PDF viewer. It runs on the runner origin, apart from the app, and draws
// the pages with PDF.js. Unlike the browser's own viewer it can open at any
// page in every engine (WebView2 ignored #page=N) and it tells the app which
// page is on screen, so the app can reopen a chapter where the learner was.
// Only the pages near the screen are drawn, which keeps memory low.

import type { PdfViewMessage, PdfViewRequest } from "../types/runner.js";

type Viewport = { width: number; height: number; scale: number };
type RenderTask = { promise: Promise<void>; cancel(): void };
type PdfPage = {
  getViewport(options: { scale: number }): Viewport;
  render(options: { canvasContext: CanvasRenderingContext2D; viewport: Viewport; transform?: number[] }): RenderTask;
  streamTextContent(): ReadableStream<unknown>;
  cleanup(): void;
};
type PdfDocument = { numPages: number; getPage(page: number): Promise<PdfPage>; destroy(): Promise<void> };
type LoadingTask = { promise: Promise<PdfDocument>; destroy(): Promise<void> };
type TextLayer = { render(): Promise<void>; cancel(): void };
type PdfModule = {
  GlobalWorkerOptions: { workerPort: Worker | null };
  getDocument(options: Record<string, unknown>): LoadingTask;
  TextLayer: new (options: { textContentSource: unknown; container: HTMLElement; viewport: Viewport }) => TextLayer;
};
type Drawn = { task?: RenderTask; text?: TextLayer };

const ROOT = "/runner/pdf-reader/";
const MAX_PAGES = 2000;
const KEEP = 6;                  // pages kept drawn besides the visible ones
const MAX_PIXELS = 12_000_000;   // per canvas, so a big zoom does not exhaust memory
const MAX_RATIO = 2;
const GAP = 12;
const ZOOMS = [0.5, 0.67, 0.8, 0.9, 1, 1.1, 1.25, 1.5, 1.75, 2, 2.5, 3];

const app = new URL(location.href);
app.hostname = "127.0.0.1";
// Every report carries the number of the app's last open or jump (see PdfViewRequest).
let nav = 0;
type Report = PdfViewMessage extends infer M ? M extends { nav: number } ? Omit<M, "nav"> : M : never;
const send = (message: Report, stamp = nav) => parent.postMessage({ ...message, nav: stamp }, app.origin);
const FIRST_DRAW_WAIT_MS = 10_000;
let texts: Record<string, string> = {};
// The open is confirmed once its first page is drawn (or after a while, if it is slow).
let firstDraw: { run: number; page: number; done: (ok: boolean) => void } | null = null;
let opens = 0;   // counts books opened (generation also changes on every zoom or resize)
const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
const pagesBox = $("paginas");
const pageInput = $<HTMLInputElement>("pagina");
const askButton = $<HTMLButtonElement>("preguntar");
const MAX_QUOTE = 1400;

let pdfjs: PdfModule | null = null;
let doc: PdfDocument | null = null;
let loading: LoadingTask | null = null;
let base = { width: 612, height: 792 };
let zoom = 1;
let fitWidth = true;
let slots: HTMLDivElement[] = [];
let current = 1;
let reported = 0;
let generation = 0;
let queue: Promise<void> = Promise.resolve();
const drawn = new Map<number, Drawn>();
const visible = new Set<number>();

const observer = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    const page = Number((entry.target as HTMLElement).dataset.n);
    if (entry.isIntersecting) {
      visible.add(page);
      schedule(page);
    } else {
      visible.delete(page);
    }
  }
  trim();
}, { root: pagesBox, rootMargin: "50% 0px" });

async function loadModule() {
  if (pdfjs) return pdfjs;
  const module: PdfModule = await import(ROOT + "pdf.min.mjs");
  module.GlobalWorkerOptions.workerPort = new Worker(ROOT + "pdf.worker.min.mjs", { type: "module" });
  pdfjs = module;
  return module;
}

function scale() {
  if (!fitWidth) return zoom;
  return Math.max(0.25, (pagesBox.clientWidth - 2 * GAP) / base.width);
}

function sizeSlot(slot: HTMLDivElement, factor: number) {
  const width = Number(slot.dataset.w) || base.width;
  const height = Number(slot.dataset.h) || base.height;
  slot.style.width = `${Math.floor(width * factor)}px`;
  slot.style.height = `${Math.floor(height * factor)}px`;
}

function release(page: number) {
  const item = drawn.get(page);
  if (!item) return;
  drawn.delete(page);
  item.task?.cancel();
  item.text?.cancel();
  const slot = slots[page - 1];
  for (const canvas of slot?.querySelectorAll("canvas") ?? []) {
    canvas.width = 0;
    canvas.height = 0;
  }
  slot?.replaceChildren();
}

// Keep the visible pages and the few nearest to the current one.
function trim() {
  const extra = [...drawn.keys()].filter((page) => !visible.has(page))
    .sort((a, b) => Math.abs(b - current) - Math.abs(a - current));
  while (extra.length > KEEP) release(extra.shift()!);
}

function schedule(page: number) {
  if (drawn.has(page) || !doc) return;
  const item: Drawn = {};
  drawn.set(page, item);
  const run = generation;
  queue = queue.then(() => draw(page, item, run)).catch(() => {
    if (drawn.get(page) === item) drawn.delete(page);
    if (run !== generation) return;
    if (firstDraw?.page === page) firstDraw.done(false);
    else pageFailed(page);
  });
}

// A page PDF.js could not draw: say so in its place, with a retry button.
function pageFailed(page: number) {
  const slot = slots[page - 1];
  if (!slot) return;
  const note = document.createElement("p");
  note.className = "pagina-error";
  note.textContent = texts.pageFailed || "";
  const retry = document.createElement("button");
  retry.type = "button";
  retry.textContent = texts.retry || "↻";
  retry.onclick = () => {
    slot.replaceChildren();
    schedule(page);
  };
  note.append(" ", retry);
  slot.replaceChildren(note);
}

async function draw(page: number, item: Drawn, run: number) {
  // Pages that scrolled away while waiting are drawn later, if they return.
  if (!doc || !pdfjs || run !== generation || drawn.get(page) !== item) return;
  if (!visible.has(page)) {
    drawn.delete(page);
    return;
  }
  const pdfPage = await doc.getPage(page);
  const slot = slots[page - 1];
  const natural = pdfPage.getViewport({ scale: 1 });
  const factor = scale();
  if (slot.dataset.w !== String(natural.width) || slot.dataset.h !== String(natural.height)) {
    slot.dataset.w = String(natural.width);
    slot.dataset.h = String(natural.height);
    sizeSlot(slot, factor);
  }
  const viewport = pdfPage.getViewport({ scale: factor });
  const ratio = Math.min(window.devicePixelRatio || 1, MAX_RATIO,
    Math.sqrt(MAX_PIXELS / Math.max(1, viewport.width * viewport.height)));
  const canvas = document.createElement("canvas");
  canvas.width = Math.floor(viewport.width * ratio);
  canvas.height = Math.floor(viewport.height * ratio);
  const context = canvas.getContext("2d", { alpha: false });
  if (!context) throw new Error("canvas");
  item.task = pdfPage.render({
    canvasContext: context, viewport, transform: ratio === 1 ? undefined : [ratio, 0, 0, ratio, 0, 0],
  });
  try {
    await item.task.promise;
  } catch (error) {
    canvas.width = 0;
    if (drawn.get(page) === item) drawn.delete(page);
    if ((error as Error)?.name === "RenderingCancelledException") return;
    throw error;
  }
  if (drawn.get(page) !== item || run !== generation) {
    canvas.width = 0;
    return;
  }
  slot.style.setProperty("--scale-factor", String(factor));
  const layer = document.createElement("div");
  layer.className = "textLayer";
  slot.replaceChildren(canvas, layer);
  paintHighlights(page);
  if (firstDraw?.page === page) firstDraw.done(true);
  item.text = new pdfjs.TextLayer({ textContentSource: pdfPage.streamTextContent(), container: layer, viewport });
  await item.text.render().catch(() => {});
  pdfPage.cleanup();
}

function redraw() {
  generation++;
  for (const page of [...drawn.keys()]) release(page);
  const factor = scale();
  for (const slot of slots) sizeSlot(slot, factor);
  $("zoom").textContent = `${Math.round(factor * 100)}%`;
  for (const page of visible) schedule(page);
}

function pageTop(page: number) {
  return slots[page - 1].offsetTop - GAP;
}

function goTo(page: number) {
  if (!slots.length) return;
  const target = Math.min(Math.max(1, Math.round(page) || 1), slots.length);
  pagesBox.scrollTop = pageTop(target);
  setCurrent(target);
}

// The current page is the last one whose top is above a third of the view.
function pageOnScreen() {
  const line = pagesBox.scrollTop + pagesBox.clientHeight / 3;
  let low = 1;
  let high = slots.length;
  while (low < high) {
    const middle = Math.ceil((low + high) / 2);
    if (pageTop(middle) <= line) low = middle;
    else high = middle - 1;
  }
  return low;
}

let reportTimer: ReturnType<typeof setTimeout> | undefined;
function setCurrent(page: number) {
  current = page;
  if (document.activeElement !== pageInput) pageInput.value = String(page);
  clearTimeout(reportTimer);
  reportTimer = setTimeout(() => {
    if (current !== reported) {
      reported = current;
      send({ tipo: "pagina", pagina: current });
    }
  }, 250);
}

let scrollFrame = 0;
pagesBox.addEventListener("scroll", () => {
  if (scrollFrame || !slots.length) return;
  scrollFrame = requestAnimationFrame(() => {
    scrollFrame = 0;
    setCurrent(pageOnScreen());
  });
}, { passive: true });

function setZoom(direction: number) {
  const now = scale();
  const next = direction > 0 ? ZOOMS.find((value) => value > now + 0.001) : [...ZOOMS].reverse().find((value) => value < now - 0.001);
  if (next === undefined) return;
  const page = current;
  fitWidth = false;
  zoom = next;
  redraw();
  goTo(page);
}

$("menos").onclick = () => setZoom(-1);
$("mas").onclick = () => setZoom(1);
$("ancho").onclick = () => {
  const page = current;
  fitWidth = true;
  redraw();
  goTo(page);
};
pageInput.onchange = () => goTo(Number(pageInput.value));
pageInput.onkeydown = (event) => {
  if (event.key === "Enter") pageInput.blur();
};
document.addEventListener("keydown", (event: KeyboardEvent) => {
  if (!(event.ctrlKey || event.metaKey)) return;
  if (event.key === "+" || event.key === "=") setZoom(1);
  else if (event.key === "-") setZoom(-1);
  else return;
  event.preventDefault();
});

let lastWidth = 0;
new ResizeObserver(() => {
  const width = pagesBox.clientWidth;
  if (!fitWidth || !slots.length || Math.abs(width - lastWidth) < 2) return;
  lastWidth = width;
  const page = current;
  redraw();
  goTo(page);
}).observe(pagesBox);

async function open(bytes: ArrayBuffer, page: number, labels: Record<string, string>, stamp: number) {
  texts = labels;
  const run = ++opens;
  for (const [id, text] of Object.entries(labels)) {
    const element = document.getElementById(id);
    if (element === askButton || element === highlightButton) {
      element.textContent = text;
    } else if (element) {
      element.title = text;
      element.setAttribute("aria-label", text);
    }
  }
  generation++;
  for (const old of [...drawn.keys()]) release(old);
  observer.disconnect();
  visible.clear();
  slots = [];
  pagesBox.replaceChildren();
  await loading?.destroy().catch(() => {});
  if (run !== opens) return;
  doc = null;
  const module = await loadModule();
  if (run !== opens) return;
  loading = module.getDocument({
    data: new Uint8Array(bytes),
    disableWorkerRendering: true,
    isEvalSupported: false,
    useWasm: false,
    useWorkerFetch: false,
    enableXfa: false,
  });
  const task = loading;
  const opened = await task.promise;
  if (run !== opens) {
    void task.destroy().catch(() => {});
    return;
  }
  if (opened.numPages < 1 || opened.numPages > MAX_PAGES) throw new Error("pdfLimits");
  doc = opened;
  const first = await opened.getPage(1);
  if (run !== opens) return;
  const natural = first.getViewport({ scale: 1 });
  base = { width: natural.width, height: natural.height };
  const fragment = document.createDocumentFragment();
  for (let number = 1; number <= opened.numPages; number++) {
    const slot = document.createElement("div");
    slot.className = "pagina";
    slot.dataset.n = String(number);
    fragment.append(slot);
    slots.push(slot);
  }
  pagesBox.append(fragment);
  $("barra").hidden = false;
  pageInput.max = String(opened.numPages);
  $("total").textContent = `/ ${opened.numPages}`;
  lastWidth = pagesBox.clientWidth;
  reported = 0;
  redraw();
  for (const slot of slots) observer.observe(slot);
  const target = Math.min(Math.max(1, Math.round(page)), opened.numPages);
  // A first page that fails or never draws fails the open: the app then
  // offers the browser's own PDF reader instead of a blank viewer.
  const shown = new Promise<boolean>((resolve) => {
    firstDraw = { run, page: target, done: resolve };
    setTimeout(() => resolve(false), FIRST_DRAW_WAIT_MS);
  });
  goTo(target);
  const ok = await shown;
  if (firstDraw?.run === run) firstDraw = null;
  if (run !== opens) return;   // another book was opened meanwhile
  if (!ok) throw new Error("pdfViewFailed");
  send({ tipo: "abierto", paginas: opened.numPages }, stamp);
}

// Selected book text: highlight it, or ask the AI about it. Asking only
// fills the app's question box; the learner writes the doubt and sends it.
type Rect = { x: number; y: number; w: number; h: number };
type Highlight = { id: string; pagina: number; rects: Rect[] };
const toolbar = $("seleccion");
const highlightButton = $<HTMLButtonElement>("subrayar");
const highlights = new Map<number, Highlight[]>();
const MAX_RECTS = 60;

function selectedPassage() {
  const selection = document.getSelection();
  if (!selection || selection.isCollapsed || !selection.rangeCount) return null;
  const text = selection.toString().replace(/\s+/g, " ").trim();
  const node = selection.anchorNode;
  const slot = (node instanceof Element ? node : node?.parentElement)?.closest<HTMLElement>(".pagina");
  if (!text || !slot || !pagesBox.contains(slot)) return null;
  const range = selection.getRangeAt(0);
  return { text, slot, page: Number(slot.dataset.n), range, rect: range.getBoundingClientRect() };
}

// One box per line of the selection, as fractions of the page.
function selectionRects(range: Range, slot: HTMLElement): Rect[] {
  const box = slot.getBoundingClientRect();
  const lines: DOMRect[] = [];
  for (const rect of range.getClientRects()) {
    if (rect.width < 1 || rect.height < 1 || rect.bottom < box.top || rect.top > box.bottom) continue;
    const line = lines.find((item) => Math.abs(item.top - rect.top) < rect.height / 2);
    if (!line) {
      lines.push(DOMRect.fromRect(rect));
    } else {
      const left = Math.min(line.left, rect.left);
      const right = Math.max(line.right, rect.right);
      const top = Math.min(line.top, rect.top);
      const bottom = Math.max(line.bottom, rect.bottom);
      Object.assign(line, { x: left, y: top, width: right - left, height: bottom - top });
    }
  }
  const clamp = (value: number) => Math.min(1, Math.max(0, value));
  return lines.slice(0, MAX_RECTS).map((line) => {
    const x = clamp((line.left - box.left) / box.width);
    const y = clamp((line.top - box.top) / box.height);
    return { x, y, w: Math.max(0.001, clamp((line.right - box.left) / box.width) - x),
             h: Math.max(0.001, clamp((line.bottom - box.top) / box.height) - y) };
  });
}

function paintHighlights(page: number) {
  const slot = slots[page - 1];
  if (!slot) return;
  slot.querySelector(".resaltes")?.remove();
  const list = highlights.get(page);
  if (!list?.length || !slot.querySelector("canvas")) return;
  const layer = document.createElement("div");
  layer.className = "resaltes";
  for (const item of list) {
    for (const rect of item.rects) {
      const mark = document.createElement("div");
      mark.dataset.id = item.id;
      Object.assign(mark.style, { left: `${rect.x * 100}%`, top: `${rect.y * 100}%`,
        width: `${rect.w * 100}%`, height: `${rect.h * 100}%` });
      layer.append(mark);
    }
  }
  slot.append(layer);
}

function setHighlights(list: Highlight[]) {
  highlights.clear();
  for (const item of list) {
    if (!Number.isInteger(item?.pagina) || !Array.isArray(item.rects)) continue;
    const page = highlights.get(item.pagina) ?? [];
    page.push(item);
    highlights.set(item.pagina, page);
  }
  for (const page of drawn.keys()) paintHighlights(page);
}

// Jump to a highlight and outline it for a moment.
function showHighlight(page: number, id: string) {
  const item = highlights.get(page)?.find((entry) => entry.id === id);
  const slot = slots[page - 1];
  if (!item || !slot) return;
  pagesBox.scrollTop = Math.max(0, pageTop(page) + GAP + item.rects[0].y * slot.offsetHeight - pagesBox.clientHeight / 3);
  setCurrent(page);
  const flash = () => {
    const marks = slot.querySelectorAll<HTMLElement>(`.resaltes [data-id="${CSS.escape(id)}"]`);
    if (!marks.length) return false;
    for (const mark of marks) mark.classList.add("saltado");
    setTimeout(() => { for (const mark of marks) mark.classList.remove("saltado"); }, 1800);
    return true;
  };
  // The page may still be drawing after the jump.
  let tries = 0;
  const retry = () => { if (!flash() && ++tries < 20) setTimeout(retry, 100); };
  retry();
}

let selectionTimer: ReturnType<typeof setTimeout> | undefined;
document.addEventListener("selectionchange", () => {
  clearTimeout(selectionTimer);
  selectionTimer = setTimeout(() => {
    const passage = askButton.textContent ? selectedPassage() : null;
    toolbar.hidden = !passage;
    if (!passage) return;
    const top = passage.rect.bottom + 6 + 34 < innerHeight ? passage.rect.bottom + 6 : passage.rect.top - 40;
    toolbar.style.top = `${Math.max(4, top)}px`;
    toolbar.style.left = `${Math.min(Math.max(4, passage.rect.left), innerWidth - toolbar.offsetWidth - 8)}px`;
  }, 150);
});
pagesBox.addEventListener("scroll", () => { toolbar.hidden = true; }, { passive: true });
toolbar.addEventListener("pointerdown", (event) => event.preventDefault());  // keep the selection
askButton.onclick = () => {
  const passage = selectedPassage();
  toolbar.hidden = true;
  if (!passage) return;
  const text = passage.text.length > MAX_QUOTE ? passage.text.slice(0, MAX_QUOTE) + "…" : passage.text;
  send({ tipo: "seleccion", texto: text, pagina: passage.page });
};
highlightButton.onclick = () => {
  const passage = selectedPassage();
  toolbar.hidden = true;
  if (!passage) return;
  const rects = selectionRects(passage.range, passage.slot);
  if (!rects.length) return;
  const text = passage.text.length > MAX_QUOTE ? passage.text.slice(0, MAX_QUOTE) + "…" : passage.text;
  document.getSelection()?.removeAllRanges();
  send({ tipo: "subrayar", texto: text, pagina: passage.page, rects });
};

window.addEventListener("message", (event: MessageEvent<PdfViewRequest | null>) => {
  if (event.origin !== app.origin || event.source !== parent) return;
  const message = event.data;
  if (message?.tipo === "abrir" && message.bytes instanceof ArrayBuffer) {
    const stamp = nav = Number.isInteger(message.nav) ? message.nav : 0;
    open(message.bytes, message.pagina, message.etiquetas ?? {}, stamp).catch((error) => {
      // An open replaced by a newer one says nothing; its error is not the new one's.
      send({ tipo: "error", codigo: (error as Error)?.message === "pdfLimits" ? "pdfLimits" : "pdfViewFailed" }, stamp);
    });
  } else if (message?.tipo === "ir" && Number.isFinite(message.pagina)) {
    nav = Number.isInteger(message.nav) ? message.nav : nav;
    reported = 0;  // the app asked: confirm the page even if it did not change
    if (typeof message.resalte === "string") showHighlight(message.pagina, message.resalte);
    else goTo(message.pagina);
  } else if (message?.tipo === "subrayados" && Array.isArray(message.lista)) {
    setHighlights(message.lista);
  }
});

if (parent !== window) send({ tipo: "listo" });
