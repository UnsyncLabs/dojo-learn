// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// AI chat for challenges and the reader's practice desk.
// Chat history lives in localStorage. Recent messages are sent with each request.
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

const MAX_GUARDADOS = 60;   // mensajes por conversación en localStorage

export class Chat {
  private lista: HTMLElement;
  private entrada: HTMLTextAreaElement;
  private boton: HTMLButtonElement;
  private enviar: Send;
  private beforeSend?: () => boolean;
  private replyClass?: () => string | undefined;
  private math?: () => boolean;
  private clave: string | null = null;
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
    try {
      this.mensajes = JSON.parse(localStorage.getItem("dojo:" + clave) || "[]");
    } catch {
      this.mensajes = [];
    }
    this.pintar();
  }

  guardar() {
    if (!this.clave) return;
    try {
      localStorage.setItem("dojo:" + this.clave, JSON.stringify(this.mensajes.slice(-MAX_GUARDADOS)));
    } catch { /* sin guardado */ }
  }

  vaciar() {
    this.mensajes = [];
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
        try {
          const otros: ChatLine[] = JSON.parse(localStorage.getItem("dojo:" + clave) || "[]");
          otros.push({ rol: "alumno", texto, etiqueta: opciones.etiqueta }, nuevo);
          localStorage.setItem("dojo:" + clave, JSON.stringify(otros.slice(-MAX_GUARDADOS)));
        } catch { /* sin guardado */ }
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
