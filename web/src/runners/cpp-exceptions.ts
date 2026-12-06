// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

// Safari and the macOS app (WKWebView) validate exnref, but the exception
// toolchain stalls there after a few compiles. They use the stable profile.
function appleWebKit(): boolean {
  const agent = globalThis.navigator?.userAgent ?? "";
  return /AppleWebKit/.test(agent) && /Macintosh|iPhone|iPad/.test(agent)
    && !/Chrome|Chromium|CriOS|Edg|Firefox|FxiOS/.test(agent);
}

export function supportsCppExceptions(): boolean {
  if (appleWebKit()) return false;
  // (module (func (try_table))) uses standard Wasm EH, which legacy EH
  // engines reject even if they expose WebAssembly.Exception.
  return typeof WebAssembly === "object" && WebAssembly.validate(new Uint8Array([
    0, 97, 115, 109, 1, 0, 0, 0,
    1, 4, 1, 96, 0, 0,
    3, 2, 1, 0,
    10, 8, 1, 6, 0, 0x1f, 0x40, 0, 0x0b, 0x0b,
  ]));
}
