// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import type { RunRequest, RunResult, WorkerMessage } from "../types/runner.js";

const COMPILE_TIMEOUT = 25_000;
const CASE_TIMEOUT = 3_000;

type CompileResult = { bytes: Uint8Array } | { error: string; stderr: string };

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
    worker.onerror = () => reject(new Error("C++ worker failed"));
    worker.onmessageerror = () => reject(new Error("C++ worker response could not be read"));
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

async function run(payload: RunRequest, assets: string, signal: AbortSignal): Promise<RunResult[]> {
  const { codigo, casos } = payload;
  const encoder = new TextEncoder();
  const invalid = encoder.encode(codigo).length > 40_000 || casos.length > 16 ||
    casos.some(({ entrada }) => entrada.reduce((size, line) => size + encoder.encode(line).length + 1, 0) > 8_192);
  if (invalid) return casos.map(() => failure("cppWasmInputLimit"));

  let compiled: CompileResult;
  try {
    compiled = await request("./cpp.compile.worker.js", { codigo, assets }, COMPILE_TIMEOUT, signal);
  } catch (error) {
    signal.throwIfAborted();
    return casos.map(() => error instanceof WorkerTimeout
      ? failure("cppWasmCompileTimeout", { agotado: true }) : failure("cppWasmFailed"));
  }
  if ("error" in compiled) {
    const { error, stderr } = compiled;
    return casos.map(() => failure(error, { stderr }));
  }

  const results: RunResult[] = [];
  for (const { entrada } of casos) {
    try {
      results.push(await request("./cpp.execute.worker.js", { bytes: compiled.bytes, entrada }, CASE_TIMEOUT, signal));
    } catch (error) {
      signal.throwIfAborted();
      results.push(error instanceof WorkerTimeout
        ? failure("cppWasmCaseTimeout", { agotado: true }) : failure("cppWasmFailed"));
    }
  }
  return results;
}

export function startCppFrame(origin: string, send: (message: WorkerMessage) => void) {
  const assets = new URLSearchParams(location.hash.slice(1)).get("cpp");
  if (!assets || !/^\/runner\/cpp-wasm\/[\d.]+\/assets\/$/.test(assets)
      || typeof Worker !== "function" || typeof WebAssembly !== "object") {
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
    void run(payload, assets, job.signal).then((resultados) => {
      if (!job.signal.aborted) send({ tipo: "resultado", id: payload.id, resultados });
    }).catch(() => {
      if (!job.signal.aborted) {
        send({ tipo: "resultado", id: payload.id, resultados: payload.casos.map(() => failure("cppWasmFailed")) });
      }
    }).finally(() => {
      if (active === job) active = undefined;
    });
  });
  addEventListener("pagehide", () => active?.abort());
  send({ tipo: "listo" });
}
