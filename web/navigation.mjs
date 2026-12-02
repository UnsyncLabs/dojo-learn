// @ts-check
// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

export function nextUnit(units) {
  return units.find((unit) => unit.estado !== "hecha");
}

export function showWelcome({ map, routes, visited }) {
  if (!map) return true;
  if (visited || routes.some((route) => route.hechas > 0)) return false;
  return !map.unidades.some((unit) => unit.estado !== "pendiente"
    || unit.retos.some((challenge) => challenge.intentos > 0 || challenge.aprobado));
}

export function isShortcutHelp(event) {
  return event.key === "?" && !event.defaultPrevented && !event.repeat && !event.isComposing
    && !event.ctrlKey && !event.altKey && !event.metaKey
    && !event.target?.isContentEditable
    && !event.target?.closest?.("input, textarea, select, [role='textbox']");
}
