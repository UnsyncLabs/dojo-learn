// SPDX-License-Identifier: MIT
// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
//
// Draggable dividers between panels. The handle is a focusable separator:
// drag it with the mouse or a finger, move it with the arrow keys (Shift for
// bigger steps), double-click or press Home to go back to the default size.
// The size is a CSS custom property on the container, saved between visits.
//
//   splitter(handle, {
//     target: container, property: "--alto-editor", axis: "y",
//     min: () => 120, max: () => 600, fallback: () => 260,
//     read: () => store.read(key), write: (value) => store.write(key, value),
//     changed: () => editor.refresh(),
//   })

export interface SplitterOptions {
  target: HTMLElement;
  property: string;
  axis: "x" | "y";
  /** Pixel position of the start edge that the size is measured from. */
  origin: () => number;
  min: () => number;
  max: () => number;
  fallback: () => number;
  read: () => string | null;
  write: (value: string | null) => void;
  changed?: () => void;
}

const STEP = 16;
const BIG_STEP = 64;

export const clampSize = (value: number, min: number, max: number) =>
  Math.round(Math.min(Math.max(value, min), Math.max(min, max)));

export function splitter(handle: HTMLElement, options: SplitterOptions) {
  const { target, property, axis } = options;
  let size: number | null = null;

  const apply = (value: number | null, save: boolean) => {
    // A hidden view measures 0, so its limits mean nothing yet: keep the value
    // as saved and let the next drag or resize clamp it.
    const box = target.getBoundingClientRect();
    const measured = box.width > 0 && box.height > 0;
    size = value === null ? null : measured ? clampSize(value, options.min(), options.max()) : Math.round(value);
    if (size === null) target.style.removeProperty(property);
    else target.style.setProperty(property, `${size}px`);
    handle.setAttribute("aria-valuemin", String(Math.round(options.min())));
    handle.setAttribute("aria-valuemax", String(Math.round(options.max())));
    handle.setAttribute("aria-valuenow", String(Math.round(size ?? options.fallback())));
    if (save) options.write(size === null ? null : String(size));
    options.changed?.();
  };

  const saved = Number(options.read());
  apply(Number.isFinite(saved) && saved > 0 ? saved : null, false);

  handle.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    event.preventDefault();
    handle.setPointerCapture(event.pointerId);
    handle.classList.add("arrastrando");
    document.body.classList.add(axis === "x" ? "arrastrando-x" : "arrastrando-y");
    const move = (e: PointerEvent) => apply((axis === "x" ? e.clientX : e.clientY) - options.origin(), false);
    const end = () => {
      handle.removeEventListener("pointermove", move);
      handle.removeEventListener("pointerup", end);
      handle.removeEventListener("pointercancel", end);
      handle.classList.remove("arrastrando");
      document.body.classList.remove("arrastrando-x", "arrastrando-y");
      if (size !== null) options.write(String(size));
    };
    handle.addEventListener("pointermove", move);
    handle.addEventListener("pointerup", end);
    handle.addEventListener("pointercancel", end);
  });

  handle.addEventListener("dblclick", () => apply(null, true));
  handle.addEventListener("keydown", (event) => {
    const forward = axis === "x" ? "ArrowRight" : "ArrowDown";
    const back = axis === "x" ? "ArrowLeft" : "ArrowUp";
    const step = event.shiftKey ? BIG_STEP : STEP;
    const current = size ?? options.fallback();
    if (event.key === forward) apply(current + step, true);
    else if (event.key === back) apply(current - step, true);
    else if (event.key === "Home") apply(null, true);
    else return;
    event.preventDefault();
  });

  // Keep the saved size inside the window when it shrinks.
  addEventListener("resize", () => { if (size !== null) apply(size, false); });
  return {
    reset: () => apply(null, true),
    /** Clamp a saved size again once its view is visible. */
    refit: () => { if (size !== null) apply(size, false); },
  };
}
