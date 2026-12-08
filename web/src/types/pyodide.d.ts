// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

export interface PyProxy {
  destroy(): void;
}

type PyCallable<Args extends unknown[]> = PyProxy & ((...args: Args) => string);

export interface Pyodide {
  globals: {
    get(name: "_dojo_run"): PyCallable<[string, PyProxy, string, ((salida: string) => string | null)?]>;
    get(name: "_dojo_completar"): PyCallable<[string, number, number]>;
    get(name: "_dojo_consola"): PyProxy & ((linea: string, sinInput: string) => Promise<string>);
  };
  loadPackage(name: string, options: { messageCallback: () => void }): Promise<void>;
  runPython(code: string): unknown;
  toPy(value: string[]): PyProxy;
}

export interface PyodideModule {
  loadPyodide(options: { indexURL: string }): Promise<Pyodide>;
}
