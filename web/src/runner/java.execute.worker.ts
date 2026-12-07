// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import type { RunResult } from "../types/runner.js";
import type { JavaClassFile } from "./wasm-frame.js";
import { skipReaderRelease } from "./webkit-streams.js";

skipReaderRelease();

interface JVM {
  run(options: { classes: JavaClassFile[]; mainClass: string; stdin: string; outputLimit: number }): Promise<{
    stdout: string;
    stderr: string;
    exitCode: number | null;
    outputTruncated: boolean;
    error?: string;
  }>;
}

const scope = self as DedicatedWorkerGlobalScope;

scope.onmessage = async ({ data }: MessageEvent<{ classes: JavaClassFile[]; assets: string; entrada: string[] }>) => {
  const result: RunResult = { salida: "", stderr: "", error: "", cortada: false };
  try {
    const base = new URL(data.assets + "runner/", location.href);
    const { createRunner } = await import(new URL("runner-host.mjs", base).href) as {
      createRunner(): Promise<JVM>;
    };
    const jvm = await createRunner();
    const stdin = data.entrada.length ? data.entrada.join("\n") + "\n" : "";
    const outcome = await jvm.run({ classes: data.classes, mainClass: "Main", stdin, outputLimit: 64 * 1024 });
    result.salida = outcome.stdout;
    result.stderr = outcome.stderr || outcome.error || "";
    result.cortada = outcome.outputTruncated;
    if (result.cortada) result.error = "javaWasmOutputLimit";
    else if (outcome.exitCode !== 0 || outcome.error) result.error = "javaWasmExit";
  } catch (error) {
    result.error = "javaWasmFailed";
    result.stderr = String(error);
  }
  scope.postMessage(result);
};
