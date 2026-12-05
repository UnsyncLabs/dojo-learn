// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { localizedError } from "./i18n.js";
import { RequestTimeout, WorkerFrame } from "./runners/frame.js";

const MAX_PDF = 80 * 1024 ** 2;
const MAX_JSON = 32 * 1024 ** 2;
const EXTRACT_TIMEOUT = 60_000;

export async function extractPdf(file: Blob) {
  if (file.size > MAX_PDF) throw localizedError("pdfLimits");
  const bytes = await file.arrayBuffer();
  const frame = new WorkerFrame("pdf");
  try {
    const result = await frame.request({ bytes }, "pdf", EXTRACT_TIMEOUT, [bytes]);
    if ("error" in result) throw localizedError(result.error);
    const json = new TextEncoder().encode(JSON.stringify(result.extraction));
    if (json.length > MAX_JSON) throw localizedError("pdfLimits");
    return json;
  } catch (error) {
    if (error instanceof RequestTimeout) throw localizedError("pdfExtractTimeout");
    throw error;
  } finally {
    frame.close(localizedError("pdfWasmFailed"), false);
  }
}

export async function pdfUpload(file: File) {
  const json = await extractPdf(file);
  const prefix = new Uint8Array(4);
  new DataView(prefix.buffer).setUint32(0, json.length);
  return new Blob([prefix, json, file]);
}
