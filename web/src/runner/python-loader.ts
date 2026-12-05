// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import type { PyodideModule } from "../types/pyodide.js";

export async function loadPython() {
  const index = new URL("/runner/python-wasm/", self.location.href);
  const { loadPyodide }: PyodideModule = await import(new URL("pyodide.mjs", index).href);
  return loadPyodide({ indexURL: index.href });
}
