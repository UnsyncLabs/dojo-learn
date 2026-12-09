// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import { errorMessage, t } from "./i18n.js";

const steps = [
  ["language", "#selector-idioma"],
  ["dojo", ".marca"],
  ["path", "#bienvenida-lista-rutas", "#selector-ruta", "#btn-nueva-ruta"],
  ["challenge", "#btn-run", "#btn-probar-reto", "#btn-practicar"],
  ["ai", "#btn-bienvenida-ia", "#btn-config-ia"],
  ["motion"],
];

export function walkthrough(dialog: HTMLDialogElement, markSeen: () => Promise<void>,
  chooseLanguage: (language: string) => Promise<void>, currentLanguage: () => string) {
  const find = <T extends HTMLElement>(id: string) => dialog.querySelector<T>(id)!;
  const title = find("#recorrido-titulo");
  const spotlight = find("#recorrido-destacado");
  const back = find<HTMLButtonElement>("#recorrido-atras");
  const next = find<HTMLButtonElement>("#recorrido-siguiente");
  const skip = find<HTMLButtonElement>("#recorrido-saltar");
  const error = find("#estado-recorrido");
  const languages = find("#recorrido-idioma");
  let index = 0;
  let saving = false;
  let focusOnClose: HTMLElement | null = null;

  function highlight() {
    if (!dialog.open) return;
    const target = steps[index].slice(1)
      .map((selector) => document.querySelector<HTMLElement>(selector))
      .find((element) => element?.getClientRects().length);
    spotlight.hidden = !target;
    if (target) {
      const { x, y, width, height } = target.getBoundingClientRect();
      Object.assign(spotlight.style, {
        left: `${x - 4}px`, top: `${y - 4}px`,
        width: `${width + 8}px`, height: `${height + 8}px`,
      });
    }
    dialog.classList.toggle("recorrido-con-destacado", Boolean(target));
  }

  function render() {
    const key = steps[index][0];
    const last = index === steps.length - 1;
    dialog.dataset.step = String(index + 1);
    find("#recorrido-paso").textContent = t("walkthroughStep", { step: index + 1, total: steps.length });
    title.textContent = t(`walkthrough.${key}.title`);
    find("#recorrido-texto").textContent = t(`walkthrough.${key}.body`);
    find("#recorrido-animaciones").hidden = !last;
    languages.hidden = key !== "language";
    for (const button of languages.querySelectorAll<HTMLButtonElement>("button")) {
      button.setAttribute("aria-pressed", String(button.dataset.idioma === currentLanguage()));
    }
    back.hidden = index === 0;
    next.textContent = t(last ? "walkthroughStart" : "walkthroughNext");
    error.textContent = "";
    highlight();
    title.focus();
  }

  async function finish() {
    if (saving) return;
    saving = true;
    dialog.setAttribute("aria-busy", "true");
    try {
      await markSeen();
      dialog.close();
    } catch (failure) {
      error.textContent = errorMessage(failure);
    } finally {
      saving = false;
      dialog.removeAttribute("aria-busy");
    }
  }

  function advance() {
    if (saving) return;
    if (index === steps.length - 1) void finish();
    else {
      index++;
      render();
    }
  }

  for (const button of languages.querySelectorAll<HTMLButtonElement>("button")) {
    button.onclick = async () => {
      if (saving) return;
      await chooseLanguage(button.dataset.idioma!);
      render();
    };
  }

  back.onclick = () => {
    if (saving || !index) return;
    index--;
    render();
  };
  next.onclick = advance;
  skip.onclick = finish;
  dialog.addEventListener("cancel", (event) => {
    event.preventDefault();
    void finish();
  });
  dialog.addEventListener("close", () => {
    focusOnClose?.focus();
  });
  dialog.addEventListener("keydown", (event) => {
    // WebKitGTK reports Shift+Tab (GTK's ISO_Left_Tab) as key "Unidentified"
    // with code "Tab", so the Linux app needs the code to see it.
    const key = event.code === "Tab" ? "Tab" : event.key;
    switch (key) {
      case "ArrowLeft":
        event.preventDefault();
        back.click();
        break;
      case "ArrowRight":
        event.preventDefault();
        advance();
        break;
      case "Enter":
        if (!(event.target instanceof HTMLButtonElement)) {
          event.preventDefault();
          advance();
        }
        break;
      case "Tab": {
        const controls = [...dialog.querySelectorAll<HTMLElement>("button:not(:disabled), input:not(:disabled)")]
          .filter((element) => element.getClientRects().length);
        const first = controls[0], last = controls.at(-1);
        // Focus can sit on the title, or in WebKit on the dialog itself. From
        // anything that is not a control, Shift+Tab goes to the last control.
        const onControl = controls.includes(document.activeElement as HTMLElement);
        if (event.shiftKey && (document.activeElement === first || !onControl)) {
          event.preventDefault();
          last?.focus();
        } else if (!event.shiftKey && (document.activeElement === last || !onControl)) {
          event.preventDefault();
          first?.focus();
        }
        break;
      }
    }
  });
  window.addEventListener("resize", highlight);

  return (opener?: HTMLElement) => {
    if (dialog.open) return;
    focusOnClose = opener ?? (document.activeElement === document.body
      ? document.getElementById("btn-atajos") : document.activeElement as HTMLElement);
    index = 0;
    dialog.showModal();
    render();
  };
}
