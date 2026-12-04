// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { WasmRunner } from "./wasm.js";

import type { RunnerLanguage, RunnerStatus } from "../types/runner.js";

export class Runner extends WasmRunner {
  constructor(status: RunnerStatus, language: RunnerLanguage, retry: boolean) {
    super(status, language, retry, "java");
  }
}
