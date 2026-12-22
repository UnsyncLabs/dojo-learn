// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

// The subset of the vendored CodeMirror 5 API used by Dojo.
interface EditorPosition {
  line: number;
  ch: number;
}

interface EditorChange {
  origin: string;
  text: string[];
}

interface EditorBeforeChange extends EditorChange {
  from: EditorPosition;
  to: EditorPosition;
  cancel(): void;
}

interface EditorMark {
  clear(): void;
  find(): { from: EditorPosition; to: EditorPosition } | undefined;
}

interface EditorHint {
  from: EditorPosition;
  to: EditorPosition;
  list: { text: string; render(element: HTMLElement): void }[];
}

type HintCallback = (result: EditorHint | null) => void;

interface DojoEditor {
  state: { completionActive?: unknown };
  getValue(): string;
  setValue(value: string): void;
  clearHistory(): void;
  focus(): void;
  refresh(): void;
  getWrapperElement(): HTMLElement;
  getInputField(): HTMLElement;
  setOption(name: "mode", value: string): void;
  setOption(name: "readOnly", value: boolean): void;
  setOption(name: "gutters", value: string[]): void;
  on(event: "change" | "inputRead", handler: (editor: DojoEditor, change: EditorChange) => void): void;
  on(event: "beforeChange", handler: (editor: DojoEditor, change: EditorBeforeChange) => void): void;
  operation(action: () => void): void;
  markText(from: EditorPosition, to: EditorPosition,
    options: { readOnly: boolean; atomic: boolean; clearWhenEmpty: boolean }): EditorMark;
  clearGutter(gutter: string): void;
  setGutterMarker(line: number, gutter: string, marker: HTMLElement): void;
  getCursor(): EditorPosition;
  getLine(line: number): string;
  getTokenAt(pos: EditorPosition): { type: string | null };
  showHint(options: { hint: (editor: DojoEditor, callback: HintCallback) => void; completeSingle: boolean }): void;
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
