// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import type { CompletionRequest, ConsoleRequest, RunRequest, PdfResult, WorkerMessage } from "../types/runner.js";

type FrameRequest = { tipo: "peticion"; payload: (RunRequest | CompletionRequest | ConsoleRequest) & { id: string } };

const appOrigin = new URL(location.href);
appOrigin.hostname = "127.0.0.1";
const mode = location.hash.slice(1);
const send = (payload: WorkerMessage) => parent.postMessage(payload, appOrigin.origin);

const tool = new URLSearchParams(mode).keys().next().value;
if (parent !== window && (tool === "cpp" || tool === "java" || tool === "rust")) {
  import("./wasm-frame.js").then(({ startWasmFrame }) => startWasmFrame(tool, appOrigin.origin, send))
    .catch(() => send({ tipo: "fallo_carga" }));
} else if (parent !== window && mode === "pdf") {
  try {
    const worker = new Worker(new URL("./pdf.worker.js", import.meta.url), { type: "module" });
    addEventListener("pagehide", () => worker.terminate());
    addEventListener("message", (event: MessageEvent) => {
      if (event.origin !== appOrigin.origin || event.source !== parent || event.data?.tipo !== "peticion") return;
      const { id, bytes } = event.data.payload;
      if (typeof id !== "string" || !(bytes instanceof ArrayBuffer)) return;
      worker.onmessage = ({ data }: MessageEvent<PdfResult>) => send({ tipo: "pdf", id, ...data });
      worker.onerror = () => send({ tipo: "pdf", id, error: "pdfWasmFailed" });
      worker.postMessage(bytes, [bytes]);
    });
    send({ tipo: "listo" });
  } catch {
    send({ tipo: "fallo_carga" });
  }
} else if (parent !== window && (mode === "run" || mode === "complete")) {
  const script = mode === "run" ? "./python.worker.js" : "./python.completar.worker.js";
  try {
    const worker = new Worker(new URL(script, import.meta.url), { type: "module" });
    worker.onmessage = ({ data }: MessageEvent<WorkerMessage>) => send(data);
    worker.onerror = () => send({ tipo: "fallo_carga" });
    addEventListener("message", (event: MessageEvent<FrameRequest | null>) => {
      if (event.origin !== appOrigin.origin || event.source !== parent) return;
      if (event.data?.tipo === "peticion") worker.postMessage(event.data.payload);
    });
  } catch (error) {
    send({ tipo: "fallo_carga", mensaje: String(error) });
  }
}
