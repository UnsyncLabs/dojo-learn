// SPDX-License-Identifier: MIT
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
import { test } from "node:test";
import assert from "node:assert/strict";
import { clampSize } from "../../web/dist/divisores.js";

test("divider sizes stay between the limits and round to whole pixels", () => {
  assert.equal(clampSize(500.6, 120, 800), 501);
  assert.equal(clampSize(50, 120, 800), 120);
  assert.equal(clampSize(900, 120, 800), 800);
});

test("a window smaller than the minimum keeps the minimum", () => {
  assert.equal(clampSize(300, 260, 100), 260);
});
