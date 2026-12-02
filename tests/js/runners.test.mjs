// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex

import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import { setMessages, t as message } from "../../web/i18n.mjs";

setMessages(JSON.parse(readFileSync(new URL("../../web/i18n/es.json", import.meta.url), "utf8")));
import { Runner as Python } from "../../web/runners/python.mjs";
import { Runner as Rust } from "../../web/runners/rust.mjs";

test("Python only accepts messages from the runner iframe and rejects a load error", async (t) => {
  const events = new EventTarget();
  const frames = [];
  const app = "http://127.0.0.1:8810";
  const localhost = "http://localhost:8810";
  t.mock.method(globalThis, "setTimeout", () => 0);
  t.mock.method(globalThis, "clearTimeout", () => {});
  const saved = new Map();
  for (const [key, value] of Object.entries({
    location: { href: app + "/" },
    addEventListener: events.addEventListener.bind(events),
    removeEventListener: events.removeEventListener.bind(events),
    document: {
      createElement: () => ({
        contentWindow: {}, setAttribute(name, value) { this[name] = value; }, remove() {},
      }),
      body: { append: (frame) => frames.push(frame) },
    },
  })) {
    saved.set(key, Object.getOwnPropertyDescriptor(globalThis, key));
    Object.defineProperty(globalThis, key, { configurable: true, value });
  }
  t.after(() => {
    for (const [key, descriptor] of saved) {
      if (descriptor) Object.defineProperty(globalThis, key, descriptor);
      else delete globalThis[key];
    }
  });
  const status = [];
  const runner = new Python((message) => status.push(message));
  t.after(() => runner.detener());
  const [frame] = frames;
  assert.equal(frame.src.href, localhost + "/runner/runner.html#run");
  assert.equal(frame.sandbox, "allow-scripts allow-same-origin");

  const dispatch = (origin, source, data) => {
    events.dispatchEvent(Object.assign(new Event("message"), { origin, source, data }));
  };
  dispatch(app, frame.contentWindow, { tipo: "listo" });
  dispatch(localhost, {}, { tipo: "listo" });
  assert.equal(runner.listo, false);

  const pending = runner.correr("print(1)", []);
  dispatch(localhost, frame.contentWindow, { tipo: "fallo_carga", mensaje: "worker no disponible" });
  await assert.rejects(runner.promesaListo, /worker no disponible/);
  await assert.rejects(pending, /worker no disponible/);
  assert.match(status.at(-1), /worker no disponible/);
});

test("Rust submits all cases together and preserves compiler diagnostics", async (t) => {
  const requests = [];
  t.mock.method(globalThis, "fetch", async (url, options) => {
    if (url === "/api/estado") return {
      ok: true, json: async () => ({ comprobaciones: { rust: { estado: "ok" } } }),
    };
    requests.push(JSON.parse(options.body));
    return { ok: true, json: async () => ({
      compilacion: { error: "El proceso terminó con código 1.", stderr: "error: mismatched types" },
    }) };
  });
  const runner = new Rust(() => {});
  t.after(() => runner.detener());
  const casos = [{ entrada: [] }, { entrada: ["4"] }];
  const result = await runner.correrCasos("fn main() {}", casos);
  assert.deepEqual(requests, [{ lenguaje: "rust", codigo: "fn main() {}", casos }]);
  assert.deepEqual(result.map((entry) => entry.stderr), Array(2).fill("error: mismatched types"));
});

test("Rust reports missing rustc and keeps Run unavailable until startup succeeds", async (t) => {
  const requests = [];
  t.mock.method(globalThis, "fetch", async (url) => {
    requests.push(url);
    return {
      ok: true,
      json: async () => ({ comprobaciones: { rust: { estado: "falta", rustc_instalado: false } } }),
    };
  });
  let notify;
  const failure = new Promise((resolve) => { notify = resolve; });
  const runner = new Rust((message, status) => {
    if (status === "mal") notify(message);
  }, () => "es", true);
  t.after(() => runner.detener());
  assert.equal(runner.listo, false);
  assert.equal(await failure, message("rustCompilerMissing"));
  assert.deepEqual(requests, ["/api/estado?reintentar=true&lang=es"]);
  assert.equal(runner.listo, false);
});


test("Rust explains a missing sandbox even when rustc is also missing", async (t) => {
  t.mock.method(globalThis, "fetch", async () => ({
    ok: true,
    json: async () => ({ comprobaciones: {
      rust: { estado: "falta", codigo: "rust_no_sandbox", rustc_instalado: false },
    } }),
  }));
  const runner = await new Promise((resolve) => {
    const current = new Rust((text, status) => {
      if (status === "mal") resolve({ current, text });
    });
  });
  t.after(() => runner.current.detener());
  assert.equal(runner.text, message("rustNoSandbox"));
  assert.equal(runner.current.listo, false);
});
