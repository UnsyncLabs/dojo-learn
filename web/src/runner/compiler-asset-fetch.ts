// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

export class CompilerAssetStalled extends Error {}

const MIN_RETRY_MS = 1_000;

export function compilerAssetFetch(fetchAsset: typeof fetch, base: URL, deadline: number, idleMs = 20_000): typeof fetch {
  let queue = Promise.resolve();
  return async (input, init) => {
    const request = input instanceof Request ? input : undefined;
    const url = new URL(request?.url ?? String(input), globalThis.location?.href ?? base);
    if ((init?.method ?? request?.method ?? "GET").toUpperCase() !== "GET" ||
        url.origin !== base.origin || !url.pathname.startsWith(base.pathname) ||
        !/\.(wasm|gz|tar)$/.test(url.pathname)) {
      return fetchAsset(input, init);
    }

    const signal = init?.signal ?? request?.signal;
    const download = queue.then(async () => {
      for (let attempt = 0; ; attempt++) {
        signal?.throwIfAborted();
        if (Date.now() >= deadline) throw new CompilerAssetStalled();
        try {
          return await readAsset(fetchAsset, input, init, signal, deadline, idleMs);
        } catch (error) {
          signal?.throwIfAborted();
          // A retry needs time to download; timers can also fire a moment
          // before the deadline, which must not start one more attempt.
          if (!(error instanceof CompilerAssetStalled) || attempt === 2 || deadline - Date.now() < MIN_RETRY_MS) throw error;
        }
      }
    });
    queue = download.then(() => {}, () => {});
    return download;
  };
}

async function readAsset(fetchAsset: typeof fetch, input: RequestInfo | URL, init: RequestInit | undefined,
  signal: AbortSignal | null | undefined, deadline: number, idleMs: number) {
  const controller = new AbortController();
  let timer: ReturnType<typeof setTimeout> | undefined;
  let fail!: (reason: unknown) => void;
  const interrupted = new Promise<never>((_, reject) => { fail = reject; });
  const stop = (reason: unknown) => {
    fail(reason);
    controller.abort(reason);
  };
  const abort = () => stop(signal?.reason);
  const watchProgress = () => {
    clearTimeout(timer);
    timer = setTimeout(() => stop(new CompilerAssetStalled("Compiler asset download stalled")),
      Math.min(idleMs, deadline - Date.now()));
  };
  signal?.addEventListener("abort", abort, { once: true });
  watchProgress();

  const read = async () => {
    const response = await fetchAsset(input, { ...init, signal: controller.signal });
    if (!response.body) return response;
    const reader = response.body.getReader();
    const chunks: Uint8Array<ArrayBuffer>[] = [];
    const cancel = () => { void reader.cancel(controller.signal.reason).catch(() => {}); };
    controller.signal.addEventListener("abort", cancel, { once: true });
    try {
      controller.signal.throwIfAborted();
      for (;;) {
        const { done, value } = await reader.read();
        controller.signal.throwIfAborted();
        if (done) break;
        if (value.byteLength) {
          chunks.push(value);
          watchProgress();
        }
      }
    } finally {
      // No releaseLock(): it can hang WebKit (see webkit-streams.ts). The
      // body is fully read and dropped with its reader.
      controller.signal.removeEventListener("abort", cancel);
    }
    const { status, statusText, headers } = response;
    const buffered = new Response(new Blob(chunks), { status, statusText, headers });
    // The runtime also checks response metadata, including the final URL.
    Object.defineProperties(buffered, {
      url: { value: response.url },
      redirected: { value: response.redirected },
      type: { value: response.type },
    });
    return buffered;
  };

  try {
    return await Promise.race([read(), interrupted]);
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", abort);
  }
}
