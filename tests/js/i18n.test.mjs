// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

import { browserLanguage, deskInputLabel, setMessages, t } from "../../web/dist/i18n.js";

const root = new URL("../../web/", import.meta.url);
const read = (path) => readFileSync(new URL(path, root), "utf8");
const es = JSON.parse(read("i18n/es.json"));
const en = JSON.parse(read("i18n/en.json"));
const sources = ["index.html", "src/app.ts", "src/chat.ts", "src/consola.ts", "src/runner/frame.ts",
  "runner/runner.html", "src/runner/python.worker.ts", "src/runners/python.ts", "src/runners/rust.ts",
  "src/runners/wasm.ts", "src/runners/frame.ts"];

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

test("a singular form replaces the plural when count is 1", () => {
  setMessages(en);
  assert.equal(t("mistakesCount", { count: 1 }), "1 card with misses.");
  assert.equal(t("mistakesCount", { count: 2 }), "2 cards with misses.");
  assert.equal(t("topicFailures", { topic: "loops", count: "1" }), "loops (1 failed attempt)");
  // Keys without a singular form keep the plural text.
  assert.equal(t("examSize", { count: 1 }), "1 questions");
  for (const key of Object.keys(en).filter((key) => key.endsWith("_one"))) {
    assert.ok(Object.hasOwn(en, key.slice(0, -4)), key);
  }
});

test("the HTML and app contain no hard-coded Spanish UI copy", () => {
  const html = read("index.html").replace(/<!--[\s\S]*?-->/g, "");
  const app = read("src/app.ts").replace(/^[ \t]*\/\/.*$/gm, "").replace(/\s\/\/.*$/gm, "");
  assert.doesNotMatch(html, />\s*(?!Dojo\b|(?:ES|EN|Español|English|Python|Rust|C\+\+|Java|Ctrl|Enter|Esc)\s*<)[a-záéíóú¿¡]+[^<]*</iu);
  assert.doesNotMatch(html + app, /(?:\b(?:Pulsa|Elige|Eligiendo|Ejecutando|Cargando|Creando|Todavía|Pendiente|Hecha|Revisar|Reiniciar|Pedir pista|Ir a practicar)\b|[¿¡])/u);
});


test("Spanish browser locales start in Spanish and other locales start in English", () => {
  for (const locale of ["es", "es-VE", "ES-MX"]) assert.equal(browserLanguage(locale), "es");
  for (const locale of ["en-US", "fr-FR", "", undefined]) assert.equal(browserLanguage(locale), "en");
});

test("the desk explains input() for Python and standard input for compiled languages", () => {
  for (const [messages, stdinLabel] of [[es, "entrada estándar"], [en, "standard input"]]) {
    setMessages(messages);
    assert.match(t(deskInputLabel("python")), /input\(\)/);
    for (const language of ["cpp", "java", "rust"]) {
      const label = t(deskInputLabel(language));
      assert.ok(label.includes(stdinLabel));
      assert.doesNotMatch(label, /input\(\)/);
    }
    assert.match(t("deskInputHint"), /21.*Ana/);
  }
});

test("subscription and PDF disclosures describe the data shared in both languages", () => {
  const labels = [
    [es, "Próximamente en macOS", "Necesita Bubblewrap", /Windows.*AppContainer/, "Desde un libro",
      /código del reto y el tuyo.*entradas y salidas.*errores.*chat reciente.*fragmentos de tu libro.*intereses.*Bubblewrap.*Linux.*AppContainer.*Windows/,
      /índice o fragmentos del libro.*perfil/],
    [en, "Coming soon on macOS", "Requires Bubblewrap", /Windows.*AppContainer/, "From a book",
      /challenge code and your code.*inputs and outputs.*errors.*recent chat.*excerpts from your book.*interests.*Bubblewrap.*Linux.*AppContainer.*Windows/,
      /table of contents or excerpts.*profile/],
  ];
  for (const [messages, macOSPending, bwrapRequired, appContainerRequired, fromBook, subscription, book] of labels) {
    setMessages(messages);
    assert.equal(t("ai_cli_macos_pending"), macOSPending);
    assert.equal(t("ai_cli_needs_bwrap"), bwrapRequired);
    assert.match(t("ai_cli_needs_appcontainer"), appContainerRequired);
    assert.equal(t("fromBook"), fromBook);
    assert.match(t("aiSubscriptionDisclosure"), subscription);
    const providers = `${t("aiProvider.gemini_api")} → ${t("aiProvider.claude_cli")}`;
    const disclosure = t("pdfProviderDisclosure", { providers });
    assert.ok(disclosure.includes(providers));
    assert.ok(t("bookExercisesDisclosure", { providers }).includes(providers));
    assert.match(disclosure, book);
  }
});
