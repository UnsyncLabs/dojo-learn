// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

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
  // Interactive input(): the server session the worker reads extra lines from.
  stdin?: string;
}

// The worker is waiting in input(); salida is the output printed since the last message.
export interface InputRequest {
  tipo: "entrada";
  id: string;
  salida: string;
}

// One line typed in the interactive console, or a request to clear its variables.
export interface ConsoleRequest {
  linea?: string;
  reiniciar?: boolean;
  sinInput: string;
}

export interface ConsoleResult {
  estado: "completo" | "incompleto" | "error_sintaxis";
  salida: string;
  stderr: string;
  valor: string;
  error: string;
  cortada: boolean;
  reiniciada?: boolean;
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
  consola: { request: ConsoleRequest; response: { resultado: ConsoleResult | null } };
}

export type RequestType = keyof WorkerProtocol;
export type WorkerReply<T extends RequestType> = { tipo: T; id: string } & WorkerProtocol[T]["response"];
export type WorkerStatus = { tipo: "listo" } | { tipo: "fallo_carga"; mensaje?: string };
export type WorkerMessage = WorkerStatus | InputRequest | WorkerReply<"resultado"> | WorkerReply<"completado"> | WorkerReply<"consola"> | WorkerReply<"pdf">;

// Book PDF viewer frame (web/src/runner/pdf-view.ts).
// `nav` numbers each open or jump the app asks for. The viewer stamps what it
// reports with the last one it got, so the app can drop replies to older ones.
export type PdfViewRequest =
  | { tipo: "abrir"; nav: number; bytes: ArrayBuffer; pagina: number; etiquetas?: Record<string, string> }
  | { tipo: "ir"; nav: number; pagina: number; resalte?: string }
  | { tipo: "subrayados"; lista: PdfHighlight[] };
export type PdfHighlightRect = { x: number; y: number; w: number; h: number };
export type PdfHighlight = { id: string; pagina: number; texto: string; rects: PdfHighlightRect[]; fecha?: string };
export type PdfViewMessage =
  | { tipo: "listo" }
  | { tipo: "abierto"; nav: number; paginas: number }
  | { tipo: "pagina"; nav: number; pagina: number }
  | { tipo: "seleccion"; nav: number; texto: string; pagina: number }
  | { tipo: "subrayar"; nav: number; texto: string; pagina: number; rects: PdfHighlightRect[] }
  | { tipo: "error"; nav: number; codigo: "pdfLimits" | "pdfViewFailed" };
