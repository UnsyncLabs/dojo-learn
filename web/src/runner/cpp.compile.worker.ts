// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import { CLANG_DRIVER_DEFAULT_ARGS, compilerDiagnostics, createToolchain } from "@live-codes/clang-wasm/toolchain";
import { BrowserClangRuntime } from "@wasm-idle/llvm-core/clang";
import { supportsCppExceptions } from "../runners/cpp-exceptions.js";
import { CompilerAssetStalled } from "./compiler-asset-fetch.js";
import { proxyCompilerAssets } from "./compiler-asset-proxy.js";
import { wasmDiagnostic } from "./wasm-frame.js";

const scope = self as DedicatedWorkerGlobalScope;
const nativeFetch = scope.fetch.bind(scope);
const EXCEPTION_ARGS = [
  "-fcxx-exceptions", "-fexceptions", "-exception-model=wasm", "-target-feature", "+exception-handling",
  "-mllvm", "-wasm-enable-eh", "-mllvm", "-wasm-use-legacy-eh=false",
];

// WebKitGTK can stall in compileStreaming under the runner CSP. Use buffered
// compilation in this worker on every engine so both paths use the same assets.
WebAssembly.compileStreaming = async (response) => WebAssembly.compile(await (await response).arrayBuffer());

type CompileRequest = { codigo: string; assets: string; assetDeadline: number; assetPort: MessagePort };

scope.onmessage = async ({ data }: MessageEvent<CompileRequest>) => {
  try {
    const hasExnref = supportsCppExceptions();
    const baseUrl = new URL(data.assets, location.href);
    const legacyPath = baseUrl.pathname.replace(/-eh\.\d+\/assets\/$/, "/assets/");
    const exceptions = hasExnref && baseUrl.pathname !== legacyPath;
    if (!exceptions) baseUrl.pathname = legacyPath;

    // The runner iframe downloads every compiler asset (see compiler-asset-proxy).
    const assets = proxyCompilerAssets(data.assetPort, new URL("/runner/cpp-wasm/", location.href), nativeFetch);
    scope.fetch = assets.fetch;
    // Take clang and lld already compiled by the iframe.
    const getModule = BrowserClangRuntime.prototype.getModule;
    BrowserClangRuntime.prototype.getModule = function (name, progress, signal) {
      return assets.getModule(name) ?? getModule.call(this, name, progress, signal);
    };
    const { runtime, captureCompilerOutput } = await createToolchain({ baseUrl });
    if (exceptions) {
      // LiveCodes 0.3.0 has no link-arguments option. Keep its pinned LLD
      // invocation and add the unwinder to the C++ libraries for this worker.
      const run = runtime.run.bind(runtime);
      runtime.run = (module: WebAssembly.Module, output: boolean, ...args: string[]) => {
        if (args[0] === "wasm-ld") args.splice(args.indexOf("-lc++abi") + 1, 0, "-lunwind");
        return run(module, output, ...args);
      };
    }
    const { result, raw, error } = await captureCompilerOutput(() => runtime.compileArtifact(data.codigo, {
      language: "CPP",
      fileName: "main.cpp",
      compileArgs: [...CLANG_DRIVER_DEFAULT_ARGS, "-std=c++17", ...(exceptions ? EXCEPTION_ARGS : [])],
      maxWasmMemoryBytes: 64 * 1024 * 1024,
    }));
    if (error) {
      if (error instanceof CompilerAssetStalled) throw error;
      const diagnostics = compilerDiagnostics(raw).join("\n");
      const stderr = diagnostics || error.message;
      const key = !hasExnref && /cannot use '(?:try|throw)' with exceptions disabled/.test(diagnostics)
        ? "cppWasmExceptionsUnsupported" : "cppWasmCompileFailed";
      scope.postMessage({
        error: key,
        stderr: stderr.slice(0, 64 * 1024),
        ...(!diagnostics ? { diagnostic: wasmDiagnostic(error) } : {}),
      });
    } else {
      // Only send the WASI artifact, with no compiler filesystem or runtime.
      const bytes = result.bytes instanceof Uint8Array ? Uint8Array.from(result.bytes) : new Uint8Array(result.bytes);
      scope.postMessage({ bytes }, [bytes.buffer]);
    }
  } catch (error) {
    const key = error instanceof CompilerAssetStalled ? "cppWasmAssetStalled" : "cppWasmFailed";
    scope.postMessage({ error: key, stderr: "", diagnostic: wasmDiagnostic(error) });
  }
};
