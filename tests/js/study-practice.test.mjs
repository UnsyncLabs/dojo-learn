// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

import assert from "node:assert/strict";
import test from "node:test";
import { checkNumber, niceTicks, parseNumber } from "../../web/dist/study-practice.js";

test("study answers read decimal points, a lone comma and scientific notation", () => {
  assert.equal(parseNumber(" 1.5 "), 1.5);
  assert.equal(parseNumber("1,5"), 1.5);
  assert.equal(parseNumber("-3e8"), -3e8);
  assert.equal(parseNumber(".25"), 0.25);
  for (const bad of ["", "1,000.5", "abc", "1.2.3", "5 m/s", "Infinity"]) assert.equal(parseNumber(bad), null, bad);
});

test("numeric study answers pass within the tolerance in percent", () => {
  const item = { respuesta: 9.8, tolerancia: 2 };
  assert.equal(checkNumber(item, "9.8"), true);
  assert.equal(checkNumber(item, "9.99"), true);
  assert.equal(checkNumber(item, "10.1"), false);
  assert.equal(checkNumber(item, "mucho"), null);
  assert.equal(checkNumber({ respuesta: 0, tolerancia: 2 }, "0"), true);
  assert.equal(checkNumber({ respuesta: 0, tolerancia: 2 }, "0.01"), false);
});

test("chart ticks are round and cover the data", () => {
  assert.deepEqual(niceTicks(0, 9.8), [0, 2, 4, 6, 8, 10]);
  assert.deepEqual(niceTicks(-3, 3), [-4, -2, 0, 2, 4]);
  assert.deepEqual(niceTicks(0.1, 0.35), [0.1, 0.15, 0.2, 0.25, 0.3, 0.35]);
  assert.deepEqual(niceTicks(5, 5), [4.4, 4.6, 4.8, 5, 5.2, 5.4, 5.6]);
  // Ranges too narrow for their magnitude, or not finite, give no axis instead of looping.
  assert.deepEqual(niceTicks(1e17, 1e17 + 16), []);
  assert.deepEqual(niceTicks(0, Infinity), []);
});
