// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { readFileSync } from "node:fs";

const { wasm, entrada } = JSON.parse(readFileSync(0, "utf8"));
globalThis.self = { postMessage: (result) => process.stdout.write(JSON.stringify(result)) };
await import("../../web/dist/runner/cpp.execute.worker.js");
await self.onmessage({ data: { bytes: new Uint8Array(Buffer.from(wasm, "base64")), entrada, tool: "rust" } });
