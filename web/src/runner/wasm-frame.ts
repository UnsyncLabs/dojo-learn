// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import { CASE_TIMEOUT, FIRST_COMPILE_TIMEOUT, MAX_CASES, type Tool } from "../runners/wasm-limits.js";
import type { RunRequest, RunResult, WorkerMessage } from "../types/runner.js";
import { compilerAssetCache, serveCompilerAssets } from "./compiler-asset-proxy.js";

const COMPILE_TIMEOUT = 60_000;
const warmed = new Set<Tool>();
// Finished C++ compiler downloads and compiled tool modules, kept while this
// runner iframe lives.
const cppAssets = compilerAssetCache();
const CPP_ASSET_ROOT = "/runner/cpp-wasm/";

export function wasmDiagnostic(error: unknown): string {
  if (!(error instanceof Error)) return String(error).slice(0, 8_192);
  const summary = [error.name, error.message].filter(Boolean).join(": ");
  return [summary, error.stack].filter(Boolean).join("\n").slice(0, 8_192);
}

export interface JavaClassFile {
  path: string;
  bytes: Uint8Array<ArrayBuffer>;
}
type CompileResult = { bytes: Uint8Array } | { classes: JavaClassFile[] } |
  { error: string; stderr: string; diagnostic?: string };

class WorkerTimeout extends Error {}

function request<T>(script: string, data: unknown, timeout: number, signal: AbortSignal,
  transfer: Transferable[] = []): Promise<T> {
  signal.throwIfAborted();
  const worker = new Worker(new URL(script, import.meta.url), { type: "module" });
  let timer: ReturnType<typeof setTimeout>;
  let cancel: () => void;
  return new Promise<T>((resolve, reject) => {
    cancel = () => reject(signal.reason);
    timer = setTimeout(() => reject(new WorkerTimeout()), timeout);
    signal.addEventListener("abort", cancel, { once: true });
    worker.onmessage = ({ data }) => resolve(data);
    worker.onerror = ({ error, message, filename, lineno, colno }) => {
      const source = filename ? ` (${filename}:${lineno}:${colno})` : "";
      reject(error ?? new Error(`${message || `Worker failed: ${script}`}${source}`));
    };
    worker.onmessageerror = () => reject(new Error("Compiler or execution worker response could not be read"));
    worker.postMessage(data, transfer);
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
  return encoder.encode(codigo).length <= 40_000 && casos.length <= MAX_CASES &&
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
      // Leave time for the worker to report a stalled asset before termination.
      const assetDeadline = Date.now() + limit - 1_000;
      if (tool === "cpp") {
        const channel = new MessageChannel();
        serveCompilerAssets(channel.port1, new URL(CPP_ASSET_ROOT, location.href), assetDeadline, cppAssets);
        try {
          compiled = await request("./cpp.compile.worker.js", { codigo, assets, assetDeadline, assetPort: channel.port2 },
            limit, signal, [channel.port2]);
        } finally {
          channel.port1.close();
        }
      } else {
        compiled = await request(`./${tool}.compile.worker.js`, { codigo, assets, assetDeadline }, limit, signal);
      }
      warmed.add(tool);
    } catch (error) {
      signal.throwIfAborted();
      return casos.map(() => error instanceof WorkerTimeout
        ? failure(keys + "CompileTimeout", { agotado: true, compilacion: true })
        : failure(keys + "Failed", { compilacion: true, diagnostic: wasmDiagnostic(error) }));
    }
  }
  if ("error" in compiled) {
    const { error, stderr, diagnostic } = compiled;
    return casos.map(() => failure(error, { stderr, compilacion: true, ...(diagnostic ? { diagnostic } : {}) }));
  }

  const results: RunResult[] = [];
  const worker = tool === "java" ? "./java.execute.worker.js" : "./cpp.execute.worker.js";
  for (const { entrada } of casos) {
    try {
      results.push(await request(worker, { ...compiled, assets, entrada, tool }, CASE_TIMEOUT[tool], signal));
    } catch (error) {
      signal.throwIfAborted();
      results.push(error instanceof WorkerTimeout
        ? failure(keys + "CaseTimeout", { agotado: true })
        : failure(keys + "Failed", { diagnostic: wasmDiagnostic(error) }));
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
    }).catch((error) => {
      if (!job.signal.aborted) {
        const diagnostic = wasmDiagnostic(error);
        send({ tipo: "resultado", id: payload.id, resultados: payload.casos.map(() => failure(keys + "Failed", { diagnostic })) });
      }
    }).finally(() => {
      if (active === job) active = undefined;
    });
  });
  addEventListener("pagehide", () => active?.abort());
  send({ tipo: "listo" });
}
