// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import type { PdfBookmark, PdfExtraction, PdfFailure } from "../types/runner.js";
import { skipReaderRelease } from "./webkit-streams.js";

skipReaderRelease();

type Destination = string | [number | { num: number; gen: number }, ...unknown[]] | null;
type Outline = { title: string; dest: Destination; items: Outline[] };
type TextItem = { str: string; transform: number[]; height: number; hasEOL: boolean };
type PdfDocument = {
  numPages: number;
  getPermissions(): Promise<number[] | null>;
  getOutline(): Promise<Outline[] | null>;
  getDestination(name: string): Promise<Destination>;
  getPageIndex(ref: { num: number; gen: number }): Promise<number>;
  getPage(page: number): Promise<{
    streamTextContent(): ReadableStream<{ items: (TextItem | { type: string })[] }>;
    cleanup(): void;
  }>;
};
type PdfModule = {
  GlobalWorkerOptions: { workerPort: Worker | null };
  getDocument(options: Record<string, unknown>): { promise: Promise<PdfDocument> };
};

const ROOT = "/runner/pdf-reader/";
const MAX_PAGES = 2000;
const MAX_OUTLINE = 2048;
const MAX_TITLE = 1000;
const MAX_TEXT = 8_000_000;

class PdfError extends Error {
  constructor(readonly code: PdfFailure) { super(code); }
}

async function getBookmarks(pdf: PdfDocument): Promise<PdfBookmark[]> {
  let count = 0;
  const bookmarks: PdfBookmark[] = [];
  async function visit(items: Outline[], depth: number) {
    for (const item of items) {
      if (++count > MAX_OUTLINE) throw new PdfError("pdfLimits");
      const dest = typeof item.dest === "string" ? await pdf.getDestination(item.dest) : item.dest;
      if (Array.isArray(dest) && dest.length) {
        const target = typeof dest[0] === "number" ? dest[0] : await pdf.getPageIndex(dest[0]).catch(() => -1);
        const title = item.title.replace(/\s+/g, " ").trim();
        if (title.length > MAX_TITLE) throw new PdfError("pdfLimits");
        if (title && Number.isInteger(target) && target >= 0 && target < pdf.numPages) {
          bookmarks.push({ title, page: target + 1, depth });
        }
      }
      await visit(item.items, depth + 1);
    }
  }
  await visit(await pdf.getOutline() ?? [], 0);
  return bookmarks;
}

async function getText(pdf: PdfDocument) {
  const pages: string[] = [];
  let size = pdf.numPages - 1; // Page separators.
  for (let number = 1; number <= pdf.numPages; number++) {
    const page = await pdf.getPage(number);
    const reader = page.streamTextContent().getReader();
    const pieces: string[] = [];
    let previous: TextItem | undefined;
    let line: TextItem | undefined;
    try {
      for (let chunk = await reader.read(); !chunk.done; chunk = await reader.read()) {
        for (const item of chunk.value.items) {
          if (!("str" in item)) continue;
          const str = item.str.replace(/\f/g, " ");
          // PDF.js reports line endings, while section detection also needs
          // paragraph breaks. Infer them from the gap between horizontal lines.
          let separator = "";
          if (str && previous?.hasEOL && line) {
            const gap = Math.abs(line.transform[5] - item.transform[5]);
            const height = Math.min(line.height, item.height);
            if (height > 0 && gap > height * 3.3) separator = "\n";
            line = item;
          } else if (str && !line) {
            line = item;
          }
          const piece = separator + str + (item.hasEOL ? "\n" : "");
          size += piece.length;
          if (size > MAX_TEXT) throw new PdfError("pdfLimits");
          if (piece) pieces.push(piece);
          previous = item;
        }
      }
    } finally {
      await reader.cancel().catch(() => {});
      page.cleanup();
    }
    pages.push(pieces.join(""));
  }
  return pages.join("\f");
}

async function extract(bytes: ArrayBuffer): Promise<PdfExtraction> {
  const moduleUrl = ROOT + "pdf.min.mjs";
  const pdfjs: PdfModule = await import(moduleUrl);
  const worker = new Worker(ROOT + "pdf.worker.min.mjs", { type: "module" });
  const failed = new Promise<never>((_, reject) => {
    worker.onerror = () => reject(new PdfError("pdfWasmFailed"));
  });
  pdfjs.GlobalWorkerOptions.workerPort = worker;
  try {
    const task = pdfjs.getDocument({
      data: new Uint8Array(bytes),
      disableWorkerRendering: true,
      disableFontFace: true,
      isEvalSupported: false,
      useSystemFonts: false,
      useWorkerFetch: false,
      useWasm: false,
      stopAtErrors: true,
    });
    return await Promise.race([failed, (async () => {
      const pdf = await task.promise;
      if (await pdf.getPermissions() !== null) throw new PdfError("pdfProtected");
      if (pdf.numPages < 1 || pdf.numPages > MAX_PAGES) throw new PdfError("pdfLimits");
      const outline = await getBookmarks(pdf);
      return { pages: pdf.numPages, outline, text: await getText(pdf) };
    })()]);
  } finally {
    worker.terminate();
  }
}

self.addEventListener("message", async ({ data }: MessageEvent<ArrayBuffer>) => {
  if (!(data instanceof ArrayBuffer)) return;
  try {
    self.postMessage({ extraction: await extract(data) });
  } catch (error) {
    const protectedPdf = error instanceof Error && (error.name === "PasswordException"
      || /unknown encryption method|unsupported encryption/i.test(error.message));
    const failure = error instanceof PdfError ? error.code : protectedPdf ? "pdfProtected" : "pdfWasmFailed";
    self.postMessage({ error: failure });
  }
}, { once: true });
