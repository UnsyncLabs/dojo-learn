// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// Interactive Python console (>>>) for the practice desk. Each line goes to
// the Python worker, which keeps the variables between lines, so learners can
// follow books that use the interpreter instead of a file.

import { errorMessage, t } from "./i18n.js";

import type { ConsoleResult } from "./types/runner.js";

export const PROMPT = ">>>";
export const CONTINUATION = "...";
const HISTORY_LIMIT = 200;

export interface ConsoleBackend {
  consola(linea: string): Promise<ConsoleResult>;
  reiniciarConsola(): Promise<void>;
}

// Previous lines, recalled with the arrow keys like a terminal.
export class ConsoleHistory {
  private lines: string[] = [];
  private position = 0;
  private draft = "";

  add(line: string) {
    if (line.trim() && this.lines.at(-1) !== line) this.lines.push(line);
    if (this.lines.length > HISTORY_LIMIT) this.lines.shift();
    this.position = this.lines.length;
    this.draft = "";
  }

  previous(current: string) {
    if (this.position === this.lines.length) this.draft = current;
    if (this.position > 0) this.position--;
    return this.lines[this.position] ?? current;
  }

  next(current: string) {
    if (this.position >= this.lines.length) return current;
    this.position++;
    return this.position === this.lines.length ? this.draft : this.lines[this.position];
  }
}

// Pasted text runs line by line, as in a terminal. A final line break is an
// empty line, which closes an open block such as a pasted def.
export function consoleLines(text: string) {
  return text.replace(/\r\n?/g, "\n").split("\n");
}

// Text blocks shown for one result, in the order a terminal prints them.
export function resultBlocks(result: ConsoleResult): { text: string; kind: "salida" | "error" | "aviso" }[] {
  const blocks: { text: string; kind: "salida" | "error" | "aviso" }[] = [];
  if (result.salida) blocks.push({ text: result.salida, kind: "salida" });
  if (result.valor) blocks.push({ text: result.valor + "\n", kind: "salida" });
  if (result.stderr || result.error) blocks.push({ text: result.stderr + result.error, kind: "error" });
  if (result.cortada) blocks.push({ text: t("truncated").trim() + "\n", kind: "aviso" });
  if (result.reiniciada) blocks.push({ text: t("consoleRestarted") + "\n", kind: "aviso" });
  return blocks;
}

export class InteractiveConsole {
  private history = new ConsoleHistory();
  private continuing = false;
  private running = false;
  private lastBackend: ConsoleBackend | null = null;

  constructor(
    private log: HTMLElement,
    private input: HTMLTextAreaElement,
    private prompt: HTMLElement,
    private backend: () => ConsoleBackend | null,
    private busy: (running: boolean) => void,
    private blocked: () => boolean,
  ) {
    input.addEventListener("keydown", (event) => this.onKey(event));
  }

  get empty() {
    return !this.log.firstChild;
  }

  // Called whenever the runner changes state: the input only works with a
  // ready Python runner and while nothing else is running.
  refresh() {
    const backend = this.backend();
    // A runner that is only reloading keeps the same object; a different
    // runner means a new Python, so the variables are gone.
    if (backend && backend !== this.lastBackend) {
      if (this.lastBackend && !this.empty) this.write(t("consoleRestarted") + "\n", "aviso");
      this.lastBackend = backend;
      this.setContinuing(false);
    }
    this.input.disabled = !backend || this.running || this.blocked();
    this.log.dataset.vacio = t("deskConsoleEmpty");
  }

  clear() {
    this.log.replaceChildren();
  }

  async restart() {
    const backend = this.backend();
    if (!backend || this.running || this.blocked()) return;
    this.setRunning(true);
    try {
      await backend.reiniciarConsola();
      this.clear();
      this.write(t("consoleRestartedByUser") + "\n", "aviso");
      this.setContinuing(false);
    } catch (error) {
      this.write(errorMessage(error) + "\n", "error");
    } finally {
      this.setRunning(false);
      this.input.focus();
    }
  }

  private onKey(event: KeyboardEvent) {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      void this.submit();
    } else if (event.key === "l" && event.ctrlKey && !event.altKey && !event.metaKey) {
      event.preventDefault();
      this.clear();
    } else if (event.key === "ArrowUp" && !this.input.value.slice(0, this.input.selectionStart).includes("\n")) {
      event.preventDefault();
      this.setInput(this.history.previous(this.input.value));
    } else if (event.key === "ArrowDown" && !this.input.value.slice(this.input.selectionEnd).includes("\n")) {
      event.preventDefault();
      this.setInput(this.history.next(this.input.value));
    }
  }

  async submit() {
    const backend = this.backend();
    if (!backend || this.running || this.blocked()) return;
    const lines = consoleLines(this.input.value);
    this.input.value = "";
    this.setRunning(true);
    try {
      for (const line of lines) {
        this.history.add(line);
        this.write(`${this.continuing ? CONTINUATION : PROMPT} ${line}\n`, "codigo");
        const result = await backend.consola(line);
        if (this.backend() !== backend) return;
        for (const block of resultBlocks(result)) this.write(block.text, block.kind);
        this.setContinuing(result.estado === "incompleto");
        if (result.reiniciada) break;
      }
    } catch (error) {
      this.write(errorMessage(error) + "\n", "error");
      this.setContinuing(false);
    } finally {
      this.setRunning(false);
      this.input.focus();
    }
  }

  private setRunning(running: boolean) {
    this.running = running;
    this.log.setAttribute("aria-busy", String(running));
    this.busy(running);
    this.refresh();
  }

  private setContinuing(continuing: boolean) {
    this.continuing = continuing;
    this.prompt.textContent = continuing ? CONTINUATION : PROMPT;
  }

  private setInput(value: string) {
    this.input.value = value;
    this.input.setSelectionRange(value.length, value.length);
  }

  private write(text: string, kind: "codigo" | "salida" | "error" | "aviso") {
    const span = document.createElement("span");
    span.className = "consola-" + kind;
    span.textContent = text;
    this.log.append(span);
    this.log.scrollTop = this.log.scrollHeight;
  }
}
