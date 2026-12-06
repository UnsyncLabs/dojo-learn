// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)

// Safari can leave a large fetch started from a compile worker unfinished,
// and the worker's own timers stop with it. The runner iframe downloads the
// compiler assets instead, keeps finished downloads for the next compile and
// hands each worker a copy over a MessagePort.

import { compilerAssetFetch, CompilerAssetStalled } from "./compiler-asset-fetch.js";

export interface CompilerAsset {
  status: number;
  bytes: ArrayBuffer;
}

type AssetRequest = { id: number; url: string };
type AssetReply = { id: number; status: number; bytes: ArrayBuffer } | { id: number; error: string; stalled: boolean };

export function isCompilerAsset(url: URL, root: URL): boolean {
  return url.origin === root.origin && url.pathname.startsWith(root.pathname);
}

// Iframe side. Only successful downloads are kept, so a failed or partial one
// is fetched again by the next compile.
export function serveCompilerAssets(port: MessagePort, root: URL, deadline: number,
  cache: Map<string, CompilerAsset>, fetchAsset: typeof fetch = fetch.bind(globalThis)) {
  const download = compilerAssetFetch(fetchAsset, root, deadline);
  port.onmessage = async ({ data }: MessageEvent<AssetRequest>) => {
    const { id, url } = data;
    try {
      const target = new URL(url);
      if (!isCompilerAsset(target, root)) throw new Error("Asset outside the compiler path");
      let asset = cache.get(target.href);
      if (!asset) {
        const response = await download(target.href);
        asset = { status: response.status, bytes: await response.arrayBuffer() };
        if (response.ok) cache.set(target.href, asset);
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
export function proxyCompilerAssets(port: MessagePort, root: URL, nativeFetch: typeof fetch): typeof fetch {
  let next = 0;
  const waiting = new Map<number, (reply: AssetReply) => void>();
  port.onmessage = ({ data }: MessageEvent<AssetReply>) => {
    waiting.get(data.id)?.(data);
    waiting.delete(data.id);
  };
  return async (input, init) => {
    const request = input instanceof Request ? input : undefined;
    const url = new URL(request?.url ?? String(input), location.href);
    if ((init?.method ?? request?.method ?? "GET").toUpperCase() !== "GET" || !isCompilerAsset(url, root)) {
      return nativeFetch(input, init);
    }
    const id = ++next;
    const reply = await new Promise<AssetReply>((resolve) => {
      waiting.set(id, resolve);
      port.postMessage({ id, url: url.href } satisfies AssetRequest);
    });
    if ("error" in reply) {
      throw reply.stalled ? new CompilerAssetStalled("Compiler asset download stalled") : new Error(reply.error);
    }
    const response = new Response(reply.bytes, { status: reply.status });
    // The runtime reads the final URL from the response.
    Object.defineProperty(response, "url", { value: url.href });
    return response;
  };
}
