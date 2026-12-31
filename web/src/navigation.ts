// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.6)

import type { RouteMap, RouteSummary, Unit } from "./types/api.js";

export function nextUnit<T extends Pick<Unit, "estado">>(units: T[]) {
  return units.find((unit) => unit.estado !== "hecha");
}

// The Python courses follow one another; the other bundled routes keep the server's order.
const PYTHON_COURSE = ["python-start", "python-intermediate", "python-data-structures", "python-sql"];

export function bundledRoutes<T extends Pick<RouteSummary, "id" | "fuente">>(routes: T[]) {
  const position = (route: T) => {
    const index = PYTHON_COURSE.indexOf(route.id);
    return index < 0 ? PYTHON_COURSE.length : index;
  };
  return routes.filter((route) => route.fuente === "ejemplo")
    .sort((a, b) => position(a) - position(b));
}

export function showWelcome({ map, routes, visited }: {
  map: Pick<RouteMap, "unidades"> | null;
  routes: RouteSummary[];
  visited: string | null;
}) {
  if (!map) return true;
  if (visited || routes.some((route) => route.hechas > 0)) return false;
  return !map.unidades.some((unit) => unit.estado !== "pendiente"
    || unit.retos.some((challenge) => challenge.intentos > 0 || challenge.aprobado));
}

export function isShortcutHelp(event: KeyboardEvent) {
  const target = event.target as HTMLElement | null;
  return event.key === "?" && !event.defaultPrevented && !event.repeat && !event.isComposing
    && !event.ctrlKey && !event.altKey && !event.metaKey
    && !target?.isContentEditable
    && !target?.closest?.("input, textarea, select, [role='textbox']");
}
