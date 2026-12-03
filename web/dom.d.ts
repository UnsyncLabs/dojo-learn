// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

// Controls in index.html used through the ID lookup helpers.
interface DojoElements {
  "buscar-actualizaciones": HTMLInputElement;
  "dialogo-si": HTMLButtonElement;
  "btn-leer": HTMLButtonElement;
  "btn-mapa": HTMLButtonElement;
  "btn-mesa-reintentar": HTMLButtonElement;
  "btn-mesa-run": HTMLButtonElement;
  "btn-practicar": HTMLButtonElement;
  "btn-reintentar": HTMLButtonElement;
  "btn-reto-seccion": HTMLButtonElement;
  "btn-revisar": HTMLButtonElement;
  "btn-run": HTMLButtonElement;
  "chat-entrada": HTMLTextAreaElement;
  "dialogo-atajos": HTMLDialogElement;
  "dialogo-ia": HTMLDialogElement;
  "editor": HTMLTextAreaElement;
  "editor-mesa": HTMLTextAreaElement;
  "gen-cancelar": HTMLButtonElement;
  "gen-dificultad": HTMLSelectElement;
  "gen-ok": HTMLButtonElement;
  "gen-tema": HTMLInputElement;
  "gen-unidad": HTMLSelectElement;
  "ia-apagar": HTMLButtonElement;
  "ia-clave": HTMLInputElement;
  "ia-clave-gemini": HTMLInputElement;
  "ia-detectar": HTMLButtonElement;
  "ia-guardar": HTMLButtonElement;
  "ia-guardar-gemini": HTMLButtonElement;
  "ia-probar": HTMLButtonElement;
  "ia-proveedor": HTMLSelectElement;
  "ia-tarjeta": HTMLTemplateElement;
  "lector-anterior": HTMLButtonElement;
  "lector-pdf": HTMLIFrameElement;
  "lector-seccion": HTMLSelectElement;
  "lector-siguiente": HTMLButtonElement;
  "mesa-entrada": HTMLTextAreaElement;
  "mesa-pregunta": HTMLTextAreaElement;
  "nivel": HTMLSelectElement;
  "reto-seccion-dificultad": HTMLSelectElement;
  "ruta-cancelar": HTMLButtonElement;
  "ruta-lenguaje": HTMLSelectElement;
  "ruta-nivel": HTMLInputElement;
  "ruta-objetivo": HTMLInputElement;
  "ruta-ok": HTMLButtonElement;
  "ruta-pdf": HTMLInputElement;
  "ruta-tema": HTMLInputElement;
  "ruta-titulo": HTMLInputElement;
  "selector": HTMLSelectElement;
  "selector-idioma": HTMLSelectElement;
  "selector-ruta": HTMLSelectElement;
}

type RunnerStatus = (text: string, state: string, translate?: () => string) => void;

// The subset of the vendored CodeMirror 5 API used by Dojo.
interface EditorPosition {
  line: number;
  ch: number;
}

interface DojoEditor {
  state: { completionActive?: unknown };
  getValue(): string;
  setValue(value: string): void;
  clearHistory(): void;
  focus(): void;
  refresh(): void;
  getInputField(): HTMLElement;
  setOption(name: "mode", value: string): void;
  setOption(name: "readOnly", value: boolean): void;
  on(event: "change" | "inputRead", handler: (editor: DojoEditor, change: { origin: string; text: string[] }) => void): void;
  getCursor(): EditorPosition;
  getLine(line: number): string;
  getTokenAt(pos: EditorPosition): { type: string | null };
  showHint(options: { hint: (editor: DojoEditor, callback: (result: unknown) => void) => void; completeSingle: boolean }): void;
  somethingSelected(): boolean;
  indentSelection(how: "add" | "subtract"): void;
  replaceSelection(text: string, selection: "end"): void;
}

declare const CodeMirror: {
  fromTextArea(element: HTMLTextAreaElement, options: {
    mode: string;
    theme: string;
    lineNumbers: boolean;
    indentUnit: number;
    tabSize: number;
    matchBrackets: boolean;
    extraKeys: Record<string, (editor: DojoEditor) => void>;
  }): DojoEditor;
  Pos(line: number, ch: number): EditorPosition;
};
