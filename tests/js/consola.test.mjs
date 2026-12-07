// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

import assert from "node:assert/strict";
import test from "node:test";

import { ConsoleHistory, consoleLines, resultBlocks } from "../../web/dist/consola.js";
import { setMessages } from "../../web/dist/i18n.js";

test("arrows walk back through previous lines and return to the unfinished draft", () => {
  const history = new ConsoleHistory();
  history.add("x = 5");
  history.add("x * 2");
  history.add("x * 2");
  history.add("   ");
  assert.equal(history.previous("dra"), "x * 2");
  assert.equal(history.previous("x * 2"), "x = 5");
  assert.equal(history.previous("x = 5"), "x = 5");
  assert.equal(history.next("x = 5"), "x * 2");
  assert.equal(history.next("x * 2"), "dra");
  assert.equal(history.next("dra"), "dra");
});

test("history keeps the last 200 lines", () => {
  const history = new ConsoleHistory();
  for (let i = 0; i < 205; i++) history.add(`line ${i}`);
  let line = "";
  for (let i = 0; i < 300; i++) line = history.previous(line);
  assert.equal(line, "line 5");
});

test("pasted text runs one line at a time, and a final line break closes the block", () => {
  assert.deepEqual(consoleLines("int(7.7)"), ["int(7.7)"]);
  assert.deepEqual(consoleLines("def f():\r\n    return 1\n\nf()"), ["def f():", "    return 1", "", "f()"]);
  assert.deepEqual(consoleLines("def f():\n    return 1\n"), ["def f():", "    return 1", ""]);
  assert.deepEqual(consoleLines(""), [""]);
});

test("a result prints output, then the value, then the error, like a terminal", () => {
  setMessages({ truncated: "\n[cut]", consoleRestarted: "Restarted." });
  const base = { estado: "completo", salida: "", stderr: "", valor: "", error: "", cortada: false };
  assert.deepEqual(resultBlocks(base), []);
  assert.deepEqual(resultBlocks({ ...base, valor: "7" }), [{ text: "7\n", kind: "salida" }]);
  assert.deepEqual(resultBlocks({ ...base, salida: "hola\n", error: "Traceback\n", cortada: true, reiniciada: true }), [
    { text: "hola\n", kind: "salida" },
    { text: "Traceback\n", kind: "error" },
    { text: "[cut]\n", kind: "aviso" },
    { text: "Restarted.\n", kind: "aviso" },
  ]);
});
