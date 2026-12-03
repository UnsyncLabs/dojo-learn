// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import type { Api } from "./types/api.js";

const DELAY = 1500;
const MAX_BODY = 48 * 1024;
const encoder = new TextEncoder();
const url = (key: string) => "/api/borradores/" + encodeURIComponent(key);

interface Draft { codigo: string; entrada: string }
interface Pending {
  draft: Draft;
  timer?: ReturnType<typeof setTimeout>;
  work?: Promise<void>;
}
interface LegacyDrafts {
  leer(key: string): string | null;
  borrar(key: string): void;
}

export class Drafts {
  private pending = new Map<string, Pending>();

  constructor(
    private api: Api,
    private legacy: LegacyDrafts,
    private status: (key: string, error: boolean) => void,
  ) {}

  async load(key: string, oldKey: string) {
    try {
      if (this.pending.has(key)) {
        await this.flush(key);
        const unsaved = this.pending.get(key);
        if (unsaved) return unsaved.draft;
      }
      let stored = await this.api<Draft | null>(url(key));
      const legacyCode = this.legacy.leer(oldKey);
      if (legacyCode !== null) {
        if (!stored) {
          const draft = { codigo: legacyCode, entrada: "" };
          await this.put(key, draft, { migrate: true });
          stored = await this.api<Draft | null>(url(key));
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

  queue(key: string, draft: Draft) {
    const entry = this.pending.get(key) ?? { draft };
    clearTimeout(entry.timer);
    entry.draft = draft;
    entry.timer = setTimeout(() => this.flush(key), DELAY);
    this.pending.set(key, entry);
  }

  async flush(key: string) {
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

  async reset(key: string, oldKey: string) {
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

  async put(key: string, draft: Draft, { migrate = false } = {}) {
    const body = JSON.stringify(draft);
    if (encoder.encode(body).length > MAX_BODY) throw new Error("Draft too large");
    await this.api(url(key) + (migrate ? "?solo_si_falta=true" : ""), {
      metodo: "PUT", crudo: body, tipo: "application/json", keepalive: !migrate,
    });
  }
}
