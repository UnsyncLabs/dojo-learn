// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { CLANG_DRIVER_DEFAULT_ARGS, compilerDiagnostics, createToolchain } from "@live-codes/clang-wasm/toolchain";

const scope = self as DedicatedWorkerGlobalScope;

// WebKitGTK can stall in compileStreaming under the runner CSP. Use buffered
// compilation in this worker on every engine so both paths use the same assets.
WebAssembly.compileStreaming = async (response) => WebAssembly.compile(await (await response).arrayBuffer());

scope.onmessage = async ({ data }: MessageEvent<{ codigo: string; assets: string }>) => {
  try {
    const { runtime, captureCompilerOutput } = await createToolchain({ baseUrl: new URL(data.assets, location.href) });
    const { result, raw, error } = await captureCompilerOutput(() => runtime.compileArtifact(data.codigo, {
      language: "CPP",
      fileName: "main.cpp",
      compileArgs: [...CLANG_DRIVER_DEFAULT_ARGS, "-std=c++17"],
      maxWasmMemoryBytes: 64 * 1024 * 1024,
    }));
    if (error) {
      const diagnostics = compilerDiagnostics(raw).join("\n") || error.message;
      scope.postMessage({ error: "cppWasmCompileFailed", stderr: diagnostics.slice(0, 64 * 1024) });
    } else {
      // Only send the WASI artifact, with no compiler filesystem or runtime.
      const bytes = result.bytes instanceof Uint8Array ? Uint8Array.from(result.bytes) : new Uint8Array(result.bytes);
      scope.postMessage({ bytes }, [bytes.buffer]);
    }
  } catch (error) {
    scope.postMessage({ error: "cppWasmFailed", stderr: String(error) });
  }
};
