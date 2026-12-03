// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

declare module "*vendor/pyodide/pyodide.mjs" {
  export interface PyProxy {
    destroy(): void;
  }

  type PyCallable<Args extends unknown[]> = PyProxy & ((...args: Args) => string);

  export interface Pyodide {
    globals: {
      get(name: "_dojo_run"): PyCallable<[string, PyProxy, string]>;
      get(name: "_dojo_completar"): PyCallable<[string, number, number]>;
    };
    loadPackage(name: string, options: { messageCallback: () => void }): Promise<void>;
    runPython(code: string): unknown;
    toPy(value: string[]): PyProxy;
  }

  export function loadPyodide(options: { indexURL: string }): Promise<Pyodide>;
}
