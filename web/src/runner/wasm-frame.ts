// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import type { RunRequest, RunResult, WorkerMessage } from "../types/runner.js";

const COMPILE_TIMEOUT = 25_000;
// The first compile also loads the compiler, which WebKit takes much longer to do.
const FIRST_COMPILE_TIMEOUT = 90_000;
const warmed = new Set<Tool>();
const CASE_TIMEOUT = { cpp: 3_000, java: 5_000, rust: 3_000 };
type Tool = keyof typeof CASE_TIMEOUT;

export interface JavaClassFile {
  path: string;
  bytes: Uint8Array<ArrayBuffer>;
}
type CompileResult = { bytes: Uint8Array } | { classes: JavaClassFile[] } | { error: string; stderr: string };

class WorkerTimeout extends Error {}

function request<T>(script: string, data: unknown, timeout: number, signal: AbortSignal): Promise<T> {
  signal.throwIfAborted();
  const worker = new Worker(new URL(script, import.meta.url), { type: "module" });
  let timer: ReturnType<typeof setTimeout>;
  let cancel: () => void;
  return new Promise<T>((resolve, reject) => {
    cancel = () => reject(signal.reason);
    timer = setTimeout(() => reject(new WorkerTimeout()), timeout);
    signal.addEventListener("abort", cancel, { once: true });
    worker.onmessage = ({ data }) => resolve(data);
    worker.onerror = () => reject(new Error("Compiler or execution worker failed"));
    worker.onmessageerror = () => reject(new Error("Compiler or execution worker response could not be read"));
    worker.postMessage(data);
  }).finally(() => {
    clearTimeout(timer);
    signal.removeEventListener("abort", cancel);
    worker.terminate();
  });
}

function failure(error: string, flags: Partial<RunResult> = {}): RunResult {
  return { salida: "", stderr: "", error, cortada: false, ...flags };
}

function validInput(codigo: string, casos: RunRequest["casos"]) {
  const encoder = new TextEncoder();
  return encoder.encode(codigo).length <= 40_000 && casos.length <= 16 &&
    casos.every(({ entrada }) => entrada.reduce((size, line) => size + encoder.encode(line).length + 1, 0) <= 8_192);
}

async function run(tool: Tool, payload: RunRequest, assets: string, signal: AbortSignal): Promise<RunResult[]> {
  const { codigo, casos, wasm } = payload;
  const keys = tool + "Wasm";
  if (!validInput(codigo, casos)) return casos.map(() => failure(keys + "InputLimit"));

  let compiled: CompileResult;
  if (tool === "rust") {
    if (!(wasm instanceof Uint8Array)) return casos.map(() => failure(keys + "Failed"));
    compiled = { bytes: wasm };
  } else {
    try {
      const limit = warmed.has(tool) ? COMPILE_TIMEOUT : FIRST_COMPILE_TIMEOUT;
      compiled = await request(`./${tool}.compile.worker.js`, { codigo, assets }, limit, signal);
      warmed.add(tool);
    } catch (error) {
      signal.throwIfAborted();
      return casos.map(() => error instanceof WorkerTimeout
        ? failure(keys + "CompileTimeout", { agotado: true, compilacion: true }) : failure(keys + "Failed"));
    }
  }
  if ("error" in compiled) {
    const { error, stderr } = compiled;
    return casos.map(() => failure(error, { stderr, compilacion: true }));
  }

  const results: RunResult[] = [];
  const worker = tool === "java" ? "./java.execute.worker.js" : "./cpp.execute.worker.js";
  for (const { entrada } of casos) {
    try {
      results.push(await request(worker, { ...compiled, assets, entrada, tool }, CASE_TIMEOUT[tool], signal));
    } catch (error) {
      signal.throwIfAborted();
      results.push(error instanceof WorkerTimeout
        ? failure(keys + "CaseTimeout", { agotado: true }) : failure(keys + "Failed"));
    }
  }
  return results;
}

function supportsJava() {
  // Check a minimal Wasm GC struct type and the decompression used by the JDK.
  try {
    new DecompressionStream("deflate-raw");
    return WebAssembly.validate(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 3, 1, 95, 0]));
  } catch {
    return false;
  }
}

const ASSET_PATH = {
  cpp: /^\/runner\/cpp-wasm\/[\d.]+(?:-eh\.\d+)?\/assets\/$/,
  java: /^\/runner\/java-wasm\/[a-f0-9]{40}\/engine\/dist\/$/,
};

export function startWasmFrame(tool: Tool, origin: string, send: (message: WorkerMessage) => void) {
  const assets = new URLSearchParams(location.hash.slice(1)).get(tool) ?? "";
  const keys = tool + "Wasm";
  if ((tool !== "rust" && !ASSET_PATH[tool].test(assets)) || typeof Worker !== "function"
      || typeof WebAssembly !== "object" || (tool === "java" && !supportsJava())) {
    send({ tipo: "fallo_carga" });
    return;
  }
  let active: AbortController | undefined;
  addEventListener("message", (event) => {
    if (event.origin !== origin || event.source !== parent) return;
    if (event.data?.tipo === "cancelar") {
      active?.abort();
      return;
    }
    if (event.data?.tipo !== "peticion") return;
    active?.abort();
    const job = new AbortController();
    active = job;
    const payload: RunRequest & { id: string } = event.data.payload;
    void run(tool, payload, assets, job.signal).then((resultados) => {
      if (!job.signal.aborted) send({ tipo: "resultado", id: payload.id, resultados });
    }).catch(() => {
      if (!job.signal.aborted) {
        send({ tipo: "resultado", id: payload.id, resultados: payload.casos.map(() => failure(keys + "Failed")) });
      }
    }).finally(() => {
      if (active === job) active = undefined;
    });
  });
  addEventListener("pagehide", () => active?.abort());
  send({ tipo: "listo" });
}
