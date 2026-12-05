// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import { setMessages, t as message } from "../../web/dist/i18n.js";
import { wasmDiagnostic } from "../../web/dist/runner/wasm-frame.js";
import { wasmRequestTimeout } from "../../web/dist/runners/wasm-limits.js";

setMessages(JSON.parse(readFileSync(new URL("../../web/i18n/es.json", import.meta.url), "utf8")));
import { Runner as Python } from "../../web/dist/runners/python.js";
import { Runner as Rust } from "../../web/dist/runners/compiled.js";

test("the frame can report the first C++ compile and all valid case timeouts", () => {
  assert.ok(wasmRequestTimeout("cpp", 1) > 90_000 + 3_000);
  assert.ok(wasmRequestTimeout("cpp", 16) > 90_000 + 16 * 3_000);
  assert.equal(wasmRequestTimeout("cpp", 17), wasmRequestTimeout("cpp", 16));
});

test("unexpected Wasm errors retain their type, message and stack", () => {
  const error = new WebAssembly.RuntimeError("unreachable");
  assert.match(wasmDiagnostic(error), /^RuntimeError: unreachable\n/);
  assert.ok(wasmDiagnostic(error).includes(error.stack));
});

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
  assert.equal(frame.src, localhost + "/runner/runner.html#run");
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

test("Rust retries a busy probe and run silently, with three retries at most", async (t) => {
  const statuses = [];
  let probes = 0;
  let runs = 0;
  const originalSetTimeout = globalThis.setTimeout;
  t.mock.method(globalThis, "setTimeout", (callback, delay) => {
    assert.equal(delay, 250);
    return originalSetTimeout(callback, 0);
  });
  t.mock.method(globalThis, "fetch", async (url) => {
    if (url === "/api/estado") {
      const estado = ++probes < 4 ? "aviso" : "ok";
      return { ok: true, json: async () => ({ comprobaciones: { rust: { estado } } }) };
    }
    runs++;
    if (runs === 4) return {
      ok: true, json: async () => ({ casos: [{ salida: "42", error: null }] }),
    };
    return { ok: false, status: 429, json: async () => ({ codigo: "rust_busy", detail: "Busy" }) };
  });
  let ready;
  const loaded = new Promise((resolve) => { ready = resolve; });
  const runner = new Rust((text, status) => {
    statuses.push(text);
    if (status === "ok") ready();
  });
  t.after(() => runner.detener());
  await loaded;
  assert.equal(probes, 4);
  assert.deepEqual(statuses, [message("rustChecking"), message("rustReady")]);
  assert.equal((await runner.correr("fn main() {}", [])).salida, "42");
  assert.equal(runs, 4);
  assert.equal((await runner.correr("fn main() {}", [])).error, "Busy");
  assert.equal(runs, 8);
  assert.equal(statuses.length, 2);
});

for (const language of ["rust", "cpp", "java"]) {
  test(`${language} uses its own status and sends test cases in one request`, async (t) => {
    const requests = [];
    t.mock.method(globalThis, "fetch", async (url, options) => {
      if (url.split("?")[0] === `/api/${language}-wasm`) return {
        ok: true, json: async () => ({ estado: "native" }),
      };
      if (url === "/api/estado") return {
        ok: true, json: async () => ({ comprobaciones: { [language]: { estado: "ok" } } }),
      };
      requests.push(JSON.parse(options.body));
      return { ok: true, json: async () => ({
        compilacion: { error: "Compilation failed", stderr: "compiler diagnostic" },
      }) };
    });
    const { crearRunner } = await import("../../web/dist/runners/index.js");
    let ready;
    const loaded = new Promise((resolve) => { ready = resolve; });
    const runner = await crearRunner(language, (_text, state) => {
      if (state === "ok") ready();
    }, () => undefined, false);
    t.after(() => runner.detener());
    await loaded;
    assert.equal(runner.listo, true);
    const casos = [{ entrada: [] }, { entrada: ["1"] }];
    const results = await runner.correrCasos("source", casos);
    assert.deepEqual(requests, [{ lenguaje: language, codigo: "source", casos }]);
    assert.deepEqual(results.map((result) => result.stderr), Array(2).fill("compiler diagnostic"));
  });
}


for (const language of ["rust", "cpp", "java"]) {
  test(`${language} requests a download only after the learner gives permission`, async (t) => {
    const { Runner } = await import(`../../web/dist/runners/${language}.js`);
    const requests = [];
    t.mock.method(globalThis, "fetch", async (url, options) => {
      requests.push([url, options.method]);
      return options.method === "POST" ? { ok: false } : {
        ok: true, json: async () => ({ estado: "downloadable", assets: "/runner/example/" }),
      };
    });
    let consent = false;
    let prompts = 0;
    const previousWindow = globalThis.window;
    globalThis.window = { confirm: () => { prompts++; return consent; } };
    t.after(() => { globalThis.window = previousWindow; });
    for (const [retry, expected] of [[false, "downloadable"], [true, "downloadable"], [true, "mal"]]) {
      if (expected === "mal") consent = true;
      const runner = await new Promise((resolve) => {
        const current = new Runner((_text, state) => {
          if (state) resolve({ current, state });
        }, () => "es", retry);
      });
      assert.equal(runner.state, expected);
      runner.current.detener();
    }
    assert.equal(prompts, 2);
    assert.deepEqual(requests.map(([, method]) => method), [undefined, undefined, undefined, "POST"]);
  });
}
