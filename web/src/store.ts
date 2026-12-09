// SPDX-License-Identifier: MIT
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// What the page keeps between visits (chats, small preferences), stored by the
// Dojo server in the progress database. The desktop app serves the page from a
// new port on every start, so the browser's localStorage was lost each time.
//
//   await startStore()            loads the preferences; moves old browser data once
//   store.read(key)               a preference (null if missing)
//   store.write(key, value)       saved in order; the latest value of a key wins
//   store.remove(key)
//   await store.load(key)         a chat (fetched on first use, then kept)
//
// If the server cannot be reached at start, everything falls back to localStorage.

const PREFIX = "dojo:";
const MOVED = "almacen-movido";
const CHAT_PREFIXES = ["chat:", "chat-mesa:"];
const KEY = /^[A-Za-z0-9_.:-]{1,200}$/;
// The request body must stay under the server's 100 KB limit, and the value
// under its 90 000-character limit.
export const MAX_STORED_BYTES = 95_000;
export const MAX_STORED_CHARS = 90_000;
const RETRY_MS = 30_000;

const cache = new Map<string, string>();
const pending = new Map<string, string | null>();
let online = false;
const inFlight = new Set<string>();
let saving: Promise<void> = Promise.resolve();

const local = {
  get(key: string) { try { return localStorage.getItem(PREFIX + key); } catch { return null; } },
  set(key: string, value: string) { try { localStorage.setItem(PREFIX + key, value); } catch { /* no storage */ } },
  remove(key: string) { try { localStorage.removeItem(PREFIX + key); } catch { /* no storage */ } },
};

const url = (key: string) => "/api/almacen/" + encodeURIComponent(key);

async function put(key: string, value: string, onlyIfMissing = false) {
  const response = await fetch(url(key) + (onlyIfMissing ? "?solo_si_falta=true" : ""), {
    method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ valor: value }),
  });
  if (!response.ok) throw new Error(String(response.status));
}

export function bodyBytes(value: string) {
  return new TextEncoder().encode(JSON.stringify({ valor: value })).length;
}

export const fits = (value: string) => value.length <= MAX_STORED_CHARS && bodyBytes(value) <= MAX_STORED_BYTES;

// Data an older Dojo kept in this browser goes to the server once per browser
// (the mark is kept in the browser, so each browser profile moves its own).
// Values the server already has stay. Old drafts ("mesa:" and "codigo:") are
// read by the drafts module itself. If a value fails to move, the next start
// tries again.
async function moveBrowserData() {
  const keys: string[] = [];
  try {
    for (let index = 0; index < localStorage.length; index++) {
      const key = localStorage.key(index);
      if (key?.startsWith(PREFIX)) keys.push(key.slice(PREFIX.length));
    }
  } catch { /* no storage */ }
  let failed = false;
  for (const key of keys) {
    const value = local.get(key);
    if (value === null || key === MOVED || !KEY.test(key) || key.startsWith("mesa:") || key.startsWith("codigo:")
        || !fits(value)) continue;
    try {
      await put(key, value, true);
    } catch {
      failed = true;
      continue;
    }
    if (!CHAT_PREFIXES.some((prefix) => key.startsWith(prefix)) && !cache.has(key)) cache.set(key, value);
  }
  if (!failed) local.set(MOVED, "yes");
}

export async function startStore() {
  try {
    const response = await fetch("/api/almacen");
    if (!response.ok) throw new Error(String(response.status));
    const { valores } = await response.json() as { valores: Record<string, string> };
    for (const [key, value] of Object.entries(valores)) cache.set(key, value);
    online = true;
    if (local.get(MOVED) !== "yes") await moveBrowserData().catch(() => {});
  } catch {
    online = false;
  }
}

// Saves that failed are retried every 30 s, when the network returns and when
// another value is saved. Leaving the page sends what is still pending.
let retryTimer: ReturnType<typeof setTimeout> | undefined;
function retryLater() {
  clearTimeout(retryTimer);
  if (pending.size) retryTimer = setTimeout(() => void flush(), RETRY_MS);
}
if (typeof window !== "undefined") {
  window.addEventListener("online", () => void flush());
  window.addEventListener("pagehide", () => {
    for (const [key, value] of pending) {
      // A key whose save is still on its way is left alone: a second request
      // could arrive first and be overwritten by the older one.
      if (inFlight.has(key)) continue;
      if (value === null) fetch(url(key), { method: "DELETE", keepalive: true }).catch(() => {});
      else if (bodyBytes(value) < 60_000) {
        fetch(url(key), { method: "PUT", keepalive: true, headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ valor: value }) }).catch(() => {});
      }
    }
  });
}

function flush() {
  saving = saving.then(async () => {
    for (const [key, value] of [...pending]) {
      if (pending.get(key) !== value) continue;   // a newer value is queued behind
      pending.delete(key);
      inFlight.add(key);
      const request = value === null
        ? fetch(url(key), { method: "DELETE" }).then((response) => { if (!response.ok) throw new Error(); })
        : put(key, value);
      // A failed save stays pending and goes with the next one.
      await request.catch(() => { if (!pending.has(key)) pending.set(key, value); });
      inFlight.delete(key);
    }
    retryLater();
  });
  return saving;
}

export const store = {
  read(key: string): string | null {
    return online ? cache.get(key) ?? null : local.get(key);
  },
  // True when read() already has the final answer for this key (no fetch needed).
  known(key: string) {
    return !online || cache.has(key);
  },
  write(key: string, value: string) {
    if (!online) return local.set(key, value);
    cache.set(key, value);
    pending.set(key, value);
    void flush();
  },
  remove(key: string) {
    if (!online) return local.remove(key);
    cache.delete(key);
    pending.set(key, null);
    void flush();
  },
  async load(key: string): Promise<string | null> {
    if (store.known(key)) return store.read(key);
    const response = await fetch(url(key));
    if (!response.ok) throw new Error(String(response.status));
    const { valor } = await response.json() as { valor: string | null };
    if (!cache.has(key) && valor !== null) cache.set(key, valor);
    return cache.get(key) ?? null;
  },
  // Waits for queued saves (tests and page changes).
  settled: () => flush(),
};
