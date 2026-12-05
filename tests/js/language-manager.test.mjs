// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { setMessages } from "../../web/dist/i18n.js";
import { downloadAction, downloadEndpoint, LanguageManager } from "../../web/dist/language-manager.js";

const python = {
  id: "python", nombre: "Python", disponible: false, estado: "downloadable",
  download_bytes: 15_200_531,
};

function element(tag = "div") {
  return {
    tag, children: [], textContent: "",
    setAttribute() {},
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children = children; },
  };
}

test("download endpoints preserve the browser's C++ profile and include Rust", () => {
  assert.equal(downloadEndpoint("python", true), "/api/python-wasm");
  assert.equal(downloadEndpoint("cpp", false), "/api/cpp-wasm");
  assert.equal(downloadEndpoint("cpp", true), "/api/cpp-wasm?exnref=true");
  assert.equal(downloadEndpoint("java", true), "/api/java-wasm");
  assert.equal(downloadEndpoint("rust", false), "/api/rust-wasm");
  assert.equal(downloadEndpoint("pdf", true), "/api/pdf-reader");
  assert.equal(downloadAction({ ...python, id: "rust" }), true);
  assert.equal(downloadAction({ ...python, id: "rust", download_bytes: undefined }), false);
  assert.equal(downloadAction({ ...python, estado: "available" }), false);
});

test("welcome download shows size, waits for consent, and can retry after an offline failure", async (t) => {
  const calls = [];
  let approve = false;
  let fail = true;
  let language = python;
  const settings = element();
  t.after(() => {
    delete globalThis.document;
    delete globalThis.window;
  });
  globalThis.document = { createElement: element, documentElement: { lang: "en" } };
  globalThis.window = { confirm: () => approve };
  setMessages(JSON.parse(readFileSync(new URL("../../web/i18n/en.json", import.meta.url))));
  const manager = new LanguageManager(async (path, options) => {
    if (!options) return [language];
    calls.push([path, options.metodo]);
    if (fail) throw new Error("offline");
    language = { ...python, disponible: true, estado: "available", cached_bytes: python.download_bytes };
  }, settings, {}, () => {});

  await manager.refresh();
  function welcome() {
    const row = element();
    manager.renderWelcome("python", row);
    return row.children;
  }

  assert.equal(welcome()[0].textContent, "Download (15.2 MB)");
  welcome()[0].onclick();
  assert.deepEqual(calls, []);
  approve = true;
  welcome()[0].onclick();
  assert.equal(welcome().find((item) => item.tag === "progress")?.tag, "progress");
  await new Promise(setImmediate);
  assert.match(welcome()[0].textContent, /Check your internet connection/);
  fail = false;
  welcome().at(-1).onclick();
  await new Promise(setImmediate);
  assert.deepEqual(calls, [["/api/python-wasm", "POST"], ["/api/python-wasm", "POST"]]);
  assert.deepEqual(welcome(), []);
  const [status, actions] = settings.children[0].children[1].children;
  assert.equal(status.textContent, "15.2 MB cached");
  assert.equal(actions.children[0].textContent, "Remove");
});

test("the download dialog uses PDF reader copy and reports Rust disk usage in both languages", async (t) => {
  globalThis.document = { createElement: element, documentElement: { lang: "en" } };
  t.after(() => { delete globalThis.document; });
  const dialog = new EventTarget();
  const fields = new Map();
  dialog.querySelector = (selector) => {
    if (!fields.has(selector)) fields.set(selector, { dataset: {} });
    return fields.get(selector);
  };
  dialog.showModal = () => { dialog.open = true; };

  const manager = new LanguageManager(async () => [
    python, { ...python, id: "pdf", nombre: "PDF" },
    { ...python, id: "rust", nombre: "Rust", download_bytes: 102_235_244, installed_bytes: 470_000_000 },
  ], element(), dialog, () => {});

  for (const locale of ["en", "es"]) {
    const messages = JSON.parse(readFileSync(new URL(`../../web/i18n/${locale}.json`, import.meta.url)));
    setMessages(messages);
    for (const [id, key] of [["pdf", "pdfDownloadBody"], ["python", "languageRouteBody"], ["rust", "languageRouteBody"]]) {
      const result = manager.offer(id);
      await new Promise(setImmediate);
      assert.ok(dialog.open);
      const disk = id === "rust" ? " " + messages.languageDiskUsage.replace("{size}", "470") : "";
      assert.equal(fields.get("[data-download-body]").textContent, messages[key] + disk);
      if (id === "rust") assert.match(fields.get("[data-download]").textContent, /102\.2 MB/);
      dialog.open = false;
      dialog.dispatchEvent(new Event("close"));
      assert.equal(await result, false);
    }
  }
});
