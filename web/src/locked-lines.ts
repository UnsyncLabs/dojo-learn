// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { t } from "./i18n.js";

const gutter = "locked-lines-gutter";
const splitLines = (code: string) => code.split(/\r\n?|\n/);
const compare = (a: EditorPosition, b: EditorPosition) => a.line - b.line || a.ch - b.ch;

export class LockedLines {
  private marks: EditorMark[] = [];

  constructor(private editor: DojoEditor) {
    editor.on("beforeChange", (_, change) => {
      for (const { from, to } of this.ranges()) {
        const left = compare(change.to, from);
        const right = compare(change.from, to);
        if (left < 0 || right > 0) continue;
        // A line break at either boundary keeps the locked text on its own
        // line. An empty replacement can also remove complete adjacent lines.
        const nonempty = from.ch !== to.ch;
        if (nonempty && left === 0 && change.text.at(-1) === ""
            && (change.text.length > 1 || change.from.ch === 0)) continue;
        if (nonempty && right === 0 && change.text[0] === ""
            && (change.text.length > 1 || change.to.ch === editor.getLine(change.to.line).length)) continue;
        change.cancel();
        return;
      }
    });
    editor.on("change", () => this.paintGutter());
  }

  setCode(starter: string, locked: number[], draft?: { codigo: string; entrada: string } | null) {
    const initial = splitLines(starter);
    const lines = draft ? splitLines(draft.codigo) : initial;
    const positions = draft ? this.restore(lines, initial, locked, draft.entrada) : locked.map(n => n - 1);
    this.editor.operation(() => {
      for (const mark of this.marks) mark.clear();
      this.marks = [];
      this.editor.setOption("gutters", locked.length ? ["CodeMirror-linenumbers", gutter] : ["CodeMirror-linenumbers"]);
      this.editor.setValue(draft ? lines.join("\n") : starter);
      this.marks = positions.map((line) => this.editor.markText(
        CodeMirror.Pos(line, 0), CodeMirror.Pos(line, lines[line].length),
        { readOnly: true, atomic: true, clearWhenEmpty: false },
      ));
      this.editor.clearHistory();
      this.paintGutter();
    });
  }

  // Challenge drafts have no stdin field to restore. Store marker positions in
  // that slot so repeated lines keep the right lock after reopening a draft.
  draftMetadata() {
    return this.marks.length ? JSON.stringify(this.ranges().map(({ from }) => from.line)) : "";
  }

  private ranges() {
    return this.marks.flatMap(mark => mark.find() ?? []);
  }

  private restore(lines: string[], initial: string[], locked: number[], metadata: string) {
    if (!locked.length) return [];
    const texts = locked.map(n => initial[n - 1]);
    let saved: unknown;
    try { saved = JSON.parse(metadata); } catch { /* Older drafts have no positions. */ }
    if (Array.isArray(saved) && saved.length === texts.length &&
        saved.every((position, i) => Number.isInteger(position) && position >= 0
          && (i === 0 || position > saved[i - 1]) && lines[position] === texts[i])) return saved as number[];

    // Recover locks in older drafts without replacing the learner's edits.
    let start = 0;
    return texts.map((text, index) => {
      let position = lines.indexOf(text, start);
      if (position === -1) {
        // Reinsert before the next surviving lock if it precedes the original position.
        const next = texts.slice(index + 1).map(value => lines.indexOf(value, start)).find(line => line >= 0);
        position = Math.min(Math.max(start, locked[index] - 1), next ?? lines.length);
        lines.splice(position, 0, text);
      }
      start = position + 1;
      return position;
    });
  }

  private paintGutter() {
    if (!this.marks.length) return;
    this.editor.clearGutter(gutter);
    for (const { from } of this.ranges()) {
      const icon = document.createElement("span");
      icon.className = "locked-line-icon";
      icon.setAttribute("role", "img");
      icon.textContent = "🔒";
      icon.title = t("lockedLine");
      icon.dataset.i18nTitle = "lockedLine";
      icon.dataset.i18nAriaLabel = "lockedLine";
      icon.setAttribute("aria-label", icon.title);
      this.editor.setGutterMarker(from.line, gutter, icon);
    }
  }
}
