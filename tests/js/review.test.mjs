// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

import assert from "node:assert/strict";
import test from "node:test";
import { formatWait } from "../../web/dist/review.js";

// The exact words come from the runtime's ICU data, so compare with it.
const unit = (value, name) => new Intl.NumberFormat("en", { style: "unit", unit: name, unitDisplay: "short" }).format(value);

test("review buttons show the wait in the largest fitting unit", () => {
  assert.equal(formatWait(10, "en"), unit(10, "minute"));
  assert.equal(formatWait(90, "en"), unit(2, "hour"));
  assert.equal(formatWait(1440 * 3, "en"), unit(3, "day"));
  assert.equal(formatWait(1440 * 14, "en"), unit(2, "week"));
  assert.equal(formatWait(43_200 * 5, "en"), unit(5, "month"));
  assert.equal(formatWait(525_600 * 2, "en"), unit(2, "year"));
  assert.equal(formatWait(0, "en"), unit(1, "minute"));
});
