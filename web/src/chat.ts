// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// AI chat for challenges and the reader's practice desk.
// Chat history is kept by the Dojo server (store.ts). Recent messages are sent with each request.
//
//   const chat = new Chat({ lista, entrada, boton, enviar })
//   chat.abrir(clave)              carga y pinta la conversación guardada con esa clave
//   await chat.mandar(texto, { etiqueta, clase, enviar })   mensaje del alumno + respuesta
//   chat.vaciar()                  empieza una conversación nueva
//
// enviar(texto, historial) devuelve la respuesta del proveedor (texto). historial
// son los mensajes anteriores [{ rol: "alumno" | "claude", texto }].

import { errorMessage, t, type MessageValues } from "./i18n.js";
import { aHtml } from "./markdown.js";
import { fits, MAX_STORED_CHARS, store } from "./store.js";

type Label = string | { key: string; values?: MessageValues };
interface ChatLine {
  rol: "alumno" | "claude";
  texto: string;
  etiqueta?: Label;
  clase?: string;
}
type Send = (text: string, history: Pick<ChatLine, "rol" | "texto">[]) => Promise<string>;
interface ChatOptions {
  lista: HTMLElement;
  entrada: HTMLTextAreaElement;
  boton: HTMLButtonElement;
  enviar: Send;
  beforeSend?: () => boolean;
  // Class for the reply when the call gives none (keeps a guided reading going).
  replyClass?: () => string | undefined;
  // Draw LaTeX formulas in replies (study routes).
  math?: () => boolean;
}

const MAX_GUARDADOS = 60;   // mensajes por conversación guardada

function parse(text: string | null): ChatLine[] {
  try {
    const lines: unknown = JSON.parse(text || "[]");
    return Array.isArray(lines) ? lines.filter((line) => line && typeof line.texto === "string") : [];
  } catch {
    return [];
  }
}

// The last messages that fit in one save. A single message too long for it is
// shortened rather than dropped.
// trimmed: older messages were left out, or one message was shortened, to fit.
function serialize(lines: ChatLine[]): { text: string; trimmed: boolean } {
  let kept = lines.slice(-MAX_GUARDADOS);
  let text = JSON.stringify(kept);
  while (kept.length > 1 && !fits(text)) {
    kept = kept.slice(1);
    text = JSON.stringify(kept);
  }
  if (kept.length === 1 && !fits(text)) {
    const [only] = kept;
    let size = Math.floor(MAX_STORED_CHARS / 4);
    do {
      text = JSON.stringify([{ ...only, texto: only.texto.slice(0, size) + " …" }]);
      size = Math.floor(size / 2);
    } while (!fits(text) && size > 100);
    return { text, trimmed: true };
  }
  return { text, trimmed: kept.length < lines.length };
}

const trimmedChats = new Set<string>();   // conversations kept shorter than written (this page load)

export class Chat {
  private lista: HTMLElement;
  private entrada: HTMLTextAreaElement;
  private boton: HTMLButtonElement;
  private enviar: Send;
  private beforeSend?: () => boolean;
  private replyClass?: () => string | undefined;
  private math?: () => boolean;
  private clave: string | null = null;
  private cargado = true;   // false while the saved conversation is on its way
  mensajes: ChatLine[] = [];
  ocupado = false;

  constructor({ lista, entrada, boton, enviar, beforeSend, replyClass, math }: ChatOptions) {
    this.lista = lista;
    this.entrada = entrada;
    this.boton = boton;
    this.enviar = enviar;
    this.beforeSend = beforeSend;
    this.replyClass = replyClass;
    this.math = math;

    this.boton.onclick = () => this.mandarEntrada();
    // Enter manda, Shift+Enter hace salto de línea (como en cualquier chat).
    this.entrada.onkeydown = (e) => {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        this.mandarEntrada();
      }
    };
  }

  abrir(clave: string) {
    this.clave = clave;
    this.cargado = store.known(clave);
    this.mensajes = this.cargado ? parse(store.read(clave)) : [];
    this.pintar();
    if (this.cargado) return;
    // Messages written before the saved ones arrive go after them. If the saved
    // conversation cannot be read, nothing is saved over it: it is tried again,
    // and until then new messages stay on screen only.
    const done = (saved: ChatLine[]) => {
      if (this.clave !== clave || this.cargado) return;
      this.cargado = true;
      const added = this.mensajes.length;
      this.mensajes = [...saved, ...this.mensajes];
      if (added) this.guardar();
      this.pintar();
    };
    let failures = 0;
    const attempt = () => {
      store.load(clave).then((text) => done(parse(text)), () => {
        if (this.clave !== clave || this.cargado) return;
        if (++failures === 3) this.aviso(t("chatHistoryUnavailable"));
        setTimeout(attempt, failures < 3 ? 2000 : 15000);
      });
    };
    attempt();
  }

  guardar() {
    // Saving before the old conversation arrived would overwrite it.
    if (!this.clave || !this.cargado) return;
    const { text, trimmed } = serialize(this.mensajes);
    store.write(this.clave, text);
    if (trimmed) trimmedChats.add(this.clave);
  }

  vaciar() {
    this.mensajes = [];
    this.cargado = true;   // a new conversation: the old one, if still loading, is not wanted
    this.guardar();
    this.pintar();
    this.entrada.focus();
  }

  pintar() {
    this.lista.replaceChildren();
    if (!this.mensajes.length) {
      const vacio = document.createElement("p");
      vacio.className = "chat-vacio nota";
      vacio.textContent = t("chatIntro");
      this.lista.append(vacio);
    }
    for (const m of this.mensajes) this.lista.append(this.burbuja(m));
    if (this.clave && trimmedChats.has(this.clave)) this.aviso(t("chatTrimmed", { count: MAX_GUARDADOS }));
    this.bajar();
  }

  burbuja(m: ChatLine) {
    const div = document.createElement("div");
    div.className = `msg msg-${m.rol}` + (m.clase ? " " + m.clase : "");
    if (m.etiqueta) {
      const small = document.createElement("small");
      small.textContent = typeof m.etiqueta === "string" ? m.etiqueta : t(m.etiqueta.key, m.etiqueta.values);
      div.append(small);
    }
    const cuerpo = document.createElement("div");
    cuerpo.className = "msg-texto";
    // El proveedor puede mandar `código` o un bloque corto; aHtml escapa todo el HTML.
    if (m.rol === "claude") cuerpo.innerHTML = aHtml(m.texto, { math: this.math?.() ?? false });
    else cuerpo.textContent = m.texto;
    div.append(cuerpo);
    return div;
  }

  // A note under the conversation (not saved).
  aviso(texto: string) {
    const note = document.createElement("p");
    note.className = "nota chat-aviso";
    note.textContent = texto;
    this.lista.append(note);
    this.bajar();
  }

  bajar() {
    this.lista.scrollTop = this.lista.scrollHeight;
  }

  mandarEntrada() {
    const texto = this.entrada.value.trim();
    if ((this.beforeSend && !this.beforeSend()) || !texto) return;
    this.mandar(texto);
  }

  // opciones.enviar sustituye a la función de envío normal (para Revisar).
  async mandar(texto: string, opciones: { etiqueta?: Label; clase?: string; enviar?: Send } = {}) {
    if (this.ocupado || !this.clave) return false;
    this.ocupado = true;
    this.boton.disabled = true;
    const clase = opciones.clase ?? this.replyClass?.();
    const historial = this.mensajes.map(({ rol, texto }) => ({ rol, texto }));
    const clave = this.clave;
    this.mensajes.push({ rol: "alumno", texto, etiqueta: opciones.etiqueta });
    this.entrada.value = "";
    this.pintar();
    const pensando = this.burbuja({ rol: "claude", texto: "", etiqueta: { key: "thinking" }, clase: "pensando" });
    this.lista.append(pensando);
    this.bajar();
    try {
      const respuesta = await (opciones.enviar || this.enviar)(texto, historial);
      const nuevo: ChatLine = { rol: "claude", texto: respuesta, clase };
      if (this.clave !== clave) {
        // Cambió de reto mientras la IA pensaba: la respuesta va a su conversación.
        // If that conversation cannot be read, the reply is not saved over it.
        let saved: ChatLine[] | null = null;
        for (let tries = 0; tries < 5 && !saved; tries++) {
          if (tries) await new Promise((resolve) => setTimeout(resolve, 3000));
          saved = await store.load(clave).then((text) => parse(text), () => null);
        }
        if (saved) {
          saved.push({ rol: "alumno", texto, etiqueta: opciones.etiqueta }, nuevo);
          const { text, trimmed } = serialize(saved);
          store.write(clave, text);
          if (trimmed) trimmedChats.add(clave);
        }
        return true;
      }
      this.mensajes.push(nuevo);
      this.guardar();
      this.pintar();
      return true;
    } catch (e) {
      if (this.clave !== clave) return false;
      // El mensaje fallido no se guarda: vuelve a la caja para reintentar.
      this.mensajes.pop();
      this.pintar();
      this.entrada.value = opciones.etiqueta ? "" : texto;
      const error = this.burbuja({ rol: "claude", texto: errorMessage(e) || String(e), etiqueta: { key: "error" }, clase: "mal" });
      this.lista.append(error);
      this.bajar();
      return false;
    } finally {
      this.ocupado = false;
      this.boton.disabled = false;
    }
  }
}
