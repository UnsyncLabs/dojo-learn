// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import type { JavaClassFile } from "./wasm-frame.js";
import { skipReaderRelease } from "./webkit-streams.js";

skipReaderRelease();

interface Javac {
  compile(files: { path: string; text: string }[]): {
    success: boolean;
    output: string;
    classes: JavaClassFile[];
  };
}

const scope = self as DedicatedWorkerGlobalScope;

scope.onmessage = async ({ data }: MessageEvent<{ codigo: string; assets: string }>) => {
  try {
    const base = new URL(data.assets + "compiler/", location.href);
    const { createJavac } = await import(new URL("javac-host.mjs", base).href) as {
      createJavac(options: { wasm: URL; sdk: URL }): Promise<Javac>;
    };
    const javac = await createJavac({ wasm: new URL("javac.wasm", base), sdk: new URL("java-base-sdk.bin", base) });
    const result = javac.compile([{ path: "Main.java", text: data.codigo }]);
    if (!result.success) {
      scope.postMessage({ error: "javaWasmCompileFailed", stderr: result.output.slice(0, 64 * 1024) });
      return;
    }
    // Copy out of the compiler's views before transferring the class files.
    const classes = result.classes.map(({ path, bytes }) => ({ path, bytes: Uint8Array.from(bytes) }));
    scope.postMessage({ classes }, classes.map(({ bytes }) => bytes.buffer));
  } catch (error) {
    scope.postMessage({ error: "javaWasmFailed", stderr: String(error) });
  }
};
