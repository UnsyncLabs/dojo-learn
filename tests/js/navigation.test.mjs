// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import assert from "node:assert/strict";
import test from "node:test";

import { bundledRoutes, isShortcutHelp, nextUnit, showWelcome } from "../../web/dist/navigation.js";

test("welcome is the entry point for an empty Dojo and an unstarted first visit", () => {
  const challenge = { intentos: 0, aprobado: false };
  const unit = { estado: "pendiente", retos: [challenge] };
  const empty = { map: null, routes: [], visited: true };
  const first = { map: { unidades: [unit] }, routes: [{ hechas: 0 }], visited: false };
  assert.equal(showWelcome(empty), true);
  assert.equal(showWelcome(first), true);
  assert.equal(showWelcome({ ...first, visited: true }), false);
  assert.equal(showWelcome({ ...first, routes: [{ hechas: 1 }] }), false);
  challenge.intentos = 1;
  assert.equal(showWelcome(first), false);
  challenge.intentos = 0;
  unit.estado = "en_curso";
  assert.equal(showWelcome(first), false);
});

test("welcome lists every bundled route, with the Python courses first and in order", () => {
  const routes = [
    { id: "my-book", fuente: "libro" }, { id: "cpp-start", fuente: "ejemplo" },
    { id: "python-sql", fuente: "ejemplo" }, { id: "python-data-structures", fuente: "ejemplo" }, { id: "python-intermediate", fuente: "ejemplo" },
    { id: "python-start", fuente: "ejemplo" }, { id: "rust-start", fuente: "ejemplo" },
    { id: "generated", fuente: "ia" },
  ];
  assert.deepEqual(bundledRoutes(routes).map((route) => route.id),
    ["python-start", "python-intermediate", "python-data-structures", "python-sql", "cpp-start", "rust-start"]);
  assert.equal(routes[0].id, "my-book");
});

test("Continue selects the first unfinished unit in route order", () => {
  const first = { numero: 1, estado: "hecha" };
  const second = { numero: 2, estado: "pendiente" };
  const third = { numero: 3, estado: "en_curso" };
  assert.equal(nextUnit([first, second, third]), second);
  assert.equal(nextUnit([first, third]), third);
  assert.equal(nextUnit([first]), undefined);
  assert.equal(nextUnit([]), undefined);
});

test("question mark opens help outside fields and allows Shift for keyboard layouts", () => {
  const shortcut = { key: "?", shiftKey: true, target: { closest: () => null } };
  assert.equal(isShortcutHelp(shortcut), true);
  for (const change of [
    { key: "/" }, { ctrlKey: true }, { altKey: true }, { metaKey: true }, { repeat: true },
    { isComposing: true }, { defaultPrevented: true }, { target: { isContentEditable: true } },
    { target: { closest: () => ({ tagName: "TEXTAREA" }) } },
  ]) assert.equal(isShortcutHelp({ ...shortcut, ...change }), false);
});
