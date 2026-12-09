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
// The request body must stay under the server's 100 KB limit.
export const MAX_STORED_BYTES = 95_000;

const cache = new Map<string, string>();
const pending = new Map<string, string | null>();
let online = false;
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

// Data an older Dojo kept in this browser goes to the server once. Old drafts
// ("mesa:" and "codigo:") are read by the drafts module itself.
async function moveBrowserData() {
  const keys: string[] = [];
  try {
    for (let index = 0; index < localStorage.length; index++) {
      const key = localStorage.key(index);
      if (key?.startsWith(PREFIX)) keys.push(key.slice(PREFIX.length));
    }
  } catch { /* no storage */ }
  for (const key of keys) {
    const value = local.get(key);
    if (value === null || !KEY.test(key) || key.startsWith("mesa:") || key.startsWith("codigo:")
        || bodyBytes(value) > MAX_STORED_BYTES) continue;
    await put(key, value, true).catch(() => {});
    if (!CHAT_PREFIXES.some((prefix) => key.startsWith(prefix)) && !cache.has(key)) cache.set(key, value);
  }
  await put(MOVED, "yes");
  cache.set(MOVED, "yes");
}

export async function startStore() {
  try {
    const response = await fetch("/api/almacen");
    if (!response.ok) throw new Error(String(response.status));
    const { valores } = await response.json() as { valores: Record<string, string> };
    for (const [key, value] of Object.entries(valores)) cache.set(key, value);
    online = true;
    if (!cache.has(MOVED)) await moveBrowserData().catch(() => {});
  } catch {
    online = false;
  }
}

function flush() {
  saving = saving.then(async () => {
    for (const [key, value] of [...pending]) {
      if (pending.get(key) !== value) continue;   // a newer value is queued behind
      pending.delete(key);
      const request = value === null
        ? fetch(url(key), { method: "DELETE" }).then((response) => { if (!response.ok) throw new Error(); })
        : put(key, value);
      // A failed save stays pending and goes with the next one.
      await request.catch(() => { if (!pending.has(key)) pending.set(key, value); });
    }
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
