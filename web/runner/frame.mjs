// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

const appOrigin = new URL(location.href);
appOrigin.hostname = "127.0.0.1";
const mode = location.hash.slice(1);
const send = (payload) => parent.postMessage(payload, appOrigin.origin);

if (parent !== window && (mode === "run" || mode === "complete")) {
  const script = mode === "run" ? "./python.worker.mjs" : "./python.completar.worker.mjs";
  try {
    const worker = new Worker(new URL(script, import.meta.url), { type: "module" });
    worker.onmessage = ({ data }) => send(data);
    worker.onerror = () => send({ tipo: "fallo_carga" });
    addEventListener("message", (event) => {
      if (event.origin !== appOrigin.origin || event.source !== parent) return;
      if (event.data?.tipo === "peticion") worker.postMessage(event.data.payload);
    });
  } catch (error) {
    send({ tipo: "fallo_carga", mensaje: String(error) });
  }
}
