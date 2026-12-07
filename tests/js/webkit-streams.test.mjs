// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

import assert from "node:assert/strict";
import test from "node:test";

import { skipReaderRelease } from "../../web/dist/runner/webkit-streams.js";

test("readers are dropped without releaseLock, so WebKit cannot hang in it", async () => {
  const original = ReadableStreamDefaultReader.prototype.releaseLock;
  try {
    skipReaderRelease();
    const stream = new ReadableStream({ start(controller) { controller.enqueue("a"); controller.close(); } });
    const reader = stream.getReader();
    assert.deepEqual(await reader.read(), { done: false, value: "a" });
    assert.deepEqual(await reader.read(), { done: true, value: undefined });
    assert.equal(reader.releaseLock(), undefined);
    assert.equal(stream.locked, true);
    skipReaderRelease({});
  } finally {
    ReadableStreamDefaultReader.prototype.releaseLock = original;
  }
});
