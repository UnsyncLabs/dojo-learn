// SPDX-License-Identifier: MIT
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// Practice for books without code: numeric, multiple-choice and short-answer
// exercises about the open section. Numbers and choices are checked here;
// short answers go to the AI through check(). Formulas are drawn with KaTeX
// and an exercise may carry a line chart (drawn as SVG, up to 3 series).
//
//   renderExercises(box, items, check)   draws the exercise cards
//   checkNumber(item, text)              true, false, or null when text is not a number

import { errorMessage, t } from "./i18n.js";
import { aHtml, enLinea } from "./markdown.js";

export type StudyGraph = {
  titulo: string; eje_x: string; eje_y: string;
  series: { nombre: string; puntos: { x: number; y: number }[] }[];
};
type Common = { enunciado: string; pista: string; solucion: string; grafica?: StudyGraph };
export type StudyExercise =
  | Common & { tipo: "numerico"; respuesta: number; unidad: string; tolerancia: number }
  | Common & { tipo: "opciones"; opciones: string[]; correcta: number }
  | Common & { tipo: "corta"; esperado: string };

const md = (text: string) => aHtml(text, { math: true });
export type ShortCheck = (item: Extract<StudyExercise, { tipo: "corta" }>, answer: string) =>
  Promise<{ correcto: boolean; comentario: string }>;

// Decimal point; a lone comma is read as one too. Scientific notation works (3e8).
export function parseNumber(text: string): number | null {
  let clean = text.trim().replace(/\s+/g, "");
  if (clean.includes(",") && !clean.includes(".")) clean = clean.replace(",", ".");
  if (!/^[+-]?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(clean)) return null;
  const value = Number(clean);
  return Number.isFinite(value) ? value : null;
}

export function checkNumber(item: { respuesta: number; tolerancia: number }, text: string): boolean | null {
  const value = parseNumber(text);
  if (value === null) return null;
  const margin = Math.max(Math.abs(item.respuesta) * item.tolerancia / 100, 1e-9);
  return Math.abs(value - item.respuesta) <= margin;
}

function button(text: string, onClick: () => void, className = "btn btn-pequeno") {
  const element = document.createElement("button");
  element.type = "button";
  element.className = className;
  element.textContent = text;
  element.onclick = onClick;
  return element;
}

// ---------- Line chart ----------

const SVG = "http://www.w3.org/2000/svg";
const SERIES_CLASSES = ["serie-1", "serie-2", "serie-3"];

function svg<K extends keyof SVGElementTagNameMap>(tag: K, attributes: Record<string, string | number> = {}) {
  const element = document.createElementNS(SVG, tag);
  for (const [name, value] of Object.entries(attributes)) element.setAttribute(name, String(value));
  return element;
}

// About five round ticks covering [low, high]. Empty when the range cannot be
// drawn (not finite, or too narrow for its magnitude to step through).
export function niceTicks(low: number, high: number, count = 5): number[] {
  if (!Number.isFinite(low) || !Number.isFinite(high)) return [];
  if (low === high) {
    const pad = Math.abs(low) / 10 || 1;
    low -= pad;
    high += pad;
  }
  const raw = (high - low) / count;
  const power = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].map((f) => f * power).find((s) => s >= raw)!;
  if (!Number.isFinite(step) || step <= 0) return [];
  const first = Math.floor(low / step) * step;
  const ticks: number[] = [];
  // Count steps instead of adding to a running value, which can stop moving
  // at large magnitudes; at most 12 ticks.
  for (let i = 0; i <= 12; i++) {
    const value = Number((first + i * step).toPrecision(12));
    if (ticks.length && value <= ticks[ticks.length - 1]) return [];
    ticks.push(value);
    if (value >= high) return ticks.length >= 2 ? ticks : [];
  }
  return [];
}

const label = (value: number) => Number(value.toPrecision(6)).toString();

function chart(graph: StudyGraph) {
  const figure = document.createElement("figure");
  figure.className = "grafica-estudio";
  const width = 420, height = 240, left = 52, right = 14, top = 12, bottom = 40;
  const points = graph.series.flatMap((serie) => serie.puntos);
  const xs = niceTicks(Math.min(...points.map((p) => p.x)), Math.max(...points.map((p) => p.x)));
  // Start the y axis at 0 when the data sits not far above it.
  const [low, high] = [Math.min(...points.map((p) => p.y)), Math.max(...points.map((p) => p.y))];
  const ys = niceTicks(low >= 0 && low <= high / 2 ? 0 : low, high);
  const plotted = xs.length >= 2 && ys.length >= 2;
  const [x0, x1, y0, y1] = [xs[0], xs[xs.length - 1], ys[0], ys[ys.length - 1]];
  const px = (x: number) => left + (x - x0) / (x1 - x0) * (width - left - right);
  const py = (y: number) => height - bottom - (y - y0) / (y1 - y0) * (height - top - bottom);
  const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, role: "img" });
  root.setAttribute("aria-label", [graph.titulo, graph.eje_y, graph.eje_x].filter(Boolean).join(" · "));
  for (const y of ys) {
    root.append(svg("line", { class: "rejilla", x1: left, x2: width - right, y1: py(y), y2: py(y) }));
    const text = svg("text", { class: "marca", x: left - 6, y: py(y) + 4, "text-anchor": "end" });
    text.textContent = label(y);
    root.append(text);
  }
  for (const x of xs) {
    const text = svg("text", { class: "marca", x: px(x), y: height - bottom + 16, "text-anchor": "middle" });
    text.textContent = label(x);
    root.append(text);
  }
  root.append(svg("line", { class: "eje", x1: left, x2: width - right, y1: py(y0), y2: py(y0) }),
              svg("line", { class: "eje", x1: left, x2: left, y1: top, y2: height - bottom }));
  const axisX = svg("text", { class: "titulo-eje", x: (left + width - right) / 2, y: height - 4, "text-anchor": "middle" });
  axisX.textContent = graph.eje_x;
  const axisY = svg("text", { class: "titulo-eje", x: 12, y: (top + height - bottom) / 2, "text-anchor": "middle",
    transform: `rotate(-90 12 ${(top + height - bottom) / 2})` });
  axisY.textContent = graph.eje_y;
  root.append(axisX, axisY);
  graph.series.forEach((serie, index) => {
    const group = svg("g", { class: `serie ${SERIES_CLASSES[index]}` });
    group.append(svg("polyline", { points: serie.puntos.map((p) => `${px(p.x)},${py(p.y)}`).join(" ") }));
    for (const point of serie.puntos) {
      const dot = svg("circle", { cx: px(point.x), cy: py(point.y), r: 4 });
      const tip = svg("title");
      tip.textContent = `${serie.nombre ? serie.nombre + ": " : ""}${graph.eje_x} ${label(point.x)}, ${graph.eje_y} ${label(point.y)}`;
      dot.append(tip);
      group.append(dot);
    }
    root.append(group);
  });
  const caption = document.createElement("figcaption");
  caption.textContent = graph.titulo;
  figure.append(caption);
  // A range that cannot be drawn keeps only the table, opened.
  if (plotted) figure.append(root);
  if (graph.series.length > 1) {
    const legend = document.createElement("ul");
    legend.className = "leyenda";
    graph.series.forEach((serie, index) => {
      const entry = document.createElement("li");
      entry.className = SERIES_CLASSES[index];
      entry.textContent = serie.nombre;
      legend.append(entry);
    });
    figure.append(legend);
  }
  // The same numbers as a table, for screen readers and exact reading.
  const details = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = t("graphData");
  const table = document.createElement("table");
  const head = table.createTHead().insertRow();
  for (const text of [graph.eje_x, ...graph.series.map((serie) => serie.nombre || graph.eje_y)]) {
    const cell = document.createElement("th");
    cell.textContent = text;
    head.append(cell);
  }
  const body = table.createTBody();
  for (const x of [...new Set(points.map((p) => p.x))].sort((a, b) => a - b)) {
    const row = body.insertRow();
    row.insertCell().textContent = label(x);
    for (const serie of graph.series) {
      const match = serie.puntos.find((p) => p.x === x);
      row.insertCell().textContent = match ? label(match.y) : "";
    }
  }
  details.append(summary, table);
  details.open = !plotted;
  figure.append(details);
  return figure;
}

// Hooks for the reader and the review: what happens after a checked answer,
// and extra buttons under each exercise.
export interface ExerciseHooks {
  onResult?: (item: StudyExercise, right: boolean, index: number) => void;
  actions?: (item: StudyExercise, index: number) => HTMLElement[];
  title?: (index: number) => string;
}

function card(item: StudyExercise, index: number, check: ShortCheck, hooks: ExerciseHooks = {}) {
  const box = document.createElement("article");
  box.className = "ejercicio-estudio";
  box.dataset.tipo = item.tipo;
  const title = document.createElement("h4");
  title.textContent = hooks.title?.(index) ?? t("exerciseNumber", { n: index + 1 });
  const statement = document.createElement("div");
  statement.className = "msg-texto";
  statement.innerHTML = md(item.enunciado);
  const answer = document.createElement("div");
  answer.className = "ejercicio-respuesta";
  const feedback = document.createElement("p");
  feedback.className = "ejercicio-resultado";
  feedback.setAttribute("aria-live", "polite");
  const extra = document.createElement("div");
  extra.className = "msg-texto ejercicio-extra";
  const solution = button(t("showSolution"), () => { extra.innerHTML = md(item.solucion); }, "btn btn-pequeno");
  solution.hidden = true;
  const hint = button(t("showHint"), () => { extra.innerHTML = md(item.pista); });
  const say = (ok: boolean | null, text: string) => {
    feedback.className = "ejercicio-resultado" + (ok === null ? "" : ok ? " ok" : " mal");
    feedback.textContent = text;
    if (ok !== null) {
      solution.hidden = false;
      hooks.onResult?.(item, ok, index);
    }
  };
  let read: () => Promise<void>;
  if (item.tipo === "numerico") {
    const input = document.createElement("input");
    input.inputMode = "decimal";
    input.autocomplete = "off";
    input.setAttribute("aria-label", t("yourAnswer"));
    const unit = document.createElement("span");
    unit.textContent = item.unidad;
    answer.append(input, unit);
    read = async () => {
      const ok = checkNumber(item, input.value);
      say(ok, ok === null ? t("notANumber") : ok ? t("answerRight") : t("answerWrong"));
    };
  } else if (item.tipo === "opciones") {
    const name = `ejercicio-${index}-${Math.random().toString(36).slice(2)}`;
    item.opciones.forEach((option, position) => {
      const label = document.createElement("label");
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.name = name;
      radio.value = String(position);
      const text = document.createElement("span");
      text.innerHTML = enLinea(option, { math: true });
      label.append(radio, " ", text);
      answer.append(label);
    });
    read = async () => {
      const chosen = answer.querySelector<HTMLInputElement>("input:checked");
      if (!chosen) return say(null, t("pickAnOption"));
      const ok = Number(chosen.value) === item.correcta;
      say(ok, ok ? t("answerRight") : t("answerWrong"));
    };
  } else {
    const input = document.createElement("textarea");
    input.rows = 2;
    input.maxLength = 1500;
    input.setAttribute("aria-label", t("yourAnswer"));
    answer.append(input);
    read = async () => {
      if (!input.value.trim()) return say(null, t("writeAnAnswer"));
      say(null, t("checkingAnswer"));
      try {
        const result = await check(item, input.value.trim());
        say(result.correcto, result.comentario || t(result.correcto ? "answerRight" : "answerWrong"));
      } catch (error) {
        say(null, errorMessage(error) || String(error));
      }
    };
  }
  const checkButton = button(t("checkAnswer"), () => {
    checkButton.disabled = true;
    void read().finally(() => { checkButton.disabled = false; });
  }, "btn btn-run btn-pequeno");
  const actions = document.createElement("div");
  actions.className = "ejercicio-acciones";
  actions.append(checkButton, hint, solution, ...(hooks.actions?.(item, index) ?? []));
  box.append(title, statement, ...(item.grafica ? [chart(item.grafica)] : []), answer, actions, feedback, extra);
  return box;
}

export function renderExercises(box: HTMLElement, items: StudyExercise[], check: ShortCheck, hooks: ExerciseHooks = {}) {
  box.replaceChildren(...items.map((item, index) => card(item, index, check, hooks)));
}
