// @ts-check
// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

const DELAY = 1500;
const MAX_BODY = 48 * 1024;
const encoder = new TextEncoder();
const url = (key) => "/api/borradores/" + encodeURIComponent(key);

/** @typedef {{codigo: string, entrada: string}} Draft */
/** @typedef {{draft: Draft, timer?: ReturnType<typeof setTimeout>, work?: Promise<void>}} Pending */

export class Drafts {
  /** @type {Map<string, Pending>} */
  pending = new Map();

  constructor(api, legacy, status) {
    this.api = api;
    this.legacy = legacy;
    this.status = status;
  }

  async load(key, oldKey) {
    try {
      if (this.pending.has(key)) {
        await this.flush(key);
        const unsaved = this.pending.get(key);
        if (unsaved) return unsaved.draft;
      }
      let stored = await this.api(url(key));
      const legacyCode = this.legacy.leer(oldKey);
      if (legacyCode !== null) {
        if (!stored) {
          const draft = { codigo: legacyCode, entrada: "" };
          await this.put(key, draft, { migrate: true });
          stored = await this.api(url(key));
        }
        this.legacy.borrar(oldKey);
      }
      this.status(key, false);
      return this.pending.get(key)?.draft ?? stored;
    } catch {
      this.status(key, true);
      const legacyCode = this.legacy.leer(oldKey);
      return this.pending.get(key)?.draft ?? (legacyCode === null ? null : { codigo: legacyCode, entrada: "" });
    }
  }

  /** @param {Draft} draft */
  queue(key, draft) {
    const entry = this.pending.get(key) ?? { draft };
    clearTimeout(entry.timer);
    entry.draft = draft;
    entry.timer = setTimeout(() => this.flush(key), DELAY);
    this.pending.set(key, entry);
  }

  async flush(key) {
    const entry = this.pending.get(key);
    if (!entry) return;
    clearTimeout(entry.timer);
    entry.timer = undefined;
    while (entry.work) {
      await entry.work;
      if (entry.timer !== undefined || this.pending.get(key) !== entry) return;
    }
    const sent = entry.draft;
    const work = this.put(key, sent).then(() => {
      if (entry.draft === sent) this.pending.delete(key);
      this.status(key, false);
    }).catch(() => this.status(key, true)).finally(() => { entry.work = undefined; });
    entry.work = work;
    await work;
  }

  flushAll() {
    for (const key of this.pending.keys()) void this.flush(key);
  }

  async reset(key, oldKey) {
    const entry = this.pending.get(key);
    if (entry) {
      clearTimeout(entry.timer);
      this.pending.delete(key);
    }
    await entry?.work;
    try {
      await this.api(url(key), { metodo: "DELETE" });
      this.legacy.borrar(oldKey);
      this.status(key, false);
      return true;
    } catch {
      if (entry) this.pending.set(key, entry);
      this.status(key, true);
      return false;
    }
  }

  /** @param {Draft} draft */
  async put(key, draft, { migrate = false } = {}) {
    const body = JSON.stringify(draft);
    if (encoder.encode(body).length > MAX_BODY) throw new Error("Draft too large");
    await this.api(url(key) + (migrate ? "?solo_si_falta=true" : ""), {
      metodo: "PUT", crudo: body, tipo: "application/json", keepalive: !migrate,
    });
  }
}
