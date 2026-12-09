// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

import assert from "node:assert/strict";
import test from "node:test";
import { aHtml, enLinea } from "../../web/dist/markdown.js";

test("formulas render only when asked, and code and prices stay text", (context) => {
  const calls = [];
  globalThis.katex = { renderToString: (tex, options) => {
    calls.push([tex, options.displayMode, options.trust]);
    return `<span class="katex">${tex.replace(/</g, "&lt;")}</span>`;
  } };
  context.after(() => { delete globalThis.katex; });
  assert.equal(enLinea("v = $d/t$ y **$a$ fuerte**"), "v = $d/t$ y <strong>$a$ fuerte</strong>");
  assert.equal(enLinea("v = $d/t$ y **$a$ fuerte**", { math: true }),
    'v = <span class="katex">d/t</span> y <strong><span class="katex">a</span> fuerte</strong>');
  assert.deepEqual(calls, [["d/t", false, false], ["a", false, false]]);
  assert.equal(enLinea("cuesta $5 y $10, `echo $HOME$`", { math: true }), "cuesta $5 y $10, <code>echo $HOME$</code>");
  assert.equal(aHtml("Energía:\n\n$$E = m c^2$$", { math: true }), '<p>Energía:</p><p><span class="katex">E = m c^2</span></p>');
  assert.equal(calls.at(-1)[1], true);
  assert.equal(enLinea("$a<b$ \u00000\u0000", { math: true }), '<span class="katex">a&lt;b</span> 0');
});

test("without KaTeX a formula shows its escaped source as code", () => {
  assert.equal(enLinea("$x<1$", { math: true }), "<code>x&lt;1</code>");
});
