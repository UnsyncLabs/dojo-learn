// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { executeBrowserClangArtifact } from "@wasm-idle/llvm-core/clang";
import { wasmDiagnostic } from "./wasm-frame.js";

import type { RunResult } from "../types/runner.js";

const scope = self as DedicatedWorkerGlobalScope;
const OUTPUT_LIMIT = 64 * 1024;
class OutputLimit extends Error {}

scope.onmessage = async ({ data }: MessageEvent<{ bytes: Uint8Array<ArrayBuffer>; entrada: string[]; tool?: "cpp" | "rust" }>) => {
  const result: RunResult = { salida: "", stderr: "", error: "", cortada: false };
  const keys = (data.tool === "rust" ? "rust" : "cpp") + "Wasm";
  const encoder = new TextEncoder();
  let stdin = data.entrada.length ? encoder.encode(data.entrada.join("\n") + "\n") : null;
  let remaining = OUTPUT_LIMIT;
  function capture(key: "salida" | "stderr", chunk: string) {
    const bytes = encoder.encode(chunk);
    if (bytes.length > remaining) {
      result[key] += new TextDecoder().decode(bytes.subarray(0, remaining), { stream: true });
      throw new OutputLimit();
    }
    remaining -= bytes.length;
    result[key] += chunk;
  }

  try {
    const { exitCode } = await executeBrowserClangArtifact({
      bytes: data.bytes, target: "wasm32-wasi", format: "wasi-core-wasm", fileName: "main.wasm", language: "CPP",
    }, {
      maxWasmMemoryBytes: 64 * 1024 * 1024,
      extraImports: ({ host }) => {
        // These challenges need only stdin, stdout, and stderr.
        host.fds.splice(3);
        return {};
      },
      stdin: () => {
        const input = stdin;
        stdin = null;
        return input;
      },
      stdout: (chunk) => capture("salida", chunk),
      stderr: (chunk) => capture("stderr", chunk),
    });
    if (exitCode) result.error = keys + "Exit";
  } catch (error) {
    if (error instanceof OutputLimit) {
      result.cortada = true;
      result.error = keys + "OutputLimit";
    } else {
      result.error = keys + "Exit";
      result.diagnostic = wasmDiagnostic(error);
    }
  }
  scope.postMessage(result);
};
