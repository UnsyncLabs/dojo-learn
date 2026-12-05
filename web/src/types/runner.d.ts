// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

export type RunnerState = "" | "ok" | "mal" | "downloadable";
export type RunnerStatus = (text: string, state: RunnerState, translate?: () => string) => void;
export type RunnerLanguage = () => string | undefined;

export interface RunCase {
  entrada: string[];
}

export interface RunResult {
  salida: string;
  stderr: string;
  error: string;
  cortada: boolean;
  agotado?: boolean;
  compilacion?: boolean;
  diagnostic?: string;
}

export interface LanguageRunner {
  listo: boolean;
  correr(codigo: string, entrada: string[]): Promise<RunResult>;
  correrCasos?(codigo: string, casos: RunCase[]): Promise<RunResult[]>;
  cancelar?: () => void;
  detener(): void;
}

export interface Completion {
  nombre: string;
  resto: string;
  tipo: string;
  firma: string;
}

export interface RunRequest {
  codigo: string;
  casos: RunCase[];
  inputExhausted: string;
  wasm?: Uint8Array;
}

export interface CompletionRequest {
  codigo: string;
  linea: number;
  columna: number;
}

export interface PdfBookmark { title: string; page: number; depth: number }
export interface PdfExtraction { pages: number; outline: PdfBookmark[]; text: string }
export type PdfFailure = "pdfLimits" | "pdfProtected" | "pdfWasmFailed";
export type PdfResult = { extraction: PdfExtraction } | { error: PdfFailure };

export interface WorkerProtocol {
  pdf: { request: { bytes: ArrayBuffer }; response: PdfResult };
  resultado: { request: RunRequest; response: { resultados: RunResult[] } };
  completado: { request: CompletionRequest; response: { lista: Completion[] } };
}

export type RequestType = keyof WorkerProtocol;
export type WorkerReply<T extends RequestType> = { tipo: T; id: string } & WorkerProtocol[T]["response"];
export type WorkerStatus = { tipo: "listo" } | { tipo: "fallo_carga"; mensaje?: string };
export type WorkerMessage = WorkerStatus | WorkerReply<"resultado"> | WorkerReply<"completado"> | WorkerReply<"pdf">;
