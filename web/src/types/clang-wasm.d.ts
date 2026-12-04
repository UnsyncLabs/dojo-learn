// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

declare module "@live-codes/clang-wasm/toolchain" {
  import type { BrowserClangRuntime } from "@wasm-idle/llvm-core/clang";

  export const CLANG_DRIVER_DEFAULT_ARGS: readonly string[];
  export function compilerDiagnostics(raw: string): string[];
  export function createToolchain(options: { baseUrl: URL }): Promise<{
    runtime: BrowserClangRuntime;
    captureCompilerOutput<T>(work: () => Promise<T>): Promise<{ result: T; raw: string; error: Error | null }>;
  }>;
}
