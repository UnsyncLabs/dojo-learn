// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import { browserLanguage, setMessages, t } from "../../web/dist/i18n.js";

const root = new URL("../../web/", import.meta.url);
const read = (path) => readFileSync(new URL(path, root), "utf8");
const es = JSON.parse(read("i18n/es.json"));
const en = JSON.parse(read("i18n/en.json"));
const sources = ["index.html", "src/app.ts", "src/chat.ts", "src/runner/frame.ts",
  "runner/runner.html", "src/runner/python.worker.ts", "src/runners/python.ts", "src/runners/rust.ts"];

test("ES and EN have the same keys, placeholders, and all static translation references", () => {
  assert.deepEqual(Object.keys(es).sort(), Object.keys(en).sort());
  const variables = (text) => [...text.matchAll(/\{(\w+)\}/g)].map((match) => match[1]).sort();
  for (const key of Object.keys(es)) assert.deepEqual(variables(es[key]), variables(en[key]), key);
  for (const file of sources) {
    for (const [, key] of read(file).matchAll(/(?:data-i18n(?:-[-a-z]+)?="|\bt\("|localizedError\(")([\w.]+)"/g)) {
      assert.ok(Object.hasOwn(en, key), `${file}: ${key}`);
    }
  }
  setMessages(en);
  assert.equal(t("runningCase", { number: 2, total: 3 }), "Running case 2 of 3…");
});

test("the HTML and app contain no hard-coded Spanish UI copy", () => {
  const html = read("index.html").replace(/<!--[\s\S]*?-->/g, "");
  const app = read("src/app.ts").replace(/^[ \t]*\/\/.*$/gm, "").replace(/\s\/\/.*$/gm, "");
  assert.doesNotMatch(html, />\s*(?!Dojo\b|(?:ES|EN|Python|Rust|Ctrl|Enter|Esc)\s*<)[a-záéíóú¿¡]+[^<]*</iu);
  assert.doesNotMatch(html + app, /(?:\b(?:Pulsa|Elige|Eligiendo|Ejecutando|Cargando|Creando|Todavía|Pendiente|Hecha|Revisar|Reiniciar|Pedir pista|Ir a practicar)\b|[¿¡])/u);
});


test("Spanish browser locales start in Spanish and other locales start in English", () => {
  for (const locale of ["es", "es-VE", "ES-MX"]) assert.equal(browserLanguage(locale), "es");
  for (const locale of ["en-US", "fr-FR", "", undefined]) assert.equal(browserLanguage(locale), "en");
});

test("subscription and PDF disclosures describe the data shared in both languages", () => {
  const labels = [
    [es, "Próximamente en Windows y macOS", "Necesita Bubblewrap", "Generar desde PDF",
      /código del reto y el tuyo.*entradas y salidas.*errores.*chat reciente.*fragmentos de tu PDF.*intereses.*Linux.*Bubblewrap/,
      /índice o fragmentos del libro.*perfil/],
    [en, "Coming soon on Windows and macOS", "Requires Bubblewrap", "Generate from a PDF",
      /challenge code and your code.*inputs and outputs.*errors.*recent chat.*excerpts from your PDF.*interests.*Linux.*Bubblewrap/,
      /table of contents or excerpts.*profile/],
  ];
  for (const [messages, linuxOnly, bwrapRequired, fromPdf, subscription, book] of labels) {
    setMessages(messages);
    assert.equal(t("ai_cli_linux_only"), linuxOnly);
    assert.equal(t("ai_cli_needs_bwrap"), bwrapRequired);
    assert.equal(t("fromPdf"), fromPdf);
    assert.match(t("aiSubscriptionDisclosure"), subscription);
    const disclosure = t("pdfProviderDisclosure", { provider: t("aiProvider.gemini_api") });
    assert.match(disclosure, /^Gemini API /);
    assert.match(disclosure, book);
  }
});
