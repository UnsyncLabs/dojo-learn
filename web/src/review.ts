// SPDX-License-Identifier: MIT
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// Spaced review of a route's cards (exercises and questions from the book).
// Three tabs:
// - Review: the cards that are due, mixed across units. The server
//   (servidor/repaso.py) picks when each comes back from the answer:
//   1 again, 2 hard, 3 good, 4 easy (keys 1 to 4 work too).
// - Practice exam: 5, 10 or 20 cards from the whole route, favouring the ones
//   missed more often, with a score at the end. It does not change the
//   schedule, except that a miss is due again today.
// - Mistakes: the cards missed most, to review now or remove.

import { errorMessage, t } from "./i18n.js";
import { aHtml } from "./markdown.js";
import { renderExercises, type ShortCheck, type StudyExercise } from "./study-practice.js";

export type ReviewContent =
  | { tipo: "ejercicio"; ejercicio: StudyExercise }
  | { tipo: "pregunta"; frente: string; reverso: string; fuente?: { pagina: number; texto: string } };
export interface ReviewCard {
  id: string;
  unidad: number | null;
  contenido: ReviewContent;
  repasos: number;
  fallos: number;
  errores: number;
  vence: string;
  intervalos: Record<"1" | "2" | "3" | "4", number>;
}
export interface ReviewSummary { total: number; pendientes: number; proxima: string | null }
type Api = <T>(path: string, options?: { metodo?: string; cuerpo?: unknown }) => Promise<T>;
export type ReviewMode = "repaso" | "simulacro" | "errores";
const EXAM_SIZES = [5, 10, 20];

const GRADES = [["1", "gradeAgain"], ["2", "gradeHard"], ["3", "gradeGood"], ["4", "gradeEasy"]] as const;
const md = (text: string) => aHtml(text, { math: true });

// "10 min", "3 days", "2 months": the time until a card comes back.
export function formatWait(minutes: number, language = "es") {
  const steps: [Intl.NumberFormatOptions["unit"], number][] = [
    ["year", 525_600], ["month", 43_200], ["week", 10_080], ["day", 1_440], ["hour", 60], ["minute", 1]];
  for (const [unit, size] of steps) {
    if (minutes >= size || unit === "minute") {
      const value = Math.max(1, Math.round(minutes / size));
      return new Intl.NumberFormat(language, { style: "unit", unit, unitDisplay: "short" }).format(value);
    }
  }
  return "";
}

export class Review {
  private routeId = "";
  private cards: ReviewCard[] = [];
  private index = 0;
  private answered = 0;
  private summary: ReviewSummary | null = null;
  private session = 0;   // a newer open() makes older replies stale
  private mode: ReviewMode = "repaso";
  private exam = { right: 0, missed: 0, units: new Map<string, { right: number; total: number }>(), scored: new Set<string>() };
  private busy = false;  // one action at a time on the card on screen

  constructor(private readonly deps: {
    dialog: HTMLDialogElement;
    api: Api;
    check: ShortCheck;
    language: () => string | undefined;
    onChange: () => void;   // the map repaints its count
  }) {
    const { dialog } = deps;
    dialog.addEventListener("keydown", (event) => {
      const target = event.target as HTMLElement;
      // Keys 1 to 4 grade only from the card and its buttons, never while typing.
      if (!(target.closest("#repaso-notas") || target.closest(".tarjeta-reverso, .ejercicio-estudio > h4")
            || target === dialog) || event.ctrlKey || event.metaKey || event.altKey) return;
      const button = dialog.querySelector<HTMLButtonElement>(`.repaso-notas button[data-nota="${event.key}"]`);
      if (button && !button.closest<HTMLElement>(".repaso-notas")!.hidden) {
        event.preventDefault();
        button.click();
      }
    });
    dialog.addEventListener("close", () => {
      this.session++;   // late replies after closing change nothing
      deps.onChange();
    });
    for (const tab of dialog.querySelectorAll<HTMLButtonElement>(".repaso-modos button")) {
      tab.onclick = () => void this.open(this.routeId, tab.dataset.modo as ReviewMode);
    }
    const form = dialog.querySelector<HTMLFormElement>("#form-repaso-nueva")!;
    form.onsubmit = (event) => {
      event.preventDefault();
      void this.addQuestion(form);
    };
  }

  private $<T extends HTMLElement = HTMLElement>(id: string) {
    return this.deps.dialog.querySelector<T>("#" + id)!;
  }

  async open(routeId: string, mode: ReviewMode = "repaso") {
    const session = ++this.session;
    this.busy = false;
    this.routeId = routeId;
    this.mode = mode;
    this.cards = [];
    this.index = 0;
    this.answered = 0;
    this.exam = { right: 0, missed: 0, units: new Map(), scored: new Set() };
    for (const tab of this.deps.dialog.querySelectorAll<HTMLButtonElement>(".repaso-modos button")) {
      tab.setAttribute("aria-selected", String(tab.dataset.modo === mode));
    }
    this.$("repaso-nueva").hidden = mode !== "repaso";
    this.$("repaso-ayuda").textContent = t(mode === "repaso" ? "reviewHelp" : mode === "simulacro" ? "examHelp" : "mistakesHelp");
    this.$("repaso-tarjeta").replaceChildren();
    this.$("repaso-notas").hidden = true;
    this.$("repaso-cuenta").textContent = t("loading");
    if (!this.deps.dialog.open) this.deps.dialog.showModal();
    if (mode === "simulacro") return this.examPicker(session);
    if (mode === "errores") return this.mistakes(session);
    try {
      const data = await this.deps.api<ReviewSummary & { tarjetas: ReviewCard[] }>(
        `/api/rutas/${encodeURIComponent(routeId)}/repaso`);
      if (session !== this.session) return;
      this.cards = data.tarjetas;
      this.summary = data;
      this.show();
    } catch (error) {
      if (session === this.session) this.$("repaso-cuenta").textContent = errorMessage(error) || String(error);
    }
  }

  // Is this card still the one on screen, in this session?
  private current(card: ReviewCard, session: number) {
    return session === this.session && this.deps.dialog.open && this.cards[this.index]?.id === card.id;
  }

  private show() {
    const box = this.$("repaso-tarjeta");
    this.$("repaso-notas").hidden = true;
    const card = this.cards[this.index];
    if (!card && this.mode === "simulacro") return this.examSummary();
    if (!card) {
      box.replaceChildren();
      const next = this.summary?.proxima ? new Date(this.summary.proxima) : null;
      const nextText = next && !Number.isNaN(next.getTime())
        ? t("reviewNext", { when: next.toLocaleString(this.deps.language(), { dateStyle: "medium", timeStyle: "short" }) })
        : "";
      this.$("repaso-cuenta").textContent = [this.answered ? t("reviewDone", { count: this.answered })
        : this.summary?.total ? t("reviewNothingDue") : t("reviewEmpty"), nextText].filter(Boolean).join(" ");
      this.deps.dialog.querySelector<HTMLButtonElement>(".dialogo-botones button")?.focus();
      return;
    }
    const session = this.session;
    this.$("repaso-cuenta").textContent = t(this.mode === "simulacro" ? "examProgress" : "reviewProgress",
      { n: this.index + 1, total: this.cards.length });
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "btn btn-pequeno repaso-quitar";
    remove.textContent = t("reviewRemove");
    remove.onclick = async () => {
      if (this.busy) return;
      this.busy = true;
      remove.disabled = true;
      try {
        await this.deps.api(`/api/tarjetas/${encodeURIComponent(card.id)}`, { metodo: "DELETE" });
        if (!this.current(card, session)) return;
        if (this.summary) this.summary.total--;
        this.cards.splice(this.index, 1);
        this.show();
      } catch (error) {
        remove.disabled = false;
        if (this.current(card, session)) this.$("repaso-cuenta").textContent = errorMessage(error) || String(error);
      } finally {
        if (session === this.session) this.busy = false;
      }
    };
    if (card.contenido.tipo === "ejercicio") {
      renderExercises(box, [card.contenido.ejercicio], this.deps.check, {
        title: () => t("reviewExercise"),
        onResult: (_item, right) => {
          if (!this.current(card, session)) return;
          if (this.mode === "simulacro") void this.examResult(card, right, session, true);
          else this.grades(card, right ? "3" : "1", session);
        },
      });
      if (this.mode !== "simulacro") box.querySelector(".ejercicio-acciones")?.append(remove);
      // The statement is read first: focus its heading, Tab reaches the answer.
      const heading = box.querySelector<HTMLElement>(".ejercicio-estudio > h4");
      if (heading) {
        heading.tabIndex = -1;
        heading.focus();
      }
      return;
    }
    const { frente, reverso, fuente } = card.contenido;
    const article = document.createElement("article");
    article.className = "ejercicio-estudio tarjeta-repaso";
    const front = document.createElement("div");
    front.className = "msg-texto";
    front.innerHTML = md(frente);
    const back = document.createElement("div");
    back.className = "msg-texto tarjeta-reverso";
    back.hidden = true;
    back.tabIndex = -1;
    back.innerHTML = md(reverso);
    if (fuente) {
      const source = document.createElement("p");
      source.className = "nota";
      source.textContent = t("reviewSource", { page: fuente.pagina });
      back.append(source);
    }
    const reveal = document.createElement("button");
    reveal.type = "button";
    reveal.className = "btn btn-run btn-pequeno";
    reveal.textContent = t("reviewShowAnswer");
    reveal.onclick = () => {
      back.hidden = false;
      reveal.hidden = true;
      if (this.mode === "simulacro") this.knewIt(card, session);
      else this.grades(card, null, session);
      back.focus();   // the answer is read first; Tab reaches the grades
    };
    const actions = document.createElement("div");
    actions.className = "ejercicio-acciones";
    actions.append(reveal);
    if (this.mode !== "simulacro") actions.append(remove);
    article.append(front, actions, back);
    box.replaceChildren(article);
    reveal.focus();
  }

  // How did it go? Each button says when the card would come back.
  private grades(card: ReviewCard, suggested: string | null, session: number) {
    const row = this.$("repaso-notas");
    const language = this.deps.language();
    row.replaceChildren(...GRADES.map(([grade, key]) => {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.nota = grade;
      button.className = "btn btn-pequeno" + (grade === suggested ? " btn-run" : "");
      const name = document.createElement("strong");
      name.textContent = t(key);
      const wait = document.createElement("small");
      wait.textContent = formatWait(card.intervalos[grade], language);
      button.append(name, wait);
      button.title = t("reviewKey", { key: grade });
      button.onclick = () => void this.answer(card, Number(grade), row, session);
      return button;
    }));
    row.hidden = false;
    if (suggested) row.querySelector<HTMLButtonElement>(`[data-nota="${suggested}"]`)?.focus();
  }

  // "Again" brings the card back in 10 minutes: open Review again then.
  private async answer(card: ReviewCard, grade: number, row: HTMLElement, session: number) {
    if (this.busy || !this.current(card, session)) return;
    this.busy = true;
    for (const button of row.querySelectorAll("button")) button.disabled = true;
    try {
      const { vence } = await this.deps.api<{ vence: string }>(`/api/tarjetas/${encodeURIComponent(card.id)}/respuesta`,
        { metodo: "POST", cuerpo: { nota: grade } });
      if (!this.current(card, session)) return;
      this.answered++;
      if (this.summary) {
        this.summary.pendientes = Math.max(0, this.summary.pendientes - 1);
        if (!this.summary.proxima || vence < this.summary.proxima) this.summary.proxima = vence;
      }
      this.index++;
      this.show();
    } catch (error) {
      if (!this.current(card, session)) return;
      for (const button of row.querySelectorAll("button")) button.disabled = false;
      this.$("repaso-cuenta").textContent = errorMessage(error) || String(error);
    } finally {
      if (session === this.session) this.busy = false;
    }
  }

  // ---------- Practice exam ----------

  private examPicker(session: number) {
    this.$("repaso-cuenta").textContent = t("examPick");
    const row = document.createElement("div");
    row.className = "ejercicio-acciones";
    for (const size of EXAM_SIZES) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn" + (size === 10 ? " btn-run" : "");
      button.textContent = t("examSize", { count: size });
      button.onclick = () => {
        for (const other of row.querySelectorAll("button")) other.disabled = true;
        void this.startExam(size, session).finally(() => {
          for (const other of row.querySelectorAll("button")) other.disabled = false;
        });
      };
      row.append(button);
    }
    this.$("repaso-tarjeta").replaceChildren(row);
    row.querySelector<HTMLButtonElement>(".btn-run")?.focus();
  }

  private async startExam(size: number, session: number) {
    if (session !== this.session) return;
    this.$("repaso-cuenta").textContent = t("loading");
    try {
      const data = await this.deps.api<{ tarjetas: ReviewCard[]; total: number }>(
        `/api/rutas/${encodeURIComponent(this.routeId)}/simulacro?n=${size}`);
      if (session !== this.session) return;
      this.cards = data.tarjetas;
      this.summary = null;
      if (!this.cards.length) {
        this.$("repaso-tarjeta").replaceChildren();
        this.$("repaso-cuenta").textContent = t("reviewEmpty");
        return;
      }
      this.show();
    } catch (error) {
      if (session === this.session) this.$("repaso-cuenta").textContent = errorMessage(error) || String(error);
    }
  }

  // Scores the first answer to each card. An exercise stays on screen (its
  // feedback and solution) until Next; a question moves on at once.
  private async examResult(card: ReviewCard, right: boolean, session: number, waitForNext: boolean) {
    if (!this.current(card, session) || this.busy) return;
    const row = this.$("repaso-notas");
    if (!this.exam.scored.has(card.id)) {
      if (!right) {
        // The miss goes to today's review before moving on, so the summary is true.
        this.busy = true;
        for (const button of row.querySelectorAll("button")) button.disabled = true;
        try {
          await this.deps.api(`/api/tarjetas/${encodeURIComponent(card.id)}/ahora`, { metodo: "POST", cuerpo: { fallo: true } });
        } catch (error) {
          if (!this.current(card, session)) return;
          this.$("repaso-cuenta").textContent = errorMessage(error) || String(error);
          const retry = document.createElement("button");
          retry.type = "button";
          retry.className = "btn btn-pequeno";
          retry.textContent = t("retry");
          retry.onclick = () => void this.examResult(card, right, session, waitForNext);
          row.replaceChildren(retry);
          row.hidden = false;
          return;
        } finally {
          if (session === this.session) this.busy = false;
        }
        if (!this.current(card, session)) return;
        this.exam.missed++;
      }
      this.exam.scored.add(card.id);
      const unit = card.unidad === null ? "" : String(card.unidad);
      const score = this.exam.units.get(unit) ?? { right: 0, total: 0 };
      score.total++;
      if (right) {
        score.right++;
        this.exam.right++;
      }
      this.exam.units.set(unit, score);
    }
    if (!waitForNext) return this.next(session);
    const next = document.createElement("button");
    next.type = "button";
    next.className = "btn btn-run btn-pequeno";
    next.textContent = t("examNext");
    next.onclick = () => this.next(session);
    row.replaceChildren(next);
    row.hidden = false;
    this.$("repaso-cuenta").textContent = t("examProgress", { n: this.index + 1, total: this.cards.length });
  }

  private next(session: number) {
    if (session !== this.session) return;
    this.index++;
    this.show();
  }

  private knewIt(card: ReviewCard, session: number) {
    const row = this.$("repaso-notas");
    row.replaceChildren(...([["4", "examKnew", true], ["1", "examDidNotKnow", false]] as const).map(([key, label, right]) => {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.nota = key;
      button.className = "btn btn-pequeno";
      button.textContent = t(label);
      button.onclick = () => void this.examResult(card, right, session, false);
      return button;
    }));
    row.hidden = false;
  }

  private examSummary() {
    const box = this.$("repaso-tarjeta");
    const total = this.exam.scored.size;
    this.$("repaso-cuenta").textContent = t("examScore", {
      right: this.exam.right, total, percent: total ? Math.round(100 * this.exam.right / total) : 0 });
    const list = document.createElement("ul");
    list.className = "repaso-resultados";
    const units = [...this.exam.units].sort(([a], [b]) => (Number(a) || Infinity) - (Number(b) || Infinity));
    for (const [unit, score] of units) {
      const item = document.createElement("li");
      item.textContent = t("examUnitScore", { unit: unit ? t("unitShort", { n: unit }) : t("noUnit"),
        right: score.right, total: score.total });
      list.append(item);
    }
    const note = document.createElement("p");
    note.className = "nota";
    note.textContent = this.exam.missed ? t("examMissedToReview", { count: this.exam.missed }) : t("examAllRight");
    const again = document.createElement("button");
    again.type = "button";
    again.className = "btn btn-pequeno";
    again.textContent = t("examAgain");
    again.onclick = () => void this.open(this.routeId, "simulacro");
    box.replaceChildren(list, note, again);
    again.focus();
  }

  // ---------- Mistakes ----------

  private async mistakes(session: number) {
    try {
      const { tarjetas } = await this.deps.api<{ tarjetas: ReviewCard[] }>(
        `/api/rutas/${encodeURIComponent(this.routeId)}/errores`);
      if (session !== this.session) return;
      this.$("repaso-cuenta").textContent = tarjetas.length ? t("mistakesCount", { count: tarjetas.length }) : t("mistakesEmpty");
      const list = document.createElement("ul");
      list.className = "lista-errores";
      list.append(...tarjetas.map((card) => this.mistakeRow(card, session)));
      this.$("repaso-tarjeta").replaceChildren(list);
    } catch (error) {
      if (session === this.session) this.$("repaso-cuenta").textContent = errorMessage(error) || String(error);
    }
  }

  private mistakeRow(card: ReviewCard, session: number) {
    const item = document.createElement("li");
    const text = document.createElement("div");
    text.className = "msg-texto";
    text.innerHTML = md(card.contenido.tipo === "ejercicio" ? card.contenido.ejercicio.enunciado : card.contenido.frente);
    const meta = document.createElement("p");
    meta.className = "nota";
    meta.textContent = t("mistakeMeta", { unit: card.unidad === null ? t("noUnit") : t("unitShort", { n: card.unidad }),
      count: card.errores + card.fallos });
    const actions = document.createElement("div");
    actions.className = "ejercicio-acciones";
    const now = document.createElement("button");
    now.type = "button";
    now.className = "btn btn-pequeno";
    now.textContent = t("mistakeReviewToday");
    now.onclick = async () => {
      now.disabled = true;
      try {
        await this.deps.api(`/api/tarjetas/${encodeURIComponent(card.id)}/ahora`, { metodo: "POST", cuerpo: {} });
        if (session === this.session) now.textContent = t("mistakeInToday");
      } catch (error) {
        now.disabled = false;
        if (session === this.session) meta.textContent = errorMessage(error) || String(error);
      }
    };
    const remove = document.createElement("button");
    remove.type = "button";
    remove.className = "btn btn-pequeno";
    remove.textContent = t("reviewRemove");
    remove.onclick = async () => {
      remove.disabled = true;
      try {
        await this.deps.api(`/api/tarjetas/${encodeURIComponent(card.id)}`, { metodo: "DELETE" });
        if (session === this.session) item.remove();
      } catch (error) {
        remove.disabled = false;
        if (session === this.session) meta.textContent = errorMessage(error) || String(error);
      }
    };
    actions.append(now, remove);
    item.append(text, meta, actions);
    return item;
  }

  private async addQuestion(form: HTMLFormElement) {
    const front = this.$<HTMLTextAreaElement>("repaso-frente");
    const back = this.$<HTMLTextAreaElement>("repaso-reverso");
    const status = this.$("repaso-nueva-estado");
    const button = form.querySelector("button")!;
    button.disabled = true;
    try {
      const { nueva } = await this.deps.api<{ nueva: boolean }>(
        `/api/rutas/${encodeURIComponent(this.routeId)}/tarjetas`,
        { metodo: "POST", cuerpo: { frente: front.value, reverso: back.value } });
      status.textContent = t(nueva ? "reviewAdded" : "reviewAlreadyThere");
      front.value = "";
      back.value = "";
      if (nueva && this.summary) this.summary.total++;
    } catch (error) {
      status.textContent = errorMessage(error) || String(error);
    } finally {
      button.disabled = false;
    }
  }
}
