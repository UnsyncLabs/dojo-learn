// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import test from "node:test";
import { compilerAssetFetch, CompilerAssetStalled } from "../../web/dist/runner/compiler-asset-fetch.js";
import { compilerAssetCache, proxyCompilerAssets, serveCompilerAssets } from "../../web/dist/runner/compiler-asset-proxy.js";

const base = new URL("https://runner.example/runner/cpp-wasm/0.3.0/assets/");
const clang = new URL("bin/clang.wasm.gz", base);
const sysroot = new URL("bin/sysroot.tar.gz", base);
const manifest = new URL("runtime-manifest.v1.json", base);
const bytes = new TextEncoder().encode("asset bytes");

test("matching requests wait for the entire preceding body and other fetches bypass the queue", async () => {
  const started = [];
  let body;
  const fetch = compilerAssetFetch(async (input) => {
    const url = input instanceof Request ? input.url : String(input);
    started.push(url);
    if (url !== clang.href) return new Response("other");
    return new Response(new ReadableStream({
      start(controller) {
        body = controller;
        controller.enqueue(bytes);
      },
    }), { status: 206, headers: { "Content-Type": "application/wasm" } });
  }, base, Date.now() + 10_000);

  const first = fetch(new Request(clang));
  const second = fetch(sysroot);
  await new Promise((resolve) => setImmediate(resolve));
  assert.deepEqual(started, [clang.href]);
  const other = new URL("/unrelated.wasm", base);
  await fetch(other);
  body.close();

  const response = await first;
  assert.equal(response.status, 206);
  assert.equal(response.headers.get("Content-Type"), "application/wasm");
  assert.deepEqual(await response.bytes(), bytes);
  assert.equal(await (await second).text(), "other");
  assert.deepEqual(started, [clang.href, other.href, sysroot.href]);
});

test("a stalled response body is aborted and retried from the start", { timeout: 2_000 }, async () => {
  const signals = [];
  let canceled = 0;
  const fetch = compilerAssetFetch(async (_url, { signal }) => {
    signals.push(signal);
    if (signals.length === 2) return new Response(bytes);
    return new Response(new ReadableStream({
      start: (controller) => controller.enqueue(Uint8Array.of(0)),
      cancel: () => { canceled++; },
    }));
  }, base, Date.now() + 1_500, 25);

  assert.deepEqual(await (await fetch(clang)).bytes(), bytes);
  assert.deepEqual(signals.map((signal) => signal.aborted), [true, false]);
  assert.equal(canceled, 1);
});

test("the inactivity timer restarts when more bytes arrive", async (t) => {
  t.mock.timers.enable({ apis: ["setTimeout"] });
  let body;
  let requests = 0;
  const fetch = compilerAssetFetch(async () => {
    requests++;
    return new Response(new ReadableStream({ start: (controller) => { body = controller; } }));
  }, base, Date.now() + 10_000, 100);

  const response = fetch(clang);
  await new Promise((resolve) => setImmediate(resolve));
  for (const byte of [1, 2, 3]) {
    t.mock.timers.tick(60);
    body.enqueue(Uint8Array.of(byte));
    await new Promise((resolve) => setImmediate(resolve));
  }
  body.close();
  assert.deepEqual(await (await response).bytes(), Uint8Array.of(1, 2, 3));
  assert.equal(requests, 1);
});

test("three stalled attempts reject and release the queue", { timeout: 2_000 }, async () => {
  const signals = [];
  const fetch = compilerAssetFetch(async (url, { signal }) => {
    if (url === sysroot) return new Response(bytes);
    signals.push(signal);
    return new Response(new ReadableStream());
  }, base, Date.now() + 1_500, 25);

  const stalled = fetch(clang);
  const next = fetch(sysroot);
  await assert.rejects(stalled, CompilerAssetStalled);
  assert.deepEqual(signals.map((signal) => signal.aborted), [true, true, true]);
  assert.deepEqual(await (await next).bytes(), bytes);
});

test("stalls stop at the compile deadline even if fetch never settles", { timeout: 2_000 }, async () => {
  const signals = [];
  const fetch = compilerAssetFetch((_url, { signal }) => {
    signals.push(signal);
    return new Promise(() => {});
  }, base, Date.now() + 50, 1_000);
  await assert.rejects(fetch(clang), CompilerAssetStalled);
  assert.deepEqual(signals.map((signal) => signal.aborted), [true]);
});

test("the C++ worker reports the localized key when a runtime asset stalls", { timeout: 3_000 }, async () => {
  const runtimeManifest = await readFile(new URL(
    "../../node_modules/@live-codes/clang-wasm/assets/runtime-manifest.v1.json", import.meta.url,
  ));
  const originalFetch = globalThis.fetch;
  const compileStreaming = WebAssembly.compileStreaming;
  try {
    globalThis.self = globalThis;
    globalThis.location = base;
    // The worker must not fetch compiler assets itself; the iframe side does.
    globalThis.fetch = async () => { throw new Error("worker fetched directly"); };
    const iframeFetch = async (input) => String(input) === manifest.href
      ? new Response(runtimeManifest) : new Response(new ReadableStream());
    const channel = new MessageChannel();
    const assetDeadline = Date.now() + 50;
    serveCompilerAssets(channel.port1, new URL("/runner/cpp-wasm/", base), assetDeadline, compilerAssetCache(), iframeFetch);
    let message;
    globalThis.postMessage = (value) => { message = value; };
    await import("../../web/dist/runner/cpp.compile.worker.js");
    await globalThis.onmessage({ data: { codigo: "", assets: base.href, assetDeadline, assetPort: channel.port2 } });
    channel.port1.close();
    assert.equal(message?.error, "cppWasmAssetStalled");
    for (const [locale, text] of [
      ["en", "The C++ compiler download stalled. Try again."],
      ["es", "La descarga del compilador de C++ se quedó parada; vuelve a intentarlo."],
    ]) {
      const catalog = JSON.parse(await readFile(new URL(`../../web/i18n/${locale}.json`, import.meta.url), "utf8"));
      assert.equal(catalog[message.error], text);
    }
  } finally {
    globalThis.fetch = originalFetch;
    WebAssembly.compileStreaming = compileStreaming;
    delete globalThis.self;
    delete globalThis.location;
    delete globalThis.postMessage;
    delete globalThis.onmessage;
  }
});

test("a local HTTP server that stops sending bytes is retried", { timeout: 5_000 }, async (t) => {
  let requests = 0;
  const server = createServer((_request, response) => {
    response.writeHead(200, { "Content-Type": "application/wasm" });
    if (++requests === 1) response.write("partial body");
    else response.end(bytes);
  });
  try {
    await new Promise((resolve, reject) => {
      server.once("error", reject);
      server.listen(0, "localhost", resolve);
    });
  } catch (error) {
    if (error.code !== "EPERM" && error.code !== "EACCES") throw error;
    return t.skip("requires a loopback listener");
  }
  try {
    const base = new URL(`http://localhost:${server.address().port}/`);
    const watched = compilerAssetFetch(fetch, base, Date.now() + 4_000, 500);
    const response = await watched(new URL("clang.wasm", base));
    assert.equal(requests, 2);
    assert.equal(response.url, new URL("clang.wasm", base).href);
    assert.deepEqual(await response.bytes(), bytes);
  } finally {
    server.closeAllConnections();
    await new Promise((resolve) => server.close(resolve));
  }
});

test("the iframe serves compiler assets to the worker and keeps only finished downloads", async () => {
  const originalLocation = globalThis.location;
  globalThis.location = base;
  const channel = new MessageChannel();
  const root = new URL("/runner/cpp-wasm/", base);
  const requested = [];
  const cache = compilerAssetCache();
  try {
    serveCompilerAssets(channel.port1, root, Date.now() + 4_000, cache, async (input) => {
      requested.push(String(input));
      return String(input) === clang.href ? new Response(bytes) : new Response("missing", { status: 404 });
    });
    const { fetch: workerFetch, getModule } = proxyCompilerAssets(channel.port2, root, async () => { throw new Error("direct fetch"); });

    for (let i = 0; i < 2; i++) {
      const response = await workerFetch(clang.href);
      assert.equal(response.status, 200);
      assert.equal(response.url, clang.href);
      assert.deepEqual(new Uint8Array(await response.arrayBuffer()), bytes);
    }
    assert.equal((await workerFetch(sysroot)).status, 404);
    assert.equal((await workerFetch(sysroot)).status, 404);
    assert.deepEqual(requested, [clang.href, sysroot.href, sysroot.href]);
    assert.deepEqual([...cache.files.keys()], [clang.href]);

    // Tool modules are compiled once by the iframe and shared with later workers.
    assert.equal(getModule("https://runner.example/elsewhere/tool.wasm"), undefined);
    const tiny = new URL("bin/tiny.wasm", base);
    const wasm = new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0]);
    const served = compilerAssetCache();
    const second = new MessageChannel();
    let downloads = 0;
    serveCompilerAssets(second.port1, root, Date.now() + 4_000, served, async () => { downloads++; return new Response(wasm); });
    for (let i = 0; i < 2; i++) {
      const proxy = proxyCompilerAssets(second.port2, root, fetch);
      assert.ok(await proxy.getModule(tiny.href) instanceof WebAssembly.Module);
    }
    assert.equal(downloads, 1);
    second.port1.close();
    second.port2.close();

    // Other origins and paths never reach the iframe.
    await assert.rejects(workerFetch("https://runner.example/api/secret"), /direct fetch/);
  } finally {
    channel.port1.close();
    channel.port2.close();
    globalThis.location = originalLocation;
  }
});
