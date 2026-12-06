// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

// Safari can stall a fresh compile worker while it fetches or compiles the
// large compiler modules, and the worker's own timers stop with it. The
// runner iframe does that work instead: it downloads the compiler assets,
// compiles the tool modules once, keeps both while it lives and hands each
// worker copies of the bytes and the compiled modules over a MessagePort.

import { compile } from "@wasm-idle/core/runtime-asset-loader";
import { compilerAssetFetch, CompilerAssetStalled } from "./compiler-asset-fetch.js";

export interface CompilerAsset {
  status: number;
  bytes: ArrayBuffer;
}

export interface CompilerAssetCache {
  files: Map<string, CompilerAsset>;
  modules: Map<string, Promise<WebAssembly.Module>>;
}

export function compilerAssetCache(): CompilerAssetCache {
  return { files: new Map(), modules: new Map() };
}

type AssetRequest = { id: number; url: string; module?: boolean };
type AssetReply = { id: number; status: number; bytes: ArrayBuffer } | { id: number; module: WebAssembly.Module } |
  { id: number; error: string; stalled: boolean };

export function isCompilerAsset(url: URL, root: URL): boolean {
  return url.origin === root.origin && url.pathname.startsWith(root.pathname);
}

// Iframe side. Only successful downloads and compiles are kept, so a failed
// or partial one is done again by the next compile.
export function serveCompilerAssets(port: MessagePort, root: URL, deadline: number,
  cache: CompilerAssetCache, fetchAsset: typeof fetch = fetch.bind(globalThis)) {
  const download = compilerAssetFetch(fetchAsset, root, deadline);
  port.onmessage = async ({ data }: MessageEvent<AssetRequest>) => {
    const { id, url } = data;
    try {
      const target = new URL(url);
      if (!isCompilerAsset(target, root)) throw new Error("Asset outside the compiler path");
      if (data.module) {
        let module = cache.modules.get(target.href);
        if (!module) {
          module = compile(target.href, undefined, undefined, undefined, download);
          cache.modules.set(target.href, module);
          module.catch(() => cache.modules.delete(target.href));
        }
        port.postMessage({ id, module: await module } satisfies AssetReply);
        return;
      }
      let asset = cache.files.get(target.href);
      if (!asset) {
        const response = await download(target.href);
        asset = { status: response.status, bytes: await response.arrayBuffer() };
        if (response.ok) cache.files.set(target.href, asset);
      }
      const bytes = asset.bytes.slice(0);
      port.postMessage({ id, status: asset.status, bytes } satisfies AssetReply, [bytes]);
    } catch (error) {
      port.postMessage({ id, error: String(error), stalled: error instanceof CompilerAssetStalled } satisfies AssetReply);
    }
  };
}

// Worker side. Requests under the compiler path go to the iframe; anything
// else keeps the worker's own fetch.
export function proxyCompilerAssets(port: MessagePort, root: URL, nativeFetch: typeof fetch) {
  let next = 0;
  const waiting = new Map<number, (reply: AssetReply) => void>();
  port.onmessage = ({ data }: MessageEvent<AssetReply>) => {
    waiting.get(data.id)?.(data);
    waiting.delete(data.id);
  };
  const ask = async (url: URL, module = false) => {
    const id = ++next;
    const reply = await new Promise<AssetReply>((resolve) => {
      waiting.set(id, resolve);
      port.postMessage({ id, url: url.href, module } satisfies AssetRequest);
    });
    if ("error" in reply) {
      throw reply.stalled ? new CompilerAssetStalled("Compiler asset download stalled") : new Error(reply.error);
    }
    return reply;
  };
  const modules = new Map<string, Promise<WebAssembly.Module>>();
  const getModule = (name: string) => {
    const url = new URL(name, location.href);
    if (!isCompilerAsset(url, root)) return undefined;
    let module = modules.get(url.href);
    if (!module) {
      module = ask(url, true).then((reply) => {
        if (!("module" in reply)) throw new Error("Expected a compiled module");
        return reply.module;
      });
      modules.set(url.href, module);
    }
    return module;
  };
  const fetchAsset: typeof fetch = async (input, init) => {
    const request = input instanceof Request ? input : undefined;
    const url = new URL(request?.url ?? String(input), location.href);
    if ((init?.method ?? request?.method ?? "GET").toUpperCase() !== "GET" || !isCompilerAsset(url, root)) {
      return nativeFetch(input, init);
    }
    const reply = await ask(url);
    if (!("bytes" in reply)) throw new Error("Expected asset bytes");
    const response = new Response(reply.bytes, { status: reply.status });
    // The runtime reads the final URL from the response.
    Object.defineProperty(response, "url", { value: url.href });
    return response;
  };
  return { fetch: fetchAsset, getModule };
}
