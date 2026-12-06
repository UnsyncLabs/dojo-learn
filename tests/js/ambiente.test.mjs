// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import assert from "node:assert/strict";
import test from "node:test";

import { ambient } from "../../web/dist/ambiente.js";

const key = "dojo:ambient-quality";

function scene(t) {
  let time = 0;
  let cost = 0;
  let frameId = 0;
  const callbacks = new Map();
  const cache = new Map();
  const parentElement = { clientWidth: 1200, clientHeight: 800, addEventListener() {} };
  const gradient = { addColorStop() {} };
  const context = {
    clearRect() { time += cost; },
    createLinearGradient: () => gradient,
    createRadialGradient: () => gradient,
    setTransform() {},
    fillRect() {},
    drawImage() {},
    beginPath() {},
    ellipse() {},
    fill() {},
  };
  const document = new EventTarget();
  document.hidden = false;
  document.createElement = () => ({ getContext: () => context, setAttribute() {} });
  const browser = new EventTarget();
  const globals = {
    document,
    window: browser,
    screen: { width: 1920, height: 1080 },
    innerWidth: 1200,
    innerHeight: 800,
    devicePixelRatio: 1,
    performance: { now: () => time },
    localStorage: { getItem: (key) => cache.get(key), setItem: (key, value) => cache.set(key, value) },
    ResizeObserver: class { observe() {} },
    requestAnimationFrame(callback) {
      callbacks.set(++frameId, callback);
      return frameId;
    },
    cancelAnimationFrame(id) { callbacks.delete(id); },
  };
  for (const [name, value] of Object.entries(globals)) {
    const original = Object.getOwnPropertyDescriptor(globalThis, name);
    Object.defineProperty(globalThis, name, { configurable: true, writable: true, value });
    t.after(() => {
      if (original) Object.defineProperty(globalThis, name, original);
      else delete globalThis[name];
    });
  }

  return {
    cache,
    mount() {
      let stopped = false;
      const canvas = { dataset: {}, parentElement, getContext: () => context, after() {} };
      const render = ambient(canvas, () => { stopped = true; });
      return { canvas, render, stopped: () => stopped };
    },
    run(duration, drawCost, refresh = 1000 / 60) {
      cost = drawCost;
      const start = time;
      for (let elapsed = refresh; elapsed <= duration; elapsed += refresh) {
        time = start + elapsed;
        const queued = [...callbacks.values()];
        callbacks.clear();
        for (const callback of queued) callback(time);
      }
    },
  };
}

test("a slow draw lowers quality, remeasures, then saves the level for the next load", (t) => {
  const clock = scene(t);
  const first = clock.mount();
  first.render(true, false);
  clock.run(3200, 12);
  assert.equal(first.canvas.dataset.level, "1");
  assert.equal(clock.cache.has(key), false);
  clock.run(3200, 2);
  assert.equal(JSON.parse(clock.cache.get(key)).level, 1);
  first.render(false, false);

  const again = clock.mount();
  again.render(true, false);
  clock.run(4000, 12);
  assert.equal(again.canvas.dataset.level, "1");
  innerWidth += 100;
  window.dispatchEvent(new Event("resize"));
  clock.run(3200, 12);
  assert.equal(again.canvas.dataset.level, "2");
  clock.run(3200, 2);
  assert.equal(JSON.parse(clock.cache.get(key)).level, 2);
});

test("fast draws stay at full quality and stale cache entries are ignored", (t) => {
  const clock = scene(t);
  clock.cache.set(key, JSON.stringify({ size: "1920x1080x1200x800x1", level: 3, expires: Date.now() - 1 }));
  const effect = clock.mount();
  effect.render(true, false);
  assert.equal(effect.canvas.dataset.level, "0");
  clock.run(3200, 2);
  assert.equal(JSON.parse(clock.cache.get(key)).level, 0);
});

test("poor frame cadence can stop the effect and full mode obeys the on/off control", (t) => {
  const clock = scene(t);
  const effect = clock.mount();
  effect.render(true, false);
  clock.run(3300, 1, 125);
  assert.equal(effect.canvas.dataset.level, "1");
  clock.run(3300, 1, 125);
  assert.equal(effect.canvas.dataset.level, "2");
  clock.run(3300, 1, 125);
  assert.equal(effect.stopped(), true);
  assert.equal(effect.canvas.hidden, true);
  assert.equal(JSON.parse(clock.cache.get(key)).level, 3);
  effect.render(true, true);
  assert.equal(effect.canvas.dataset.level, "0");
  assert.equal(effect.canvas.hidden, false);
  effect.render(false, true);
  assert.equal(effect.canvas.hidden, true);
  effect.render(true, false);
  assert.equal(effect.canvas.dataset.level, "3");
  assert.equal(effect.canvas.hidden, true);

  function resizeBy(pixels) {
    innerWidth += pixels;
    window.dispatchEvent(new Event("resize"));
  }
  resizeBy(20);
  assert.equal(effect.canvas.hidden, true);
  effect.render(false, false);
  resizeBy(200);
  assert.equal(effect.canvas.hidden, true);
  effect.render(true, false);
  assert.equal(effect.canvas.dataset.level, "0");
  assert.equal(effect.canvas.hidden, false);
  clock.run(3200, 2);
  assert.equal(JSON.parse(clock.cache.get(key)).level, 0);
});
