// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)

const COUNT = 22;
const PETAL_COLORS = ["#f4b6c6cc", "#fbd3ddcc"];
const FRAME_MS = 1000 / 24;
const SCALE = 1 / 3;

export function ambient(canvas: HTMLCanvasElement) {
  const ctx = canvas.getContext("2d");
  if (!ctx) return (_active: boolean) => {};
  const context = ctx;
  const area = canvas.parentElement!;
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
  let last = 0, frame: number | null = null, timer: number | undefined;
  let active = false;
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
    if (width === area.clientWidth && height === area.clientHeight) return;
    width = area.clientWidth;
    height = area.clientHeight;
    // Translucent shapes have soft edges. A smaller surface cuts the fill cost.
    canvas.width = Math.max(1, Math.ceil(width * SCALE));
    canvas.height = Math.max(1, Math.ceil(height * SCALE));
    context.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    bed = context.createLinearGradient(0, height * .72, 0, height);
    bed.addColorStop(0, "rgba(205,214,222,0)");
    bed.addColorStop(1, "rgba(205,214,222,.10)");
    mouseX = targetX = width * .6;
    mouseY = targetY = height * .5;
    wisps = Array.from({ length: COUNT }, newWisp);
    petals = Array.from({ length: COUNT }, () => newPetal(true));
  }

  function draw(ctx: CanvasRenderingContext2D, delta: number) {
    if (!width || !height) return;
    mouseX += (targetX - mouseX) * (1 - .95 ** delta);
    mouseY += (targetY - mouseY) * (1 - .95 ** delta);
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = bed;
    ctx.fillRect(0, height * .72, width, height * .28);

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
      ctx.fillStyle = PETAL_COLORS[i % 2];
      ctx.beginPath();
      ctx.ellipse(p.x, p.y, p.size * .55, p.size, p.angle, 0, 2 * Math.PI);
      ctx.fill();
    });
  }

  function tick(time: number) {
    frame = null;
    draw(context, last ? Math.min(time - last, 100) * .06 : 1);
    last = time;
    timer = window.setTimeout(() => {
      timer = undefined;
      frame = requestAnimationFrame(tick);
    }, FRAME_MS);
  }

  function sync() {
    const running = active && !document.hidden;
    canvas.hidden = !running;
    if (running && frame === null && timer === undefined) {
      resize();
      frame = requestAnimationFrame(tick);
    } else if (!running) {
      if (frame !== null) cancelAnimationFrame(frame);
      window.clearTimeout(timer);
      frame = null;
      timer = undefined;
      last = 0;
    }
  }

  new ResizeObserver(() => { if (!canvas.hidden) resize(); }).observe(area);
  document.addEventListener("visibilitychange", sync);
  area.addEventListener("pointermove", (event) => {
    if (canvas.hidden) return;
    const bounds = area.getBoundingClientRect();
    targetX = event.clientX - bounds.left;
    targetY = event.clientY - bounds.top;
  }, { passive: true });
  return (enabled: boolean) => {
    active = enabled;
    sync();
  };
}
