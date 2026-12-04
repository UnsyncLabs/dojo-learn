// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
// Mismos casos que tests/test_retos.py: la regla de comparación es igual en JS y Python.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { normalizar, comparar } from "../../web/dist/comparar.js";
import { aHtml } from "../../web/dist/markdown.js";

test("normalize stdout with the same vectors as the validator and Rust runner", () => {
  const vectors = JSON.parse(readFileSync(new URL("../fixtures/stdout.json", import.meta.url), "utf8"));
  for (const entry of vectors) assert.deepEqual(normalizar(entry.input), entry.lines, JSON.stringify(entry.input));
});

test("espacios al inicio sí cuentan", () => {
  assert.equal(comparar(" a", "a").primeraDiferente, 1);
});

test("primera diferencia", () => {
  assert.equal(comparar("a\nb\n", "a\nb").iguales, true);
  assert.equal(comparar("a\nX\nc", "a\nb\nc").primeraDiferente, 2);
  assert.equal(comparar("a", "a\nb").primeraDiferente, 2);
  assert.equal(comparar("a\nb\nc", "a\nb").primeraDiferente, 3);
});

test("markdown escapa HTML", () => {
  const html = aHtml('## <script>x</script>\n<img onerror="x()">\n```python run\nprint("<img>")\n```',
    { runnable: "python" });
  assert.doesNotMatch(html, /<(?:script|img)\b/);
  assert.match(html, /<h2>&lt;script&gt;x&lt;\/script&gt;<\/h2>/);
  assert.match(html, /<pre data-run-example><code>print\("&lt;img&gt;"\)/);
  assert.doesNotMatch(aHtml("```rust run\nfn main() {}\n```", { runnable: "python" }), /data-run-example/);
});

test("markdown: lista numerada con sublista", () => {
  const html = aHtml("1. uno\n   - a\n   - b\n2. dos");
  assert.equal(html, "<ol><li>uno<ul><li>a</li><li>b</li></ul></li><li>dos</li></ol>");
});

test("markdown: cursiva sin romper multiplicaciones", async () => {
  const { enLinea } = await import("../../web/dist/markdown.js");
  assert.equal(enLinea("se corta *antes* de"), "se corta <em>antes</em> de");
  assert.equal(enLinea("3 * numero + 1"), "3 * numero + 1");
});

test("the lesson author header comment is not rendered", () => {
  const html = aHtml("<!-- Copyright X\nEscrito con Codex\nSPDX-License-Identifier: MIT -->\n\n# Title\n");
  assert.equal(html, "<h1>Title</h1>");
});

test("C++ and Java runnable fences match their lesson language", () => {
  for (const language of ["cpp", "java"]) {
    const markdown = "```" + language + " run\ncode\n```";
    assert.match(aHtml(markdown, { runnable: language }), /data-run-example/);
    assert.doesNotMatch(aHtml(markdown, { runnable: "rust" }), /data-run-example/);
  }
});
