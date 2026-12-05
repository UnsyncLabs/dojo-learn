// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { readFileSync } from "node:fs";
import { build } from "esbuild";

const packages = new URL("../node_modules/", import.meta.url);
await build({
  entryPoints: ["web/src/runner/wasm-frame.ts"],
  outdir: "web/dist/runner",
  bundle: true,
  format: "esm",
  target: "es2022",
});

const notices = [
  "@live-codes/clang-wasm/LICENSE",
  "@live-codes/clang-wasm/THIRD-PARTY-NOTICES.md",
  "@wasm-idle/llvm-core/LICENSE.llvm.txt",
  "@wasm-idle/llvm-core/LICENSE.emscripten.txt",
  "@bjorn3/browser_wasi_shim/LICENSE-MIT",
  "fflate/LICENSE",
].map((path) => path + "\n\n" + readFileSync(new URL(path, packages), "utf8"));

await build({
  entryPoints: ["web/src/runner/cpp.compile.worker.ts", "web/src/runner/cpp.execute.worker.ts"],
  outdir: "web/dist/runner",
  bundle: true,
  format: "esm",
  target: "es2022",
  banner: { js: "/*!\n" + notices.join("\n\n").replaceAll("*/", "* /") + "\n*/" },
});
