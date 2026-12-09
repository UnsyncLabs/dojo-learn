// SPDX-License-Identifier: MIT
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// Practice for books without code: numeric, multiple-choice and short-answer
// exercises about the open section. Numbers and choices are checked here;
// short answers go to the AI through check().
//
//   renderExercises(box, items, check)   draws the exercise cards
//   checkNumber(item, text)              true, false, or null when text is not a number

import { errorMessage, t } from "./i18n.js";
import { aHtml } from "./markdown.js";

export type StudyExercise =
  | { tipo: "numerico"; enunciado: string; pista: string; solucion: string; respuesta: number; unidad: string; tolerancia: number }
  | { tipo: "opciones"; enunciado: string; pista: string; solucion: string; opciones: string[]; correcta: number }
  | { tipo: "corta"; enunciado: string; pista: string; solucion: string; esperado: string };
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

function card(item: StudyExercise, index: number, check: ShortCheck) {
  const box = document.createElement("article");
  box.className = "ejercicio-estudio";
  box.dataset.tipo = item.tipo;
  const title = document.createElement("h4");
  title.textContent = t("exerciseNumber", { n: index + 1 });
  const statement = document.createElement("div");
  statement.className = "msg-texto";
  statement.innerHTML = aHtml(item.enunciado);
  const answer = document.createElement("div");
  answer.className = "ejercicio-respuesta";
  const feedback = document.createElement("p");
  feedback.className = "ejercicio-resultado";
  feedback.setAttribute("aria-live", "polite");
  const extra = document.createElement("div");
  extra.className = "msg-texto ejercicio-extra";
  const solution = button(t("showSolution"), () => { extra.innerHTML = aHtml(item.solucion); }, "btn btn-pequeno");
  solution.hidden = true;
  const hint = button(t("showHint"), () => { extra.innerHTML = aHtml(item.pista); });
  const say = (ok: boolean | null, text: string) => {
    feedback.className = "ejercicio-resultado" + (ok === null ? "" : ok ? " ok" : " mal");
    feedback.textContent = text;
    if (ok !== null) solution.hidden = false;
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
      label.append(radio, " ", option);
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
  actions.append(checkButton, hint, solution);
  box.append(title, statement, answer, actions, feedback, extra);
  return box;
}

export function renderExercises(box: HTMLElement, items: StudyExercise[], check: ShortCheck) {
  box.replaceChildren(...items.map((item, index) => card(item, index, check)));
}
