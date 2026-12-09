// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)

const COUNT = 22;
const PETAL_COLORS = ["#f4b6c6cc", "#fbd3ddcc"];
const FRAME_MS = 1000 / 24;
const SCALE = 1 / 3;
const SAMPLE_MS = 3000;
const CACHE_MS = 7 * 24 * 60 * 60 * 1000;
const QUALITY_KEY = "dojo:ambient-quality";
const levels = [
  { petals: COUNT, wisps: COUNT, interval: FRAME_MS },
  { petals: COUNT / 2, wisps: COUNT / 2, interval: FRAME_MS },
  { petals: COUNT / 2, wisps: 0, interval: 1000 / 15 },
  { petals: 0, wisps: 0, interval: Infinity },
];

function dimensions() {
  return [screen.width, screen.height, innerWidth, innerHeight, devicePixelRatio];
}

function notableResize(previous: number[], current: number[]) {
  return current[0] !== previous[0] || current[1] !== previous[1] || current[4] !== previous[4]
    || Math.abs(current[2] - previous[2]) >= 100 || Math.abs(current[3] - previous[3]) >= 100;
}

function savedLevel(size: string) {
  try {
    const cache = JSON.parse(localStorage.getItem(QUALITY_KEY) ?? "null");
    if (cache?.size === size && Number.isInteger(cache.level) && levels[cache.level]
      && cache.expires > Date.now()) return cache.level as number;
  } catch { /* Storage may be unavailable. */ }
  return undefined;
}

const RESIZE_SETTLE_MS = 150;

export function ambient(canvas: HTMLCanvasElement, stopped: () => void) {
  const ctx = canvas.getContext("2d");
  if (!ctx) return (_enabled: boolean, _full: boolean) => {};
  const context = ctx;
  const area = canvas.parentElement!;
  // Petals are small and sharp, so they get their own layer at full resolution.
  const petalLayer = document.createElement("canvas");
  petalLayer.id = "ambiente-petalos";
  petalLayer.setAttribute("aria-hidden", "true");
  petalLayer.hidden = true;
  canvas.after(petalLayer);
  const petalContext = petalLayer.getContext("2d") ?? context;
  // Mist D reuses the same radial gradient at different sizes and opacities.
  const sprite = document.createElement("canvas");
  sprite.width = sprite.height = 128;
  const brush = sprite.getContext("2d")!;
  const radial = brush.createRadialGradient(64, 64, 0, 64, 64, 64);
  radial.addColorStop(0, "rgba(210,218,226,.08)");
  radial.addColorStop(1, "rgba(210,218,226,0)");
  brush.fillStyle = radial;
  brush.fillRect(0, 0, 128, 128);

  let width = 0, height = 0;
  let mouseX = 0, mouseY = 0, targetX = 0, targetY = 0;
  let last: number | null = null, frame: number | null = null, next = 0;
  let active = false;
  let full = false;
  let level = 0;
  let renderedLevel = -1;
  let size: string | undefined;
  let measuredDimensions: number[] | undefined;
  let measuring = true;
  let sampleStart: number | null = null;
  let drawTime = 0, draws = 0;
  let bed: CanvasGradient;
  let wisps: ReturnType<typeof newWisp>[] = [];
  let petals: ReturnType<typeof newPetal>[] = [];

  function newWisp() {
    return {
      x: Math.random() * width, y: height * (.3 + Math.random() * .6),
      rest: .78 + Math.random() * .2, radius: 160 + Math.random() * 160,
      speed: .12 + Math.random() * .25, depth: .02 + Math.random() * .05,
    };
  }

  function newPetal(scattered: boolean) {
    return {
      x: width * (.45 + Math.random() * .6), y: scattered ? Math.random() * height : -20,
      size: 5 + Math.random() * 6, vy: .35 + Math.random() * .6, vx: -.25 - Math.random() * .5,
      angle: Math.random() * 6, spin: (Math.random() - .5) * .04, sway: Math.random() * 6,
    };
  }

  function resize() {
    width = area.clientWidth;
    height = area.clientHeight;
    // Translucent shapes have soft edges. A smaller surface cuts the fill cost.
    canvas.width = Math.max(1, Math.ceil(width * SCALE));
    canvas.height = Math.max(1, Math.ceil(height * SCALE));
    context.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    const ratio = Math.min(devicePixelRatio || 1, 2);
    petalLayer.width = Math.max(1, Math.ceil(width * ratio));
    petalLayer.height = Math.max(1, Math.ceil(height * ratio));
    petalContext.setTransform(ratio, 0, 0, ratio, 0, 0);
    bed = context.createLinearGradient(0, height * .72, 0, height);
    bed.addColorStop(0, "rgba(205,214,222,0)");
    bed.addColorStop(1, "rgba(205,214,222,.10)");
    mouseX = targetX = width * .6;
    mouseY = targetY = height * .5;
    const quality = levels[renderedLevel];
    wisps = Array.from({ length: quality.wisps }, newWisp);
    petals = Array.from({ length: quality.petals }, () => newPetal(true));
  }

  function draw(ctx: CanvasRenderingContext2D, delta: number) {
    if (!width || !height) return;
    mouseX += (targetX - mouseX) * (1 - .95 ** delta);
    mouseY += (targetY - mouseY) * (1 - .95 ** delta);
    ctx.clearRect(0, 0, width, height);
    if (wisps.length) {
      ctx.fillStyle = bed;
      ctx.fillRect(0, height * .72, width, height * .28);
    }

    for (const w of wisps) {
      const floor = height * w.rest;
      w.y = Math.min(floor, w.y + ((floor - w.y) * .0016 + .02) * delta);
      w.x += w.speed * delta;
      if (w.x > width + w.radius) {
        w.x = -w.radius;
        w.y = height * (.3 + Math.random() * .2);
      }
      const x = w.x - (mouseX - width / 2) * w.depth;
      ctx.globalAlpha = Math.max(0, Math.min(1, (w.y / height - .25) * 2.2));
      ctx.drawImage(sprite, x - w.radius, w.y - w.radius * .35, w.radius * 2, w.radius * .7);
    }
    ctx.globalAlpha = 1;

    const petalCtx = petalContext;
    if (petalCtx !== ctx) petalCtx.clearRect(0, 0, width, height);
    petals.forEach((p, i) => {
      p.sway += .02 * delta;
      p.x += (p.vx + Math.sin(p.sway) * .4) * delta;
      p.y += p.vy * delta;
      p.angle += p.spin * delta;
      const dx = p.x - mouseX, dy = p.y - mouseY;
      if (dx * dx + dy * dy < 9000) {
        p.x += dx / 60 * delta;
        p.y += dy / 90 * delta;
      }
      if (p.y > height + 20 || p.x < -20) petals[i] = newPetal(false);
      petalCtx.fillStyle = PETAL_COLORS[i % 2];
      petalCtx.beginPath();
      petalCtx.ellipse(p.x, p.y, p.size * .55, p.size, p.angle, 0, 2 * Math.PI);
      petalCtx.fill();
    });
  }

  function resetSample() {
    sampleStart = null;
    drawTime = draws = 0;
  }

  function measure(time: number, cost: number) {
    sampleStart ??= time;
    drawTime += cost;
    draws++;
    const elapsed = time - sampleStart;
    if (elapsed < SAMPLE_MS) return;
    const averageInterval = elapsed / (draws - 1);
    if (drawTime / draws > 8 || averageInterval > levels[level].interval * 1.5) {
      level++;
      if (level < levels.length - 1) return;
    }
    measuring = false;
    try {
      localStorage.setItem(QUALITY_KEY, JSON.stringify({ size, level, expires: Date.now() + CACHE_MS }));
    } catch { /* Continue with the in-memory quality. */ }
  }

  function tick(time: number) {
    frame = null;
    if (time >= next) {
      const interval = last === null ? null : time - last;
      const start = performance.now();
      draw(context, interval === null ? 1 : Math.min(interval, 100) * .06);
      if (!full && measuring && width && height) measure(time, performance.now() - start);
      last = time;
      // Keep the target cadence across display refreshes without catching up after a stall.
      next = Math.max(next + levels[renderedLevel].interval, time);
    }
    if (!full && renderedLevel !== level) sync();
    else frame = requestAnimationFrame(tick);
  }

  function sync() {
    if (active && !document.hidden) {
      const currentDimensions = dimensions();
      const currentSize = currentDimensions.join("x");
      const stoppedForPerformance = level === levels.length - 1;
      const restart = stoppedForPerformance && measuredDimensions
        && notableResize(measuredDimensions, currentDimensions);
      if (size !== currentSize && (!stoppedForPerformance || restart)) {
        const cached = size === undefined || restart ? savedLevel(currentSize) : undefined;
        level = restart ? (cached ?? 0) : Math.max(level, cached ?? 0);
        measuring = cached === undefined && level < levels.length - 1;
        size = currentSize;
        measuredDimensions = currentDimensions;
        resetSample();
      }
    }
    const quality = full ? 0 : level;
    const running = active && !document.hidden && quality < levels.length - 1;
    canvas.hidden = petalLayer.hidden = !running;
    canvas.dataset.level = String(quality);
    if (!running || quality !== renderedLevel) {
      if (frame !== null) cancelAnimationFrame(frame);
      frame = null;
      last = null;
      resetSample();
    }
    if (running && frame === null) {
      const needsResize = quality !== renderedLevel || width !== area.clientWidth || height !== area.clientHeight;
      renderedLevel = quality;
      if (needsResize) resize();
      next = performance.now();
      frame = requestAnimationFrame(tick);
    }
    if (active && !document.hidden && quality === levels.length - 1) stopped();
  }

  // While a window is being dragged or tiled, the canvases stretch with CSS and
  // are rebuilt once it settles, instead of reallocating them on every frame.
  let settle: ReturnType<typeof setTimeout> | undefined;
  new ResizeObserver(() => {
    sync();
    clearTimeout(settle);
    settle = setTimeout(() => {
      if (!canvas.hidden && (width !== area.clientWidth || height !== area.clientHeight)) resize();
    }, RESIZE_SETTLE_MS);
  }).observe(area);
  window.addEventListener("resize", sync);
  document.addEventListener("visibilitychange", sync);
  area.addEventListener("pointermove", (event) => {
    if (canvas.hidden) return;
    const bounds = area.getBoundingClientRect();
    targetX = event.clientX - bounds.left;
    targetY = event.clientY - bounds.top;
  }, { passive: true });
  return (enabled: boolean, forceFull: boolean) => {
    active = enabled;
    if (full !== forceFull) resetSample();
    full = forceFull;
    sync();
  };
}
