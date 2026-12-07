// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// WebKit bug 326046: ReadableStreamDefaultReader.releaseLock() keeps the
// reader's lock while it runs JavaScript. If a garbage collection starts
// there, the collector waits for that same lock and the thread hangs for
// good, with no CPU use and no timers. In Safari this froze C++ compiles
// right after clang was inflated, mostly on the first compiles of a session.
//
// The workers only release a reader once they are done with its stream, so
// skipping the release changes nothing for them: the reader and its stream
// are dropped together. Other browsers get the same behaviour, which keeps
// every engine on the same path. The PDF worker cannot import this module:
// its strict CSP only allows scripts from the PDF reader folder.
export function skipReaderRelease(scope: typeof globalThis = globalThis) {
  const prototype = scope.ReadableStreamDefaultReader?.prototype;
  if (!prototype) return;
  Object.defineProperty(prototype, "releaseLock", {
    value: function releaseLock() {},
    configurable: true,
    writable: true,
  });
}
