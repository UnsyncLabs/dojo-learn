// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

// On the first compile, WebKit also needs time to load the compiler.
export const FIRST_COMPILE_TIMEOUT = 90_000;
export const CASE_TIMEOUT = { cpp: 3_000, java: 5_000, rust: 3_000 };
export const MAX_CASES = 16;
export type Tool = keyof typeof CASE_TIMEOUT;

export function wasmRequestTimeout(tool: Tool, caseCount: number) {
  const compile = tool === "rust" ? 0 : FIRST_COMPILE_TIMEOUT;
  // Let the frame report its own deadline, with time for worker and frame messages.
  return compile + Math.min(caseCount, MAX_CASES) * CASE_TIMEOUT[tool] + 5_000;
}
