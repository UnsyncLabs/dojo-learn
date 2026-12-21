// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
//
// Lógica de la página. Tres vistas:
// - Mapa: la ruta de aprendizaje (unidades, estado, retos, puntos débiles).
// - Lector: el libro a la izquierda y una mesa de práctica a la derecha, con un
//   botón para pedir un reto nuevo sobre la sección que estás leyendo.
// - Práctica: un reto estilo Coddy (enunciado, editor, Run, casos, IA).
// La URL guarda dónde estás: #inicio, #mapa, #leer=<unidad> o #reto=<id>.

import { comparar } from "./comparar.js";
import { aHtml, enLinea } from "./markdown.js";
import { renderExercises, type StudyExercise } from "./study-practice.js";
import { browserLanguage, deskInputLabel, errorMessage, loadMessages, localizedError, setMessages, t, translatePage } from "./i18n.js";
import { isShortcutHelp, nextUnit, showWelcome } from "./navigation.js";
import { AIWizard, aiRecipients, type SettingsSection } from "./ai-wizard.js";
import { Chat } from "./chat.js";
import { startStore, store } from "./store.js";
import { Review } from "./review.js";
import { Drafts } from "./borradores.js";
import { splitter } from "./divisores.js";
import { LockedLines } from "./locked-lines.js";
import { ambient } from "./ambiente.js";
import { LanguageManager, type LanguageStatus } from "./language-manager.js";
import { extractPdf, pdfUpload } from "./pdf-reader.js";
import { PdfViewHost } from "./pdf-view-host.js";
import { walkthrough } from "./recorrido.js";
import { crearCompletador, crearRunner } from "./runners/index.js";
import { InteractiveConsole, type ConsoleBackend } from "./consola.js";
import { pollTerminalCheck, runCases } from "./terminal-check.js";

import type {
  AIStatus, ApiOptions, BookChapter, BookSection, Challenge, ChallengeSummary, Environment,
  Lesson, Profile, RouteMap, RouteSummary, Routes, Status, Unit, UnitChallenge,
} from "./types/api.js";
import type { DojoElements } from "./types/dom.js";
import type { LanguageRunner, PdfHighlight, RunnerStatus, RunResult } from "./types/runner.js";

// Each view change adds a history entry so the back and forward buttons (mouse,
// keyboard or browser) move between views. Restoring a view from history replaces it.
let restoringHash = false;
function setHash(hash: string) {
  if (location.hash === hash) return;
  if (restoringHash) history.replaceState(null, "", hash);
  else history.pushState(null, "", hash);
}
import type { Completador, Runner as PythonRunner } from "./runners/python.js";

type View = "vacia" | "mapa" | "practica" | "lector";
type Result = RunResult & { comparacion: ReturnType<typeof comparar> };
type ReadingSection = BookSection | { titulo: string; heading: HTMLHeadingElement };

interface Reading {
  unidad: number;
  secciones: ReadingSection[];
  indice: number | null;
  oldKey: string;
  mode?: "pdf" | "book" | "lesson" | "empty";
  chapterUrl?: string;
  viewer?: boolean;
  ultimo?: { entrada: string; salida: string; error: string };
}

// IDs used here are declared in index.html.
function $<K extends string>(id: K): K extends keyof DojoElements ? DojoElements[K] : HTMLElement {
  return document.getElementById(id) as K extends keyof DojoElements ? DojoElements[K] : HTMLElement;
}
const elapsed = (start: number) => Math.round((Date.now() - start) / 1000);
const UNIT_STATES = ["pendiente", "en_curso", "hecha"];
let language: string | undefined;

// Preferences live on the server (see store.ts); the browser copy is only read
// once for drafts an older Dojo kept there.
store.onEvicted = (count) => { $("aviso-almacen").textContent = t("storeEvicted", { count }); };
await startStore();
const guardado = {
  leer: (clave: string) => store.read(clave),
  escribir: (clave: string, valor: string) => store.write(clave, valor),
  borrar: (clave: string) => store.remove(clave),
};
const oldBrowserDrafts = {
  leer(clave: string) { try { return localStorage.getItem("dojo:" + clave); } catch { return null; } },
  escribir(clave: string, valor: string) { try { localStorage.setItem("dojo:" + clave, valor); } catch { /* sin guardado */ } },
  borrar(clave: string) { try { localStorage.removeItem("dojo:" + clave); } catch { /* sin guardado */ } },
};

// ---------- Llamadas a la API ----------
const aiActions = new Set([
  "/api/ayuda", "/api/ayuda-libre", "/api/explicar", "/api/revisar", "/api/generar",
  "/api/rutas/ia", "/api/rutas/libro", "/api/rutas/libro/pdf", "/api/ia/probar",
]);
let aiNoticeTimer: number | undefined;

async function api<T = unknown>(ruta: string,
  { metodo = "GET", cuerpo, crudo, tipo, keepalive = false }: ApiOptions = {}): Promise<T> {
  const opciones: RequestInit & { headers: Record<string, string> } = { method: metodo, headers: {}, keepalive };
  if (crudo !== undefined) {
    opciones.body = crudo;
    opciones.headers["Content-Type"] = tipo || "application/octet-stream";
  } else if (cuerpo !== undefined) {
    opciones.body = JSON.stringify(cuerpo);
    opciones.headers["Content-Type"] = "application/json";
  }
  const url = new URL(ruta, location.origin);
  if (language) url.searchParams.set("lang", language);
  const respuesta = await fetch(url, opciones);
  const datos: unknown = await respuesta.json().catch(() => ({}));
  const bookExercises = /^\/api\/rutas\/[^/]+\/unidades\/\d+\/ejercicios$/.test(url.pathname);
  if (metodo === "POST" && (aiActions.has(url.pathname) || bookExercises)) {
    const notice = url.pathname === "/api/ia/probar" ? null : respuesta.headers.get("X-Dojo-AI-Notice");
    const status = $("aviso-ia");
    clearTimeout(aiNoticeTimer);
    status.textContent = notice ? decodeURIComponent(notice) : "";
    status.hidden = !status.textContent;
    if (notice) {
      aiNoticeTimer = window.setTimeout(() => {
        status.hidden = true;
        status.textContent = "";
      }, 5000);
    }
  }
  if (!respuesta.ok) {
    const detail = datos as { detail?: string; codigo?: string } | null;
    throw Object.assign(new Error(detail?.detail || t("apiStatus", { status: respuesta.status })),
      { code: detail?.codigo });
  }
  return datos as T;
}

const draftErrors = new Set<string>();
function paintDraftStatus() {
  $("estado-borrador").textContent = draftErrors.size ? t("draftSaveFailed") : "";
}
const drafts = new Drafts(api, oldBrowserDrafts, (key, error) => {
  if (error) draftErrors.add(key);
  else draftErrors.delete(key);
  paintDraftStatus();
});
let challengeDraft: string | null = null;
let deskDraft: string | null = null;
let viewRequest = 0;
let routeRequest = 0;
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "hidden") drafts.flushAll();
});
window.addEventListener("pagehide", () => drafts.flushAll());
window.addEventListener("dojo-flush-drafts", () => {
  editor.setOption("readOnly", true);
  editorMesa.setOption("readOnly", true);
  $("mesa-entrada").readOnly = true;
  drafts.flushAll();
});

// ---------- Optional AI ----------
let ai: AIStatus = { proveedor: null, disponible: false, motivo: "sin_proveedor" };
const aiButtons = ["btn-reto-seccion", "btn-mesa-ayuda", "btn-revisar",
                   "btn-ayuda", "btn-pista", "btn-explicar", "btn-chat-enviar"];
const aiLabel = (key: string) => t(ai.disponible ? key : "aiSetup");

function renderAIButtons() {
  for (const id of aiButtons) {
    const button = $(id);
    const label = button.querySelector<HTMLElement>("[data-i18n]") || button;
    // Keep each button's own name so several AI buttons never read the same;
    // without AI the tooltip says that clicking opens the AI setup.
    label.textContent = t(label.dataset.i18n);
    button.title = ai.disponible ? "" : t("aiSetup");
  }
  $("btn-revisar").disabled = ai.disponible && editor.getValue() !== codigoAprobado;
  $("btn-revisar").title = aiLabel("reviewWhen");
  $("practica-ia").hidden = ai.disponible || !mapa?.con_retos;
  $("lector-ia").hidden = ai.disponible || !mapa?.con_retos;
  $("ruta-pdf-privacidad").hidden = pickedBookFormat() !== "pdf";
  $("ruta-pdf-privacidad").textContent = ai.disponible
    ? t("pdfProviderDisclosure", { providers: aiRecipients(ai) })
    : t("pdfProviderRequired");
}

async function refreshAI() {
  ai = (await api<Status>("/api/estado")).ia;
  renderAIButtons();
}

const wizard = new AIWizard(api, () => ai, async () => {
  await refreshAI();
  if (currentView === "vacia") await refreshEnvironment();
});

function openSettings(section?: SettingsSection) {
  wizard.open(section);
  void languageManager.refresh();
}

const terminalDialog = $("dialogo-ia");
const terminalConnect = $("terminal-connect");
const terminalToken = $("terminal-token");
const terminalPairing = $("terminal-pairing");
const terminalStatus = $("terminal-status");
const terminalInstall = $("terminal-install");
const terminalRemove = $("terminal-remove");
const terminalCommand = $("terminal-command");
interface TerminalCommandStatus {
  instalable: boolean;
  instalado: boolean;
  comando: string;
}
let pairingRequest = 0;

async function configureTerminalCommand(method: "GET" | "POST" | "DELETE", request = pairingRequest) {
  terminalInstall.disabled = terminalRemove.disabled = true;
  terminalStatus.hidden = true;
  try {
    const status = await api<TerminalCommandStatus | null>("/api/terminal-ui/comando", { metodo: method });
    if (request !== pairingRequest || !terminalDialog.open) return;
    terminalInstall.hidden = !status?.instalable || status.instalado;
    terminalRemove.hidden = !status?.instalado;
    terminalCommand.value = status?.comando ?? "";
    terminalCommand.closest("label")!.hidden = !status?.comando;
    if (status?.instalado && status.comando) {
      terminalStatus.textContent = t("terminalUseFullPath");
      terminalStatus.hidden = false;
    } else if (method !== "GET") {
      terminalStatus.textContent = t(method === "POST" ? "terminalInstalled" : "terminalRemoved");
      terminalStatus.hidden = false;
    }
  } catch (error) {
    if (request !== pairingRequest || !terminalDialog.open) return;
    terminalStatus.textContent = errorMessage(error);
    terminalStatus.hidden = false;
  } finally {
    if (request === pairingRequest) terminalInstall.disabled = terminalRemove.disabled = false;
  }
}

terminalInstall.onclick = () => configureTerminalCommand("POST");
terminalRemove.onclick = () => configureTerminalCommand("DELETE");
terminalDialog.addEventListener("close", () => {
  pairingRequest += 1;
  terminalConnect.disabled = false;
  terminalToken.value = "";
  terminalPairing.hidden = true;
  terminalStatus.hidden = true;
  terminalInstall.hidden = terminalRemove.hidden = true;
  terminalCommand.closest("label")!.hidden = true;
});
terminalConnect.onclick = async () => {
  const request = ++pairingRequest;
  terminalConnect.disabled = true;
  terminalStatus.hidden = true;
  try {
    const { token } = await api<{ token: string }>("/api/terminal", { metodo: "POST" });
    if (request !== pairingRequest || !terminalDialog.open) return;
    terminalToken.value = token;
    terminalPairing.hidden = false;
    terminalToken.focus();
    await configureTerminalCommand("GET", request);
  } catch (error) {
    if (request !== pairingRequest || !terminalDialog.open) return;
    terminalPairing.hidden = true;
    terminalStatus.textContent = errorMessage(error);
    terminalStatus.hidden = false;
  } finally {
    if (request === pairingRequest) terminalConnect.disabled = false;
  }
};

function requireAI() {
  if (ai.disponible) return true;
  openSettings("ai");
  return false;
}

// ---------- Estado ----------
let rutas: RouteSummary[] = [];           // lista corta de rutas
let rutaId: string | null = null;        // ruta activa
let mapa: RouteMap | null = null;          // la ruta activa completa (unidades, estado, retos)
let retos: ChallengeSummary[] = [];           // retos de la ruta activa (lista corta)
let reto: Challenge | null = null;          // reto abierto (sin solución)
let resultados: Result[] | null = null;    // un resultado por caso del último Run (o null)
let casoVisto = 0;        // índice del caso que se muestra abajo
let codigoAprobado: string | null = null; // código que pasó todos los casos (para Revisar)
let runner: LanguageRunner | null = null;        // runner del lenguaje de la ruta
let completador: Completador | null = null;   // autocompletado del lenguaje (Jedi en Python)
let lenguajeRunner: string | null = null;
let runnerVersion = 0;
let runnerPending: Promise<void> | undefined;
let environment: Environment | "error" | undefined;
let environmentRequest = 0;
let corriendo = false;    // hay un Run en marcha
let currentView: View | null = null;
const animationNotice = $("aviso-animaciones");
let animationNoticeShown = guardado.leer("ambient-notice") === "yes";
const renderAmbient = ambient($("ambiente"), () => {
  if (animationNoticeShown) return;
  animationNoticeShown = true;
  guardado.escribir("ambient-notice", "yes");
  animationNotice.hidden = false;
  animationNotice.dataset.i18n = "animationsAdapted";
  animationNotice.textContent = t("animationsAdapted");
});
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
let animations = true;
let lightStart = false;  // animations off by default on a modest computer
let runnerStatus: Parameters<RunnerStatus> = ["", ""];
let lector: Reading | null = null;        // { unidad, secciones, indice } del capítulo abierto en el lector

// ---------- Vistas ----------
function mostrarVista(nombre: View) {
  if (currentView !== nombre) drafts.flushAll();
  currentView = nombre;
  $("vista-mapa").hidden = nombre !== "mapa";
  $("vista-practica").hidden = nombre !== "practica";
  $("vista-vacia").hidden = nombre !== "vacia";
  $("vista-lector").hidden = nombre !== "lector";
  placeConsole();
  syncAnimations();

  for (const [view, id] of Object.entries({ vacia: "btn-inicio", mapa: "btn-mapa", practica: "btn-practicar", lector: "btn-leer" })) {
    if (view === nombre) $(id).setAttribute("aria-current", "page");
    else $(id).removeAttribute("aria-current");
  }
  if (nombre !== "vacia") guardado.escribir("visited", "yes");
  if (nombre === "practica" && reto?.ruta === rutaId) {
    for (const divider of practiceSplitters) divider.refit();
    editor.refresh();
  }
  if (nombre === "lector") editorMesa.refresh();
}

// ---------- Editor ----------
const editor = CodeMirror.fromTextArea($("editor"), {
  mode: "python",
  theme: "material-darker",
  lineNumbers: true,
  indentUnit: 4,
  tabSize: 4,
  matchBrackets: true,
  extraKeys: {
    // Tab mete 4 espacios (Python no quiere tabuladores mezclados).
    Tab: (cm) => cm.somethingSelected() ? cm.indentSelection("add") : cm.replaceSelection("    ", "end"),
    "Shift-Tab": (cm) => cm.indentSelection("subtract"),
    Esc: () => $("btn-reiniciar").focus(),
    "Ctrl-Enter": () => ejecutar(),
    "Ctrl-Space": (cm) => sugerir(cm),
  },
});
const lockedLines = new LockedLines(editor);

// Practice panels: the user drags the dividers to give the statement, the
// editor or the results more room. Sizes are kept between visits.
const practiceView = $("vista-practica");
const practiceSplitters = [splitter($("divisor-practica"), {
  target: practiceView, property: "--ancho-enunciado", axis: "x",
  origin: () => practiceView.getBoundingClientRect().left,
  min: () => 260,
  max: () => practiceView.getBoundingClientRect().width - 380,
  fallback: () => practiceView.getBoundingClientRect().width * 0.4,
  read: () => guardado.leer("practice-statement-width"),
  write: (value) => value === null ? guardado.borrar("practice-statement-width") : guardado.escribir("practice-statement-width", value),
  changed: () => editor.refresh(),
}), splitter($("divisor-editor"), {
  target: practiceView, property: "--alto-editor", axis: "y",
  origin: () => editor.getWrapperElement().getBoundingClientRect().top,
  min: () => 120,
  max: () => practiceView.getBoundingClientRect().bottom - editor.getWrapperElement().getBoundingClientRect().top - 160,
  fallback: () => editor.getWrapperElement().getBoundingClientRect().height,
  read: () => guardado.leer("practice-editor-height"),
  write: (value) => value === null ? guardado.borrar("practice-editor-height") : guardado.escribir("practice-editor-height", value),
  changed: () => editor.refresh(),
})];
editor.on("change", () => {
  if (challengeDraft) drafts.queue(challengeDraft, { codigo: editor.getValue(), entrada: lockedLines.draftMetadata() });
  // Revisar sólo vale para el código exacto que pasó los casos.
  $("btn-revisar").disabled = ai.disponible && editor.getValue() !== codigoAprobado;
});

// Editor de la mesa de práctica del lector: borrador libre por unidad.
const editorMesa = CodeMirror.fromTextArea($("editor-mesa"), {
  mode: "python",
  theme: "material-darker",
  lineNumbers: true,
  indentUnit: 4,
  tabSize: 4,
  matchBrackets: true,
  extraKeys: {
    Tab: (cm) => cm.somethingSelected() ? cm.indentSelection("add") : cm.replaceSelection("    ", "end"),
    "Shift-Tab": (cm) => cm.indentSelection("subtract"),
    Esc: () => $("mesa-entrada").focus(),
    "Ctrl-Enter": () => ejecutarMesa(),
    "Ctrl-Space": (cm) => sugerir(cm),
  },
});
function saveDesk() {
  if (deskDraft) drafts.queue(deskDraft, { codigo: editorMesa.getValue(), entrada: $("mesa-entrada").value });
}
editorMesa.on("change", saveDesk);
$("mesa-entrada").oninput = saveDesk;

// ---------- Autocompletado ----------
// Jedi (en un worker con Pyodide) propone nombres como VS Code: métodos de una
// lista tras "spam.", variables tuyas, funciones integradas. Sale solo al
// escribir un punto o dos letras; Ctrl+Espacio lo abre a mano.
let autocompletar = guardado.leer("autocompletar") !== "no";

const autocompleteButtons = ["btn-autocompletar", "btn-mesa-autocompletar"].map($);

function pintarBotonAutocompletar() {
  for (const button of autocompleteButtons) {
    button.setAttribute("aria-pressed", String(autocompletar));
    button.title = t(autocompletar ? "autocompleteOn" : "autocompleteOff");
  }
}

const ICONOS_TIPO: Partial<Record<string, string>> = { function: "ƒ", class: "C", module: "M", instance: "v",
  keyword: "k", statement: "v", param: "p", property: "p", path: "/" };

async function pistasJedi(cm: DojoEditor, callback: HintCallback) {
  if (!completador) return callback(null);
  const cursor = cm.getCursor();
  const lista = await completador.completar(cm.getValue(), cursor.line + 1, cursor.ch);
  // Si el cursor se movió mientras Jedi pensaba, la respuesta ya no vale.
  const ahora = cm.getCursor();
  if (!lista.length || ahora.line !== cursor.line || ahora.ch !== cursor.ch) return callback(null);
  const escrito = lista[0].nombre.length - lista[0].resto.length;
  callback({
    from: CodeMirror.Pos(cursor.line, cursor.ch - escrito),
    to: cursor,
    list: lista.map((c) => ({
      text: c.nombre,
      render(elemento) {
        const icono = document.createElement("span");
        icono.className = "pista-icono pista-" + c.tipo;
        icono.textContent = ICONOS_TIPO[c.tipo] || "·";
        const nombre = document.createElement("span");
        nombre.textContent = c.nombre;
        elemento.append(icono, nombre);
        if (c.firma) {
          const firma = document.createElement("span");
          firma.className = "pista-firma";
          // La firma empieza por el nombre: se quita para no repetirlo.
          firma.textContent = c.firma.startsWith(c.nombre) ? c.firma.slice(c.nombre.length) : c.firma;
          elemento.title = c.firma;
          elemento.append(firma);
        }
      },
    })),
  });
}
pistasJedi.async = true;

function sugerir(cm: DojoEditor) {
  if (!completador) return;
  cm.showHint({ hint: pistasJedi, completeSingle: false });
}

function alEscribir(cm: DojoEditor, cambio: EditorChange) {
  if (!autocompletar || !completador || cm.state.completionActive) return;
  if (cambio.origin !== "+input" || cambio.text.length !== 1) return;
  const tecla = cambio.text[0].slice(-1);
  const token = cm.getTokenAt(cm.getCursor());
  if (/comment|string/.test(token.type || "")) return;   // no molestar en textos
  if (tecla === ".") return sugerir(cm);
  // Dos letras seguidas de un nombre: "pr" ya sugiere print.
  const antes = cm.getLine(cm.getCursor().line).slice(0, cm.getCursor().ch);
  if (/[A-Za-z_]\w$/.test(antes) && !/\w\w\w$/.test(antes)) sugerir(cm);
}
editor.on("inputRead", alEscribir);
editorMesa.on("inputRead", alEscribir);

for (const button of autocompleteButtons) {
  button.onclick = () => {
    autocompletar = !autocompletar;
    guardado.escribir("autocompletar", autocompletar ? "si" : "no");
    pintarBotonAutocompletar();
  };
}

// ---------- Consola interactiva de Python (>>>) ----------
// Sólo el runner de Python tiene consola; los demás lenguajes no la muestran.
function consoleBackend(): ConsoleBackend | null {
  if (lenguajeRunner !== "python" || !runner?.listo || !("consola" in runner)) return null;
  return runner as LanguageRunner & ConsoleBackend;
}

let consolaCorriendo = false;
const consola = new InteractiveConsole($("consola-registro"), $("consola-entrada"), $("consola-prompt"),
  consoleBackend, (running) => {
    consolaCorriendo = running;
    corriendo = running;
    updateRunControls();
  }, () => corriendo && !consolaCorriendo);

function setDeskMode(mode: "programa" | "consola") {
  for (const [name, tab] of [["programa", $("mesa-modo-programa")], ["consola", $("mesa-modo-consola")]] as const) {
    const active = name === mode;
    tab.classList.toggle("activa", active);
    tab.setAttribute("aria-selected", String(active));
    tab.tabIndex = active ? 0 : -1;
  }
  $("mesa-programa").hidden = mode !== "programa";
  $("mesa-consola").hidden = mode !== "consola";
  if (mode === "programa") editorMesa.refresh();
}

for (const [mode, id] of [["programa", "mesa-modo-programa"], ["consola", "mesa-modo-consola"]] as const) {
  $(id).onclick = () => {
    setDeskMode(mode);
    if (mode === "consola") $("consola-entrada").focus();
  };
}
$("mesa-modos").addEventListener("keydown", (event) => {
  if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
  event.preventDefault();
  const next = $("mesa-modo-programa").getAttribute("aria-selected") === "true" ? "consola" : "programa";
  setDeskMode(next);
  $(next === "consola" ? "mesa-modo-consola" : "mesa-modo-programa").focus();
});
$("btn-consola-limpiar").onclick = () => {
  consola.clear();
  $("consola-entrada").focus();
};
$("btn-consola-reiniciar").onclick = () => void consola.restart();

// The same console (log, history and variables) serves Read and Practice:
// its block moves to the view that is open, so only one copy exists.
function placeConsole() {
  const host = currentView === "practica" ? $("panel-consola") : $("mesa-consola");
  const ui = $("consola-ui");
  if (ui.parentElement === host) return;
  host.append(ui);
  $("consola-registro").scrollTop = $("consola-registro").scrollHeight;
}

// ---------- Runner del lenguaje ----------
function updateRunControls() {
  for (const id of ["btn-run", "btn-mesa-run"] as const) $(id).disabled = !runner?.listo || corriendo;
  consola.refresh();
  for (const id of ["btn-reintentar", "btn-mesa-reintentar"] as const) {
    const downloadable = runnerStatus[1] === "downloadable";
    $(id).hidden = !lenguajeRunner || (!downloadable && runnerStatus[1] !== "mal");
    $(id).disabled = corriendo;
    $(id).querySelector("span")!.textContent = t(downloadable ? lenguajeRunner + "WasmDownload" : "retry");
  }
  for (const id of ["btn-cancelar-run", "btn-mesa-cancelar-run"] as const) {
    $(id).hidden = !corriendo || !runner?.cancelar;
  }
}

function setRunnerStatus(...[text, state, translate]: Parameters<RunnerStatus>) {
  runnerStatus = [text, state, translate];
  for (const id of ["estado-python", "estado-mesa-run"]) {
    const status = $(id);
    status.textContent = translate ? translate() : text;
    status.className = "estado-python " + state;
  }
  updateRunControls();
}

function prepararRunner(lenguaje: string | null, retry = false, reload = retry) {
  if (!reload && lenguaje === lenguajeRunner) return runnerPending;
  const version = ++runnerVersion;
  runner?.detener();
  completador?.detener();
  runner = null;
  completador = null;
  lenguajeRunner = lenguaje;
  const modes: Record<string, string> = { rust: "rust", cpp: "text/x-c++src", java: "text/x-java" };
  const mode = (lenguaje && modes[lenguaje]) || "python";
  editor.setOption("mode", mode);
  editorMesa.setOption("mode", mode);
  setRunnerStatus("", "");
  for (const button of autocompleteButtons) button.closest("details")!.hidden = lenguaje !== "python";
  $("mesa-modos").hidden = lenguaje !== "python";
  $("pestana-consola").hidden = lenguaje !== "python";
  if (lenguaje !== "python") {
    setDeskMode("programa");
    if (!$("panel-consola").hidden) mostrarPanel("panel-resultado");
  }
  runnerPending = lenguaje ? loadRunner(lenguaje, version, retry) : undefined;
  return runnerPending;
}

async function loadRunner(lenguaje: string, version: number, retry: boolean) {
  const onStatus: RunnerStatus = (...args) => {
    if (version === runnerVersion) setRunnerStatus(...args);
  };
  try {
    if (lenguaje === "python") {
      const status = await api<LanguageStatus>("/api/python-wasm");
      if (version !== runnerVersion) return;
      if (!status.disponible) {
        onStatus("", "downloadable", () => t("pythonWasmDownloadable"));
        return;
      }
    }
    const created = await crearRunner(lenguaje, onStatus, () => language, retry);
    if (version !== runnerVersion) { created?.detener(); return; }
    runner = created;
    if (!runner) onStatus("", "mal", () => t("noRunner", { language: lenguaje }));
    else updateRunControls();
    const completion = await crearCompletador(lenguaje);
    if (version === runnerVersion) completador = completion;
    else completion?.detener();
  } catch {
    onStatus("", "mal", () => t("runnerLoadFailed", { language: lenguaje }));
  }
}

async function retryRunner(event: MouseEvent) {
  const control = event.currentTarget;
  const status = (control as HTMLButtonElement).id === "btn-reintentar" ? $("estado-python") : $("estado-mesa-run");
  status.focus();
  if (runnerStatus[1] === "downloadable" && lenguajeRunner !== "rust") {
    const language = lenguajeRunner;
    if (await languageManager.offer(language) && language === lenguajeRunner && runnerStatus[1] === "downloadable") {
      await prepararRunner(language, false, true);
    }
    return;
  }
  await prepararRunner(lenguajeRunner, true);
}

// ---------- Bienvenida ----------
const languageManager = new LanguageManager(api, $("ajustes-lenguajes"),
  $("dialogo-descarga-lenguaje") as HTMLDialogElement, (changed) => {
    renderEnvironment();
    if (mapa) paintMapSource(mapa);
    if (reto) $("lenguaje-editor").textContent = languageManager.name(reto.lenguaje);
    if (changed) {
      void refreshEnvironment();
      if (changed === lenguajeRunner) void prepararRunner(changed, false, true);
    }
  });

function renderEnvironment() {
  const statusReport = environment;
  const available = statusReport !== undefined && statusReport !== "error";
  $("entorno-componentes").hidden = !available;
  $("entorno-estado").textContent = available ? ""
    : t(environment === "error" ? "environmentFailed" : "environmentLoading");
  if (!available) return;
  for (const key of ["python", "rust", "cpp", "java", "ia"] as const) {
    const status = $("entorno-" + key);
    const ok = statusReport[key] === "ok";
    status.textContent = key === "rust" && statusReport.rust_detalle
      ? statusReport.rust_detalle
      : t(ok ? "environmentReady" : key === "ia" ? "aiNotConfigured"
        : statusReport[key] === "descargable" ? "environmentDownload" : "environmentMissing");
    status.classList.toggle("ok", ok);
    if (key !== "ia") languageManager.renderWelcome(key, status);
  }
}

async function refreshEnvironment() {
  const request = ++environmentRequest;
  const status = await api<Environment>("/api/entorno" + languageManager.query).catch(() => "error" as const);
  if (request !== environmentRequest) return;
  environment = status;
  renderEnvironment();
}

function renderWelcome() {
  // Bundled starter routes, Python first, then the others in the server's order.
  const starters = rutas.filter((route) => route.id.endsWith("-start"))
    .sort((a, b) => Number(b.id === "python-start") - Number(a.id === "python-start"));
  const list = $("bienvenida-lista-rutas");
  list.replaceChildren(...starters.map((route) => {
    const button = document.createElement("button");
    button.className = "btn";
    button.append(Object.assign(document.createElement("span"), { textContent: route.titulo }));
    button.append(Object.assign(document.createElement("small"), {
      className: "nota",
      textContent: `${route.hechas} / ${route.unidades}`,
    }));
    button.onclick = () => elegirRuta(route.id);
    return button;
  }));
  $("bienvenida-rutas").hidden = !starters.length;
  // Bundled Python challenges provide a predictable first run without a compiler or AI.
  const canTry = rutas.some((route) => route.id === "python-start");
  $("btn-probar-reto").hidden = !canTry;
  $("bienvenida-sin-ia").hidden = !canTry;
  $("btn-vacia-nueva").hidden = rutas.length > 0;
  renderEnvironment();
}

function irABienvenida() {
  viewRequest++;
  setHash("#inicio");
  const focus = currentView !== null;
  document.title = "Dojo";
  renderWelcome();
  mostrarVista("vacia");
  if (focus) $("bienvenida-titulo").focus();
  void refreshEnvironment();
}

// ---------- Rutas y mapa ----------
async function cargarRutas() {
  const datos = await api<Routes>("/api/rutas");
  rutas = datos.rutas;
  const selector = $("selector-ruta");
  selector.replaceChildren();
  for (const r of rutas) {
    const o = document.createElement("option");
    o.value = r.id;
    o.textContent = `${r.titulo} (${r.hechas}/${r.unidades})`;
    selector.append(o);
  }
  selector.hidden = !rutas.length;
  if (rutaId) selector.value = rutaId;
  return datos.activa;
}

async function elegirRuta(id: string) {
  const request = ++viewRequest;
  $("selector-ruta").value = rutaId ?? "";
  const route = rutas.find((item) => item.id === id);
  if (await languageManager.offer(route?.lenguaje ?? null, () => request === viewRequest) && request === viewRequest) {
    await cambiarRuta(id);
  }
}

async function cambiarRuta(id: string, { vista = "mapa" }: { vista?: "mapa" | "ninguna" } = {}) {
  const request = ++routeRequest;
  const navigation = vista === "mapa" ? ++viewRequest : viewRequest;
  if (id !== rutaId) {
    drafts.flushAll();
    deskDraft = challengeDraft = null;
    lector = null;
    reto = null;
    mapa = null;
    updateNavigation();
    $("mapa-unidades").replaceChildren();
  }
  rutaId = id;
  $("selector-ruta").value = id;
  await api("/api/rutas/activa", { metodo: "POST", cuerpo: { ruta_id: id } });
  if (request !== routeRequest) return;
  await cargarMapa();
  if (request !== routeRequest) return;
  await cargarRetos();
  if (request !== routeRequest) return;
  renderAIButtons();
  updateNavigation();
  if (vista === "mapa" && navigation === viewRequest) irAlMapa();
}

async function cargarMapa() {
  if (!rutaId) return;
  const request = routeRequest;
  const data = await api<RouteMap>("/api/rutas/" + encodeURIComponent(rutaId));
  if (request !== routeRequest) return;
  mapa = data;
  pintarMapa(mapa);
  updateNavigation();
}

function updateNavigation() {
  $("btn-mapa").disabled = !mapa;
  $("btn-leer").disabled = !mapa?.unidades.length;
  $("btn-practicar").disabled = !mapa;
}

function irAlMapa() {
  if (!mapa) return;
  viewRequest++;
  setHash("#mapa");
  document.title = mapa.titulo + " · Dojo";
  mostrarVista("mapa");
  $("mapa-titulo").focus();
}

function paintMapSource(mapa: RouteMap) {
  const f = mapa.fuente || {};
  $("mapa-fuente").textContent = (f.tipo === "libro"
    ? t("sourceBook", { title: f.titulo || mapa.titulo })
    : f.tipo === "ejemplo" ? t("sourceExample") : t("sourceAi", { topic: f.tema ? ": " + f.tema : "" }))
    + (mapa.lenguaje ? t("sourceLanguage", { language: languageManager.name(mapa.lenguaje) }) : t("sourceNoLanguage"));
}

function pintarMapa(mapa: RouteMap) {
  $("mapa-titulo").textContent = mapa.titulo;
  $("mapa-descripcion").textContent = mapa.descripcion;
  paintMapSource(mapa);

  // Progress and "continue" count only the units inside the study goal.
  const goalUnits = unitsInGoal(mapa);
  const total = goalUnits.length;
  const hechas = goalUnits.filter((u) => u.estado === "hecha").length;
  const retosTotal = goalUnits.reduce((n, u) => n + u.retos.length, 0);
  const retosOk = goalUnits.reduce((n, u) => n + u.retos.filter((r) => r.aprobado).length, 0);
  paintGoal(mapa);
  paintReviewButton(mapa);
  $("mapa-progreso").max = total || 1;
  $("mapa-progreso").value = hechas;
  $("mapa-cuenta").textContent = t("mapCount", { done: hechas, total, passed: retosOk, challenges: retosTotal });
  const next = mapCurrentUnit(mapa);
  const currentIndex = next ? mapa.unidades.indexOf(next) : -1;
  const nextIndex = mapa.unidades.findIndex((unit, index) =>
    currentIndex !== -1 && index > currentIndex && unit.estado !== "hecha");
  $("btn-continuar").hidden = !next;
  $("mapa-seguir").textContent = t("followPath");
  $("mapa-pdf-falta").hidden = mapa.fuente?.tipo !== "libro" || mapa.tiene_libro;
  $("mapa-actual").textContent = next ? `${next.numero} · ${next.titulo}` : t("routeDone");
  $("mapa-resumen-unidad").innerHTML = next?.resumen ? enLinea(next.resumen) : "";
  const currentChallenge = next?.retos.find((challenge) => !challenge.aprobado);
  $("mapa-retos-actuales").replaceChildren(...(next?.retos ?? []).map((challenge) => {
    const state = challenge.aprobado ? "hecha" : challenge === currentChallenge ? "actual" : "";
    const chip = boton(challenge.titulo, `mapa-chip ${state}`, () => abrirReto(challenge.id));
    if (challenge.aprobado) {
      chip.textContent = "✓ " + challenge.titulo;
      chip.setAttribute("aria-label", t("completedChallenge", { title: challenge.titulo }));
    }
    if (state === "actual") chip.setAttribute("aria-current", "step");
    return chip;
  }));
  $("mapa-retos-actuales").hidden = !next?.retos.length;

  const debiles = $("mapa-debiles");
  debiles.replaceChildren();
  const d = mapa.debiles || { errores: [], temas: [] };
  for (const e of d.errores) debiles.append(chipDebil(`${e.tipo} ×${e.veces}`));
  for (const item of d.temas) debiles.append(chipDebil(t("topicFailures", { topic: item.tema, count: item.fallos })));
  if (!debiles.children.length) debiles.append(Object.assign(document.createElement("span"),
    { className: "nota", textContent: t("noWeakAreas") }));

  // Se recuerda qué unidades estaban abiertas para no cerrarlas al repintar.
  const unitCards = $("mapa-unidades").querySelectorAll<HTMLDetailsElement>(".unidad-caja");
  const abiertas = new Map([...unitCards]
    .map((item) => [item.dataset.numero, item.open]));
  const caja = $("mapa-unidades");
  caja.replaceChildren();
  const outside = mapa.unidades.length - goalUnits.length;
  const archive = document.createElement("details");
  archive.className = "fuera-meta";
  archive.open = $("mapa-unidades").dataset.archivoAbierto === "1";
  archive.ontoggle = () => { caja.dataset.archivoAbierto = archive.open ? "1" : ""; };
  archive.append(Object.assign(document.createElement("summary"), {
    textContent: t(outside === 1 ? "outsideGoalOne" : "outsideGoal", { count: outside }) }));
  let parte: string | null = null;
  mapa.unidades.forEach((u, index) => {
    const target = goalUnits.includes(u) ? caja : archive;
    if (u.parte && u.parte !== parte) {
      parte = u.parte;
      target.append(Object.assign(document.createElement("div"), { className: "parte", textContent: parte }));
    }
    const state = target === archive ? "pendiente" : u.estado === "hecha" ? "hecha" : u === next ? "actual"
      : index === nextIndex ? "siguiente" : "pendiente";
    target.append(tarjetaUnidad(mapa, u, abiertas.get(String(u.numero)) ?? false, state));
  });
  if (outside) caja.append(archive);
}

function unitsInGoal(map: RouteMap) {
  return map.meta === null || map.meta === undefined ? map.unidades
    : map.unidades.filter((unit) => unit.numero <= map.meta!);
}

// "Study up to chapter N": the rest of the route is archived below the map.
function paintGoal(map: RouteMap) {
  const select = $("mapa-meta");
  select.closest<HTMLElement>(".mapa-meta")!.hidden = map.unidades.length < 2;
  select.replaceChildren(new Option(t("routeGoalAll"), ""));
  for (const unit of map.unidades.slice(0, -1)) {
    select.append(new Option(t("routeGoalUntil", { number: unit.numero, title: unit.titulo }), String(unit.numero)));
  }
  select.value = map.meta === null || map.meta === undefined ? "" : String(map.meta);
  select.onchange = async () => {
    select.disabled = true;
    try {
      await api(`/api/rutas/${encodeURIComponent(map.id)}/meta`, {
        metodo: "POST", cuerpo: { unidad: select.value ? Number(select.value) : null } });
      await cargarMapa();
      await cargarRutas();
    } finally {
      select.disabled = false;
    }
  };
}

function mapCurrentUnit(map: RouteMap) {
  const units = unitsInGoal(map);
  return units.find((unit) => unit.numero === map.actual && unit.estado !== "hecha")
    ?? nextUnit(units);
}

function chipDebil(texto: string) {
  return Object.assign(document.createElement("span"), { className: "debil", textContent: "⚠ " + texto });
}

function challengeLabel(challenge: UnitChallenge) {
  const origin = challenge.origen ? " · " + t(`challengeOrigin.${challenge.origen}`) : "";
  return `<span class="${challenge.aprobado ? "marca-ok" : ""}">${challenge.aprobado ? "✓" : "○"}</span>
    ${enLinea(challenge.titulo)} <span class="nota">· ${t(`difficulty.${challenge.dificultad}`)}${origin}</span>`;
}

function tarjetaUnidad(mapa: RouteMap, u: Unit, abierta: boolean, state: string) {
  const div = document.createElement("div");
  div.className = `unidad ${state}`;
  div.dataset.numero = String(u.numero);
  const ok = u.retos.filter((r) => r.aprobado).length;
  const pending = u.retos.length - ok;
  const warn = u.estado === "hecha" && pending > 0;
  const retosTxt = warn ? t(pending === 1 ? "challengePendingOne" : "challengePending", { count: pending })
    : u.retos.length ? t("challengeCount", { passed: ok, total: u.retos.length }) : t("lessonOnly");
  div.innerHTML = `
    <div class="unidad-num" aria-hidden="true">${u.estado === "hecha" ? "✓" : u.numero}</div>
    <details class="unidad-caja" data-numero="${u.numero}">
      <summary class="unidad-cabeza">
        <span class="unidad-titulo">${enLinea(u.titulo)}</span>
        <span class="estado-chip ${u.estado}">${t(`status.${u.estado}`)}</span>
        <span class="nota${warn ? " unidad-retos-pendientes" : ""}">${retosTxt}</span>
      </summary>
      <div class="unidad-cuerpo"></div>
    </details>`;
  const cuerpo = div.querySelector(".unidad-cuerpo")!;
  div.querySelector("details")!.open = abierta;
  if (state === "actual") div.querySelector("summary")!.setAttribute("aria-current", "step");

  if (u.resumen) cuerpo.append(Object.assign(document.createElement("p"), { innerHTML: enLinea(u.resumen) }));
  const temas = document.createElement("div");
  temas.className = "temas";
  for (const t of u.temas) temas.append(Object.assign(document.createElement("span"), { className: "tema", textContent: t }));
  cuerpo.append(temas);
  if (u.practica.length) {
    cuerpo.append(Object.assign(document.createElement("div"), {
      className: "practica-libro", textContent: t("bookPractice", { projects: u.practica.join(" · ") }) }));
  }
  if (mapa.con_retos && u.retos.length) {
    const lista = document.createElement("div");
    lista.className = "unidad-retos";
    for (const r of u.retos) {
      const b = document.createElement("button");
      b.className = "reto-enlace";
      b.innerHTML = challengeLabel(r);
      b.onclick = () => abrirReto(r.id);
      lista.append(b);
    }
    cuerpo.append(lista);
  }

  const acciones = document.createElement("div");
  acciones.className = "unidad-acciones";
  const select = document.createElement("select");
  select.setAttribute("aria-label", t("unitStatus"));
  for (const status of UNIT_STATES) select.append(new Option(t(`status.${status}`), status, false, status === u.estado));
  select.onchange = async () => {
    await api(`/api/rutas/${encodeURIComponent(mapa.id)}/unidades/${u.numero}`, { metodo: "POST", cuerpo: { estado: select.value } });
    await cargarMapa();
    await cargarRutas();
  };
  acciones.append(select);
  // Primero leer, luego practicar: el lector junta el capítulo y una mesa de práctica.
  const page = mapa.tiene_libro && !mapa.fuente.formato ? u.pagina ?? 1 : null;
  if (canRead(mapa, u)) {
    acciones.append(boton(page ? t("readPage", { page }) : t("readUnit"),
      "btn btn-pequeno", () => abrirLector(u.numero)));
  }
  if (mapa.con_retos) {
    const pendiente = u.retos.find((r) => !r.aprobado);
    if (pendiente) acciones.append(boton(t("practice"), "btn btn-pequeno btn-run", () => abrirReto(pendiente.id)));
  }
  if (mapa.con_retos && mapa.tiene_libro) {
    const feedback = document.createElement("p");
    feedback.className = "nota estado-ejercicios";
    feedback.setAttribute("role", "status");
    const generate = boton(t("bookExercises"), "btn btn-pequeno", () => {
      void importBookExercises(mapa.id, u.numero, generate, feedback);
    });
    acciones.append(generate);
    cuerpo.append(acciones, feedback);
  } else {
    cuerpo.append(acciones);
  }
  return div;
}

async function importBookExercises(route: string, unit: number, button: HTMLButtonElement, status: HTMLElement) {
  if (!ai.disponible) {
    status.textContent = t("bookExercisesNoAI");
    requireAI();
    return;
  }
  if (!window.confirm(t("bookExercisesDisclosure", { providers: aiRecipients(ai) }))) return;
  button.disabled = true;
  status.textContent = t("bookExercisesWorking");
  let message: string;
  try {
    const { found, created, failed } = await api<{ found: number; created: number; failed: number }>(
      `/api/rutas/${encodeURIComponent(route)}/unidades/${unit}/ejercicios`, { metodo: "POST", cuerpo: {} });
    message = found ? t("bookExercisesResult", { found, created, failed }) : t("bookExercisesNone");
    if (route === rutaId) await cargarMapa();
  } catch (error) {
    message = errorMessage(error);
    if (route === rutaId) await cargarMapa().catch(() => {});
  } finally {
    button.disabled = false;
  }
  if (route === rutaId) {
    const target = document.querySelector<HTMLElement>(`.unidad[data-numero="${unit}"] .estado-ejercicios`);
    if (target) target.textContent = message;
  }
}

function boton(texto: string, clase: string, accion: () => void) {
  const b = document.createElement("button");
  b.className = clase;
  b.textContent = texto;
  b.onclick = accion;
  return b;
}

function canRead(mapa: RouteMap, unit: Unit) {
  return mapa.fuente.tipo === "libro" || unit.tiene_leccion || mapa.con_retos;
}

function continuePath() {
  if (!mapa) return;
  const unit = mapCurrentUnit(mapa);
  if (!unit) return;
  if (canRead(mapa, unit)) return abrirLector(unit.numero);
  const card = $("mapa-unidades").querySelector<HTMLDetailsElement>(`details[data-numero="${unit.numero}"]`);
  if (!card) return;
  card.open = true;
  card.querySelector("summary")?.focus();
}

// ---------- Lector: libro + mesa de práctica ----------
async function abrirLector(numero: number, indice: number | null = null) {
  const request = ++viewRequest;
  if (!mapa || !rutaId) return;
  const u = mapa.unidades.find((x) => x.numero === numero);
  if (!u) return irAlMapa();
  prepararRunner(mapa.con_retos ? mapa.lenguaje : null);
  const inputLabel = $("mesa-entrada-etiqueta");
  const labelKey = deskInputLabel(mapa.lenguaje);
  inputLabel.dataset.i18n = labelKey;
  inputLabel.textContent = t(labelKey);
  if (!lector || lector.unidad !== numero) {
    drafts.flushAll();
    const hasLesson = u.tiene_leccion && !mapa.tiene_libro;
    const key = `${hasLesson ? "leccion" : "mesa"}:${encodeURIComponent(rutaId)}/${encodeURIComponent(u.id)}`;
    const oldKey = `mesa:${rutaId}:${numero}`;
    const saved = await drafts.load(key, oldKey);
    if (request !== viewRequest) return;
    lector = { unidad: numero, secciones: [], indice: null, oldKey };
    deskDraft = null;
    editorMesa.setValue(saved?.codigo ?? "");
    $("mesa-entrada").value = saved?.entrada ?? "";
    deskDraft = key;
    editorMesa.clearHistory();
    $("mesa-salida").textContent = "";
    $("mesa-error").hidden = true;
    chatMesa.abrir(`chat-mesa:${rutaId}:${numero}`);
    void loadNotebook();
    restoreExercises();
    const reading = lector;
    await renderReading(u, reading);
    if (lector !== reading || request !== viewRequest) return;
  }
  pintarRetosLector();
  if (indice !== null) irASeccion(indice);
  setHash("#leer=" + numero);
  document.title = `${u.titulo} · Dojo`;
  mostrarVista("lector");
  $("lector-titulo").focus();
}

async function renderReading(unit: Unit, reading: Reading, restore: number | null = null) {
  if (!mapa) return;
  const map = mapa;
  const select = $("lector-seccion");
  const article = $("lector-leccion");
  const frame = $("lector-pdf");
  const bookFrame = $("lector-libro-html");
  const linkTray = $("lector-enlaces");
  const status = $("estado-reto-seccion");
  reading.mode = map.tiene_libro && map.fuente.formato ? "book"
    : map.tiene_libro ? "pdf"
    : unit.tiene_leccion ? "lesson" : "empty";
  reading.chapterUrl = undefined;
  reading.secciones = [];
  reading.indice = null;
  $("lector-titulo").textContent = `${unit.numero}. ${unit.titulo}`;
  select.replaceChildren();
  article.replaceChildren();
  // A new reading starts at the top, so the end of the previous unit is not taken as read.
  article.scrollTop = 0;
  $("lector-fin").hidden = true;
  // Dojo's own viewer when the PDF reader is installed; the browser's otherwise.
  reading.viewer = reading.mode === "pdf" && languageManager.ready("pdf");
  frame.hidden = reading.mode !== "pdf" || reading.viewer;
  $("lector-pdf-visor").hidden = !reading.viewer;
  if (!reading.viewer) {
    pdfViewer.close();
    $("lector-subrayados").hidden = true;
  }
  bookFrame.hidden = reading.mode !== "book";
  linkTray.hidden = true;
  $("lector-lista-enlaces").replaceChildren();
  if (bookFrame.hidden) bookFrame.removeAttribute("src");
  article.hidden = reading.mode !== "lesson";
  $("lector-vacio").hidden = reading.mode !== "empty";
  $("lector-pdf-falta").hidden = map.fuente.tipo !== "libro" || map.tiene_libro;
  $("lector-sin-leccion").hidden = !$("lector-pdf-falta").hidden;
  $("lector-practicar").hidden = !map.con_retos;
  // Routes without a language (physics, history...) still get the AI chat
  // next to the book, without the editor.
  const studyChat = !map.con_retos && reading.mode !== "empty";
  const deskPanel = document.querySelector<HTMLElement>(".lector-mesa")!;
  document.querySelector(".lector")!.classList.toggle("sin-mesa", !map.con_retos && !studyChat);
  deskPanel.hidden = !map.con_retos && !studyChat;
  if (deskPanel.classList.contains("solo-chat") !== studyChat) {
    deskPanel.classList.toggle("solo-chat", studyChat);
    chatMesa.pintar();   // formulas are drawn only on study routes
  }
  $("mesa-pregunta").placeholder = t(studyChat ? "studyQuestion" : "deskQuestion");
  $("btn-reto-seccion").hidden = !map.con_retos || reading.mode === "empty"
    || (reading.mode === "pdf" && !unit.pagina);
  $("reto-seccion-dificultad").hidden = $("btn-reto-seccion").hidden;
  status.textContent = "";
  for (const id of ["lector-seccion", "lector-anterior", "lector-siguiente"] as const) $(id).disabled = true;
  if (frame.hidden) frame.removeAttribute("src");
  if (reading.mode === "pdf") {
    const start = unit.pagina ?? 1;
    const page = savedPdfPage(map, unit.numero) ?? start;
    if (reading.viewer) {
      if (restore === null) showPdf(map.id, page, reading);
    } else if (restore === null || !frame.getAttribute("src")) {
      frame.src = urlLibro(map.id, page);
    }
    select.append(new Option(t("chapterStart", { page: start }), ""));
    if (unit.pagina) status.textContent = t("readingSections");
  } else if (reading.mode === "lesson" || reading.mode === "book") {
    select.append(new Option(t("lessonStart"), ""));
  }
  const base = `/api/rutas/${encodeURIComponent(map.id)}/unidades/`;
  try {
    if (reading.mode === "book") {
      const [chapter, sections] = await Promise.all([
        api<BookChapter>(`${base}${unit.numero}/capitulo`),
        api<BookSection[]>(`${base}${unit.numero}/secciones`),
      ]);
      if (lector !== reading) return;
      reading.chapterUrl = chapter.url;
      reading.secciones = sections;
      bookFrame.src = chapter.url + "#chapter-start";
      for (const section of sections) select.append(new Option(section.titulo, String(section.indice)));
      for (const url of chapter.links) {
        const link = Object.assign(document.createElement("a"), {
          href: url, rel: "noopener noreferrer", target: "_blank", textContent: url,
        });
        const item = document.createElement("li");
        item.append(link);
        $("lector-lista-enlaces").append(item);
      }
      linkTray.hidden = !chapter.links.length;
    } else if (reading.mode === "pdf" && unit.pagina) {
      const sections = await loadPdfSections(map.id, `${base}${unit.numero}/secciones`, reading);
      if (lector !== reading) return;
      reading.secciones = sections;
      for (const sec of sections) {
        select.append(new Option(t("sectionPage", { title: sec.titulo, page: sec.pagina }), String(sec.indice)));
      }
      // The viewer may have reported its page before the sections arrived.
      if (reading.viewer && pdfViewer.lastPage) pdfViewer.onPage(pdfViewer.lastPage);
    } else if (reading.mode === "lesson") {
      const lesson = await api<Lesson>(`${base}${encodeURIComponent(unit.id)}/leccion`);
      if (lector !== reading) return;
      // aHtml drops the leading author comment of the lesson file.
      article.innerHTML = aHtml(lesson.markdown, { runnable: map.lenguaje ?? undefined });
      if (lesson.traduccion_faltante) {
        const note = document.createElement("p");
        note.className = "nota";
        note.textContent = t("missingTranslation");
        article.prepend(note);
      }
      reading.secciones = [...article.querySelectorAll("h2")].map((heading, indice) => {
        select.append(new Option(heading.textContent ?? "", String(indice)));
        return { titulo: heading.textContent ?? "", heading };
      });
      for (const block of article.querySelectorAll("[data-run-example]")) {
        block.after(boton(t("tryAtDesk"), "btn btn-pequeno", () => {
          editorMesa.setValue(block.textContent ?? "");
          editorMesa.focus();
        }));
      }
    }
    status.textContent = reading.secciones.length && map.con_retos ? t("sectionHelp") : "";
    if (restore !== null) irASeccion(restore);
  } catch (error) {
    if (lector === reading) status.textContent = errorMessage(error);
  }
  if (lector !== reading) return;
  for (const id of ["lector-seccion", "lector-anterior", "lector-siguiente"] as const) {
    $(id).disabled = !reading.secciones.length;
  }
}

async function loadPdfSections(routeId: string, url: string, reading: Reading) {
  try {
    return await api<BookSection[]>(url);
  } catch (error) {
    if (!(error instanceof Error) || !("code" in error) || error.code !== "pdf_extract_required") throw error;
    if (lector !== reading) return [];
    if (!await languageManager.offer("pdf", () => lector === reading)) throw error;
    const book = `/api/rutas/${encodeURIComponent(routeId)}/libro`;
    const response = await fetch(book);
    if (!response.ok) throw localizedError("pdfWasmFailed");
    const extraction = await extractPdf(await response.blob());
    await api(book + "/extraccion", { metodo: "POST", crudo: extraction, tipo: "application/json" });
    return await api<BookSection[]>(url);
  }
}

function urlLibro(routeId: string, pagina: number) {
  // La consulta ?p= obliga al visor a recargar; #page= es la página donde abre.
  return `/api/rutas/${encodeURIComponent(routeId)}/libro?p=${pagina}#page=${pagina}&navpanes=0`;
}

const pdfViewer = new PdfViewHost($("lector-pdf-visor"));
// The last page read in each unit lives in the progress database (the map
// brings it), so it survives restarts of the desktop app.
function savedPdfPage(map: RouteMap, unit: number) {
  const page = map.paginas?.[String(unit)];
  return Number.isInteger(page) && page >= 1 ? page : null;
}

function showPdf(routeId: string, page: number, reading: Reading) {
  pdfViewer.show(routeId, page, {
    menos: t("pdfZoomOut"), mas: t("pdfZoomIn"), ancho: t("pdfFitWidth"), pagina: t("pdfPage"), paginas: t("book"),
    preguntar: t("pdfAskAI"), subrayar: t("pdfHighlight"), pageFailed: t("pdfPageFailed"), retry: t("retry"),
  }).then(() => {
    // Highlights are extra: failing to load them must not drop the viewer.
    void loadHighlights(routeId).catch(() => {});
  }, () => {
    // The viewer failed (for example a PDF.js it cannot load): use the browser's.
    if (lector !== reading) return;
    reading.viewer = false;
    pdfViewer.close();
    $("lector-pdf-visor").hidden = true;
    $("lector-pdf").hidden = false;
    $("lector-pdf").src = urlLibro(routeId, page);
  });
}

// Highlights live in the progress database, per route.
async function loadHighlights(routeId: string) {
  const { subrayados } = await api<{ subrayados: PdfHighlight[] }>(
    `/api/rutas/${encodeURIComponent(routeId)}/subrayados`);
  if (pdfViewer.openRoute !== routeId) return;
  pdfViewer.showHighlights(routeId, subrayados);
  void loadNotebook();
  const tray = $("lector-subrayados");
  tray.hidden = !subrayados.length;
  tray.querySelector("summary")!.textContent = t("highlights", { count: subrayados.length });
  $("lector-lista-subrayados").replaceChildren(...subrayados.map((item) => {
    const row = document.createElement("li");
    const open = boton(t("highlightItem", { page: item.pagina, text: item.texto }), "", () => pdfViewer.goToHighlight(item));
    open.title = item.texto;
    const remove = boton("×", "btn btn-pequeno", async () => {
      remove.disabled = true;
      try {
        await api(`/api/rutas/${encodeURIComponent(routeId)}/subrayados/${encodeURIComponent(item.id)}`, { metodo: "DELETE" });
      } finally {
        await loadHighlights(routeId).catch(() => {});
      }
    });
    remove.title = t("deleteHighlight");
    remove.setAttribute("aria-label", t("deleteHighlight"));
    const makeCard = boton(t("cardFromHighlight"), "btn btn-pequeno", async () => {
      if (!requireAI()) return;
      makeCard.disabled = true;
      const status = $("estado-reto-seccion");
      status.textContent = t("writingCard");
      try {
        await api(`/api/rutas/${encodeURIComponent(routeId)}/tarjetas/subrayado`, { metodo: "POST", cuerpo: { subrayado: item.id } });
        status.textContent = t("cardFromHighlightDone");
      } catch (error) {
        status.textContent = errorMessage(error) || String(error);
      } finally {
        makeCard.disabled = false;
      }
    });
    makeCard.title = t("cardFromHighlightTitle");
    row.append(open, makeCard, remove);
    return row;
  }));
}

pdfViewer.onHighlight = (text, page, rects) => {
  const routeId = pdfViewer.openRoute;
  if (!routeId) return;
  api(`/api/rutas/${encodeURIComponent(routeId)}/subrayados`, { metodo: "POST", cuerpo: { pagina: page, texto: text, rects } })
    .catch((error) => { $("estado-reto-seccion").textContent = errorMessage(error); })
    .finally(() => { void loadHighlights(routeId).catch(() => {}); });
};

function goToPdfPage(page: number) {
  if (!lector || !rutaId) return;
  if (lector.viewer) pdfViewer.go(page);
  else $("lector-pdf").src = urlLibro(rutaId, page);
}

// The viewer reports the page on screen: remember it for this chapter and
// select the section the learner is reading.
pdfViewer.onPage = (page) => {
  const reading = lector;
  if (!reading || reading.mode !== "pdf" || !rutaId) return;
  if (mapa?.id === rutaId && mapa.paginas?.[String(reading.unidad)] !== page) {
    mapa.paginas = { ...mapa.paginas, [String(reading.unidad)]: page };
    savePage(rutaId, reading.unidad, page);
  }
  let indice: number | null = null;
  for (const [position, section] of reading.secciones.entries()) {
    if ("pagina" in section && section.pagina !== null && section.pagina <= page) indice = section.indice ?? position;
  }
  reading.indice = indice;
  $("lector-seccion").value = indice === null ? "" : String(indice);
  paintGuideButton();
};

// Page saves go one at a time so an older page never lands after a newer one.
// A failed save is retried with the next page change or the next save.
// One pending page per route and unit; a failed save stays pending.
let pageSaving: Promise<void> = Promise.resolve();
const pagesWanted = new Map<string, { route: string; unit: number; page: number }>();
function savePage(route: string, unit: number, page: number) {
  const key = `${route}\n${unit}`;
  pagesWanted.set(key, { route, unit, page });
  pageSaving = pageSaving.then(async () => {
    const wanted = pagesWanted.get(key);
    if (!wanted) return;
    pagesWanted.delete(key);
    await api(`/api/rutas/${encodeURIComponent(wanted.route)}/pagina`, { metodo: "POST",
      cuerpo: { unidad: wanted.unit, pagina: wanted.page } }).catch(() => {
      if (!pagesWanted.has(key)) pagesWanted.set(key, wanted);
    });
  });
}

// "Ask AI" on selected book text: quote it in the question box. Nothing is
// sent until the learner adds the doubt and presses Send.
pdfViewer.onSelection = (text, page) => {
  const box = $("mesa-pregunta");
  if (!lector || box.closest<HTMLElement>(".lector-mesa")?.hidden) return;
  box.value = t("askAboutPassage", { page, text });
  box.closest(".mesa-chat")?.scrollIntoView({ block: "nearest" });
  box.focus();
  box.setSelectionRange(box.value.length, box.value.length);
};

function irASeccion(indice: number) {
  if (!lector) return;
  const sec = lector.secciones[indice];
  if (!sec) return;
  lector.indice = indice;
  $("lector-seccion").value = String(indice);
  paintGuideButton();
  if ("heading" in sec) sec.heading.scrollIntoView({ block: "start" });
  else if (lector.mode === "book" && lector.chapterUrl) {
    $("lector-libro-html").src = lector.chapterUrl + "#section-" + sec.indice;
  } else if (sec.pagina !== null) goToPdfPage(sec.pagina);
}

function moverSeccion(paso: number) {
  if (!lector || !lector.secciones.length) return;
  const actual = lector.indice ?? -1;
  // Past the last section, ▶ leads to the end of the unit: its challenges or the next unit.
  if (paso > 0 && actual >= lector.secciones.length - 1 && finUnidadLista) {
    $("lector-fin").hidden = false;
    $("lector-fin").scrollIntoView({ block: "nearest" });
    $("lector-fin-botones").querySelector("button")?.focus();
    return;
  }
  irASeccion(Math.min(Math.max(actual + paso, 0), lector.secciones.length - 1));
}

let finUnidadLista = false;
let finUnidadNumero: number | null = null;

// The end of the unit appears once the lesson is read to the bottom, or with ▶ on the last section.
function lessonAtEnd() {
  const lesson = $("lector-leccion");
  if (finUnidadLista && !lesson.hidden && lesson.scrollTop > 0 && lesson.childElementCount > 0
      && lesson.scrollTop + lesson.clientHeight >= lesson.scrollHeight - 40) {
    $("lector-fin").hidden = false;
  }
}

function pintarFinUnidad() {
  const caja = $("lector-fin-botones");
  caja.replaceChildren();
  const units = mapa?.unidades ?? [];
  const position = units.findIndex((x) => x.numero === lector?.unidad);
  const u = units[position];
  // Repainting the same unit (a challenge passed) keeps the block where it was.
  if (finUnidadNumero !== (u?.numero ?? null)) $("lector-fin").hidden = true;
  finUnidadNumero = u?.numero ?? null;
  finUnidadLista = Boolean(u);
  if (!u) return;
  const button = (text: string, primary: boolean, action: () => void) => {
    const b = document.createElement("button");
    b.className = primary ? "btn btn-run" : "btn";
    b.textContent = text;
    b.onclick = action;
    caja.append(b);
  };
  if (mapa?.con_retos && u.retos.length) {
    const next = u.retos.find((r) => !r.aprobado) ?? u.retos[0];
    button(t("unitEndChallenges"), true, () => abrirReto(next.id));
  }
  const following = units[position + 1];
  if (following) {
    button(t("unitEndNext", { title: following.titulo }), !caja.childElementCount,
      () => abrirLector(following.numero));
  } else {
    button(t("backMap"), !caja.childElementCount, irAlMapa);
  }
  // The reader may already be at the bottom when the unit data arrives.
  lessonAtEnd();
}

function pintarRetosLector() {
  pintarFinUnidad();
  const caja = $("lector-retos");
  caja.replaceChildren();
  const u = mapa?.unidades.find((x) => x.numero === lector?.unidad);
  if (!u || !u.retos.length) {
    caja.append(Object.assign(document.createElement("span"), { className: "nota",
      textContent: t("noUnitChallenges") }));
    return;
  }
  for (const r of u.retos) {
    const b = document.createElement("button");
    b.className = "reto-enlace";
    b.innerHTML = challengeLabel(r);
    b.onclick = () => abrirReto(r.id);
    caja.append(b);
  }
}

function interactive(item: LanguageRunner): item is PythonRunner {
  return "correrInteractivo" in item;
}

async function ejecutarMesa() {
  if (!runner || !runner.listo || corriendo || !lector) return;
  corriendo = true;
  updateRunControls();
  $("mesa-error").hidden = true;
  $("mesa-salida").textContent = t("running");
  const active = runner;
  const reading = lector;
  const entrada = $("mesa-entrada").value.split("\n").filter((l, i, todo) => l !== "" || i < todo.length - 1);
  const salida = $("mesa-salida");
  // Python asks for the missing input() lines in a terminal line below the output.
  let primera = true;
  const esperar = (texto: string) => {
    if (runner !== active || lector !== reading) return;
    if (primera) salida.textContent = "";
    primera = false;
    salida.textContent += texto;
    $("mesa-stdin").hidden = false;
    salida.scrollTop = salida.scrollHeight;
    $("mesa-stdin-linea").focus();
  };
  try {
    const r = interactive(active)
      ? await active.correrInteractivo(editorMesa.getValue(), entrada, esperar)
      : await active.correr(editorMesa.getValue(), entrada);
    if (runner !== active || lector !== reading) return;
    lector.ultimo = { entrada: entrada.join(", "), salida: r.salida, error: (r.stderr || "") + (r.error || "") };
    $("mesa-salida").textContent = r.salida || t("noStdout");
    $("mesa-error").hidden = !lector.ultimo.error;
    $("mesa-error").textContent = lector.ultimo.error + (r.cortada ? t("truncated") : "");
  } catch (error) {
    if (runner === active && lector === reading) {
      $("mesa-salida").textContent = "";
      $("mesa-error").textContent = errorMessage(error);
      $("mesa-error").hidden = false;
    }
  } finally {
    $("mesa-stdin").hidden = true;
    corriendo = false;
    updateRunControls();
  }
}

$("mesa-stdin").onsubmit = (event) => {
  event.preventDefault();
  const input = $("mesa-stdin-linea");
  const linea = input.value;
  input.value = "";
  $("mesa-stdin").hidden = true;
  const salida = $("mesa-salida");
  salida.textContent += linea + "\n";
  if (runner && interactive(runner)) {
    void runner.enviarLinea(linea).catch(() => runner?.cancelar?.());
  }
};

// Chat de la mesa: la IA ve la sección elegida, el código y la última salida.
const chatMesa = new Chat({
  lista: $("mesa-chat-lista"),
  entrada: $("mesa-pregunta"),
  boton: $("btn-mesa-ayuda"),
  beforeSend: requireAI,
  // An answer to the guide's check question keeps the guided reading going.
  replyClass: () => (guiding() ? "guia" : undefined),
  math: () => document.querySelector(".lector-mesa")?.classList.contains("solo-chat") ?? false,
  enviar: (pregunta, historial) => askDesk(pregunta, historial, guiding()),
});

// The guide belongs to one section: it ends when the learner moves to another
// section, opens another unit, or chooses End guide.
let guideFor: string | null = null;
const guideKey = () => (lector && rutaId ? `${rutaId}:${lector.unidad}:${lector.indice ?? "-"}` : "");

function guiding(): boolean {
  return guideFor !== null && guideFor === guideKey()
    && [...chatMesa.mensajes].reverse().find((line) => line.rol === "claude")?.clase === "guia";
}

async function askDesk(pregunta: string, historial: { rol: "alumno" | "claude"; texto: string }[], guia: boolean): Promise<string> {
  if (!lector) throw localizedError("openUnit");
  const ultimo = lector.ultimo;
  const datos = await api<{ respuesta: string }>("/api/ayuda-libre", { metodo: "POST", cuerpo: {
    ruta_id: rutaId, unidad: lector.unidad, seccion: lector.mode === "lesson" ? null : lector.indice,
    codigo: editorMesa.getValue(), entrada: ultimo?.entrada || "", salida: ultimo?.salida || "",
    error: ultimo?.error || "", pregunta, historial, guia } });
  void loadNotebook();
  return datos.respuesta;
}

// What Dojo remembers about this book: notes, recent questions, highlights.
// Stored locally; sent to the AI with each question in this book's chat.
async function loadNotebook() {
  const routeId = rutaId;
  const panel = $("mesa-memoria");
  if (!routeId) {
    panel.hidden = true;
    return;
  }
  const data = await api<{ resumen: string; dudas: { texto: string }[]; subrayados: number }>(
    `/api/rutas/${encodeURIComponent(routeId)}/cuaderno`).catch(() => null);
  if (routeId !== rutaId || !data) return;
  panel.hidden = !data.resumen && !data.dudas.length && !data.subrayados;
  panel.querySelector("summary")!.textContent = t("memoryTitle", { questions: data.dudas.length, highlights: data.subrayados });
  $("mesa-memoria-resumen").innerHTML = data.resumen ? aHtml(data.resumen) : "";
  $("mesa-memoria-dudas").replaceChildren(...data.dudas.slice(-5).map((item) => {
    const row = document.createElement("li");
    row.textContent = item.texto;
    return row;
  }));
}
$("btn-mesa-memoria-tarjetas").onclick = async () => {
  const routeId = rutaId;
  if (!routeId || !requireAI()) return;
  const button = $("btn-mesa-memoria-tarjetas");
  const status = $("mesa-memoria-estado");
  button.disabled = true;
  status.textContent = t("writingCards");
  try {
    const { nuevas, sin_sitio } = await api<{ nuevas: number; sin_sitio: number }>(
      `/api/rutas/${encodeURIComponent(routeId)}/tarjetas/cuaderno`, { metodo: "POST" });
    if (rutaId === routeId) {
      status.textContent = t(nuevas ? "memoryCardsDone" : "memoryCardsNone", { count: nuevas })
        + (sin_sitio ? " " + t("memoryCardsFull", { count: sin_sitio }) : "");
    }
  } catch (error) {
    if (rutaId === routeId) status.textContent = errorMessage(error) || String(error);
  } finally {
    button.disabled = false;
  }
};
$("btn-mesa-memoria-borrar").onclick = async () => {
  if (!rutaId) return;
  await api(`/api/rutas/${encodeURIComponent(rutaId)}/cuaderno`, { metodo: "DELETE" }).catch(() => {});
  await loadNotebook();
};

// Study practice: exercises about the open section of a book without code.
// The last set per unit is kept in the progress database.
type SavedExercises = { titulo: string; ejercicios: StudyExercise[] };
const exercisesUrl = (routeId: string, unit: number) =>
  `/api/rutas/${encodeURIComponent(routeId)}/ejercicios/${unit}`;

// ---------- Spaced review ----------
const checkShortAnswer = async (item: { enunciado: string; esperado: string }, answer: string) =>
  api<{ correcto: boolean; comentario: string }>("/api/estudio/corregir", { metodo: "POST",
    cuerpo: { enunciado: item.enunciado, esperado: item.esperado, respuesta: answer } });

const review = new Review({
  dialog: $("dialogo-repaso"),
  api: (path, options) => api(path, options),
  check: checkShortAnswer,
  language: () => language,
  onChange: () => { if (rutaId && !$("vista-mapa").hidden) void refreshReviewCount(rutaId); },
});

function paintReviewButton(map: RouteMap) {
  const summary = map.repaso;
  const button = $("btn-repaso");
  button.hidden = false;   // also empty: the dialog is where a first card can be written
  $("btn-repaso-texto").textContent = summary?.pendientes
    ? t("reviewButton", { count: summary.pendientes }) : t("reviewButtonNone");
  button.classList.toggle("btn-run", Boolean(summary?.pendientes));
}

async function refreshReviewCount(routeId: string) {
  const summary = await api<RouteMap["repaso"]>(`/api/rutas/${encodeURIComponent(routeId)}/repaso`).catch(() => null);
  if (!summary || rutaId !== routeId || !mapa) return;
  mapa.repaso = { total: summary.total, pendientes: summary.pendientes, proxima: summary.proxima };
  paintReviewButton(mapa);
}

$("btn-repaso").onclick = () => { if (rutaId) void review.open(rutaId); };

// Add an exercise to the review. A wrong answer adds it on its own.
async function addExerciseCard(route: string, item: StudyExercise, unit: number, button?: HTMLButtonElement, wrong = false) {
  const { nueva } = await api<{ nueva: boolean }>(`/api/rutas/${encodeURIComponent(route)}/tarjetas`,
    { metodo: "POST", cuerpo: { unidad: unit, ejercicio: item, fallo: wrong } });
  if (button) {
    button.textContent = t("addedToReview");
    button.disabled = true;
  }
  return nueva;
}

let shownExercises: SavedExercises | null = null;
function showExercises(saved: SavedExercises | null) {
  shownExercises = saved;
  $("mesa-ejercicios").hidden = !saved;
  if (!saved) return;
  $("mesa-ejercicios-titulo").textContent = saved.titulo;
  // The set belongs to the route and unit it was written for, even if the
  // learner moves on before a short answer is checked.
  const unit = lector?.unidad;
  const route = rutaId;
  renderExercises($("mesa-ejercicios-lista"), saved.ejercicios, checkShortAnswer, unit === undefined || !route ? {} : {
    actions: (item) => {
      const add = document.createElement("button");
      add.type = "button";
      add.className = "btn btn-pequeno";
      add.textContent = t("addToReview");
      add.onclick = () => {
        add.disabled = true;
        addExerciseCard(route, item, unit, add).catch((error) => {
          add.disabled = false;
          if (shownExercises === saved) $("mesa-ejercicios-estado").textContent = errorMessage(error) || String(error);
        });
      };
      return [add];
    },
    onResult: (item, right, index) => {
      if (right) return;
      const add = shownExercises === saved
        ? $("mesa-ejercicios-lista").children[index]?.querySelector<HTMLButtonElement>(".ejercicio-acciones button:last-child")
        : null;
      void addExerciseCard(route, item, unit, add ?? undefined, true).then((added) => {
        if (added && shownExercises === saved) $("mesa-ejercicios-estado").textContent = t("wrongAddedToReview");
      }).catch(() => {});
    },
  });
}

// Closing the set wins over a restore or a new set still on its way.
let exercisesClosed = 0;

function restoreExercises() {
  $("mesa-ejercicios-estado").textContent = "";
  showExercises(null);
  const reading = lector;
  const closed = exercisesClosed;
  if (!reading || !rutaId) return;
  void api<{ juego: SavedExercises | null }>(exercisesUrl(rutaId, reading.unidad)).then(({ juego }) => {
    if (lector === reading && closed === exercisesClosed && juego && Array.isArray(juego.ejercicios)) showExercises(juego);
  }).catch(() => {});
}

$("btn-mesa-ejercicios-cerrar").onclick = () => {
  exercisesClosed++;
  if (lector && rutaId) void api(exercisesUrl(rutaId, lector.unidad), { metodo: "DELETE" }).catch(() => {});
  showExercises(null);
};

$("btn-mesa-practicar").onclick = async () => {
  if (!requireAI() || !lector) return;
  if (lector.mode !== "lesson" && lector.indice === null) {
    $("mesa-ejercicios-estado").textContent = t("pickSection");
    return;
  }
  const current = lector;
  const route = rutaId;
  const closed = exercisesClosed;
  const trigger = $("btn-mesa-practicar");
  trigger.disabled = true;
  const start = Date.now();
  const status = () => { $("mesa-ejercicios-estado").textContent = t("writingExercises", { seconds: elapsed(start) }); };
  status();
  const clock = setInterval(status, 1000);
  try {
    const saved = await api<SavedExercises>("/api/estudio/ejercicios", { metodo: "POST",
      cuerpo: { ruta_id: route, unidad: current.unidad, seccion: current.mode === "lesson" ? null : current.indice } });
    if (closed !== exercisesClosed && lector === current) {
      // Closed while it was being written: the server kept it, so remove it there too.
      if (route) void api(exercisesUrl(route, current.unidad), { metodo: "DELETE" }).catch(() => {});
    } else if (lector === current) {
      showExercises(saved);
      $("mesa-ejercicios-estado").textContent = "";
    }
  } catch (error) {
    $("mesa-ejercicios-estado").textContent = errorMessage(error) || String(error);
  } finally {
    clearInterval(clock);
    trigger.disabled = false;
  }
};

// Guided reading: the AI explains the open section one step at a time.
function paintGuideButton() {
  // Leaving the guide's section ends it; coming back does not restart it.
  if (guideFor !== null && guideFor !== guideKey()) guideFor = null;
  const active = guiding();
  $("btn-mesa-guia").textContent = t(active ? "guideNext" : "guideStart");
  $("btn-mesa-guia-fin").hidden = !active;
}
$("btn-mesa-guia-fin").onclick = () => {
  guideFor = null;
  paintGuideButton();
};
new MutationObserver(paintGuideButton).observe($("mesa-chat-lista"), { childList: true });
$("btn-mesa-guia").onclick = async () => {
  if (!requireAI() || !lector) return;
  if (lector.mode !== "lesson" && lector.indice === null) {
    $("estado-reto-seccion").textContent = t("pickSection");
    return;
  }
  const next = guiding();
  guideFor = guideKey();
  await chatMesa.mandar(t(next ? "guideNextRequest" : "guideStartRequest"), {
    etiqueta: { key: next ? "guideNext" : "guideStart" }, clase: "guia",
    enviar: (pregunta: string, historial: { rol: "alumno" | "claude"; texto: string }[]) => askDesk(pregunta, historial, true),
  });
};


async function retoDeSeccion() {
  if (!requireAI() || !lector) return;
  if (lector.indice === null) {
    $("estado-reto-seccion").textContent = t("pickSection");
    return;
  }
  const sec = lector.secciones[lector.indice];
  const botonEl = $("btn-reto-seccion");
  botonEl.disabled = true;
  const inicio = Date.now();
  const reloj = setInterval(() => {
    $("estado-reto-seccion").textContent = t("writingSection", { title: sec.titulo, seconds: elapsed(inicio) });
  }, 1000);
  try {
    const datos = await api<{ id: string; titulo: string }>("/api/generar", { metodo: "POST", cuerpo: {
      ruta_id: rutaId, unidad: lector.unidad, seccion: lector.mode === "lesson" ? null : lector.indice,
      tema: lector.mode === "lesson" ? sec.titulo.slice(0, 100) : "",
      dificultad: $("reto-seccion-dificultad").value } });
    await cargarMapa();
    await cargarRetos();
    pintarRetosLector();
    $("estado-reto-seccion").textContent = t("createdChallenge", { title: datos.titulo });
    await abrirReto(datos.id);
  } catch (e) {
    $("estado-reto-seccion").textContent = errorMessage(e);
  } finally {
    clearInterval(reloj);
    botonEl.disabled = false;
  }
}

// ---------- Retos ----------
async function cargarRetos() {
  if (!rutaId) return;
  const request = routeRequest;
  const data = await api<ChallengeSummary[]>("/api/retos?ruta=" + encodeURIComponent(rutaId));
  if (request !== routeRequest) return;
  retos = data;
  llenarSelector();
}

function llenarSelector() {
  const selector = $("selector");
  selector.replaceChildren(new Option(t("chooseChallenge"), ""));
  let unidad: number | null = null;
  let grupo: HTMLOptGroupElement | null = null;
  for (const r of retos) {
    if (!grupo || r.unidad !== unidad) {
      unidad = r.unidad;
      const u = mapa && mapa.unidades.find((x) => x.numero === unidad);
      grupo = document.createElement("optgroup");
      grupo.label = t("unitNumber", { number: unidad, title: u ? ": " + u.titulo : "" });
      selector.append(grupo);
    }
    grupo.append(new Option(`${r.aprobado ? "✓ " : ""}${r.titulo} · ${t(`difficulty.${r.dificultad}`)}`, r.id));
  }
  selector.value = reto && retos.some((r) => r.id === reto?.id) ? reto.id : "";
  selector.hidden = !mapa?.con_retos;
  selector.disabled = !retos.length;
  $("btn-generar").hidden = !mapa?.con_retos || !mapa.unidades.length;
  $("practica-barra").hidden = !mapa?.con_retos;
  paintPracticeNext();
}

// Offer the next challenge not passed yet, from the unit in progress onwards.
function paintPracticeNext() {
  const current = mapa?.actual ?? 0;
  const next = retos.find((r) => !r.aprobado && r.unidad >= current) ?? retos.find((r) => !r.aprobado);
  const suggestion = $("practica-siguiente");
  suggestion.hidden = !next;
  if (next) {
    suggestion.textContent = t("practiceNext", { title: next.titulo });
    suggestion.onclick = () => abrirReto(next.id);
  }
}

function showPractice(challenge: Challenge | null = null) {
  $("practica-vacia").hidden = Boolean(challenge);
  const sections = document.querySelectorAll<HTMLElement>("#vista-practica > .leccion, #vista-practica > .divisor, #vista-practica > .trabajo");
  for (const item of sections) {
    item.hidden = !challenge;
  }
  if (!challenge) {
    $("practica-aviso").textContent = t(retos.length ? "challengeRequired"
      : mapa?.con_retos ? "noChallenges" : "noPracticeLanguage");
    paintPracticeNext();
    setHash("#practicar");
    document.title = t("practice") + " · Dojo";
    mostrarVista("practica");
    $("practica-titulo-vacio").focus();
  }
}

async function irAPractica() {
  const request = ++viewRequest;
  if (reto && reto.ruta === rutaId) {
    await prepararRunner(reto.lenguaje);
    if (request !== viewRequest) return;
    setHash("#reto=" + encodeURIComponent(reto.id));
    document.title = reto.titulo + " · Dojo";
    mostrarVista("practica");
    $("titulo").focus();
  } else {
    showPractice();
  }
}

async function tryChallenge() {
  const request = ++viewRequest;
  if (!await languageManager.offer("python", () => request === viewRequest) || request !== viewRequest) return;
  if (rutaId !== "python-start") await cambiarRuta("python-start", { vista: "ninguna" });
  const first = mapa?.unidades.flatMap((unit) => unit.retos).find((challenge) => !challenge.aprobado) || retos[0];
  if (first) await abrirReto(first.id);
  else await irAPractica();
}

async function abrirReto(id: string) {
  const request = ++viewRequest;
  drafts.flushAll();
  const key = "reto:" + encodeURIComponent(id);
  let challenge: Challenge;
  try {
    challenge = await api<Challenge>("/api/retos/" + encodeURIComponent(id));
  } catch {
    if (request === viewRequest) irAlMapa();
    return;
  }
  if (request !== viewRequest) return;
  if (challenge.ruta !== rutaId) await cambiarRuta(challenge.ruta, { vista: "ninguna" });
  if (request !== viewRequest) return;
  const saved = await drafts.load(key, "codigo:" + id);
  if (request !== viewRequest) return;
  prepararRunner(challenge.lenguaje);
  reto = challenge;
  showPractice(reto);
  setHash("#reto=" + encodeURIComponent(reto.id));
  $("selector").value = reto.id;
  renderChallenge();

  resultados = null;
  casoVisto = 0;
  codigoAprobado = null;
  $("btn-volver-libro").hidden = !(lector && lector.unidad === reto.unidad && reto.ruta === rutaId);
  mostrarVista("practica");
  challengeDraft = null;
  lockedLines.setCode(reto.codigo_inicial, reto.lineas_bloqueadas ?? [], saved);
  challengeDraft = key;
  editor.focus();

  $("nivel").value = guardado.leer("nivel:" + reto.id) || "1";
  chatReto.abrir("chat:" + reto.id);
  mostrarPanel("panel-resultado");
  ponerEstadoRun(reto.casos.length > 1
    ? t("runCases", { count: reto.casos.length })
    : t("runPrompt"), "");
  pintarChips();
  pintarCaso();
}

function renderChallenge(revealed = 0) {
  if (!reto) return;
  document.title = reto.titulo + " · Dojo";
  $("titulo").textContent = reto.titulo;
  const dif = $("chip-dificultad");
  dif.textContent = t(`difficulty.${reto.dificultad}`);
  dif.className = "chip " + reto.dificultad;
  $("chip-capitulo").textContent = t("unitNumber", { number: reto.unidad, title: reto.unidad_titulo ? ": " + reto.unidad_titulo : "" });
  $("chip-tema").textContent = reto.tema;
  $("lenguaje-editor").textContent = languageManager.name(reto.lenguaje);
  $("enunciado").innerHTML = aHtml(reto.enunciado);   // aHtml escapa el texto

  // Pistas: botones que se revelan de una en una.
  const pistas = $("pistas");
  pistas.replaceChildren();
  reto.pistas.forEach((texto, i) => {
    const b = document.createElement("button");
    b.className = "pista";
    b.innerHTML = `${t("hintNumber", { number: i + 1 })}<small>${t("revealHint")}</small>`;
    b.disabled = i > revealed;
    const reveal = () => {
      b.innerHTML = `${t("hintNumber", { number: i + 1 })}<small>${enLinea(texto)}</small>`;
      b.classList.add("revelada");
      b.onclick = null;
      const next = pistas.children[i + 1] as HTMLButtonElement | undefined;
      if (next) next.disabled = false;
    };
    pistas.append(b);
    if (i < revealed) reveal();
    else b.onclick = reveal;
  });
  if (!reto.pistas.length) pistas.textContent = t("noHints");

}

// ---------- Run ----------
async function ejecutar() {
  if (!runner || !runner.listo || corriendo || !reto) return;
  corriendo = true;
  mostrarPanel("panel-resultado");
  updateRunControls();
  const codigo = editor.getValue();
  const active = runner;
  const challenge = reto;
  const total = challenge.casos.length;
  let lista: RunResult[] = [];
  try {
    if (active.correrCasos) {
      ponerEstadoRun(t(challenge.lenguaje === "rust" ? "rustCompiling" : "compiledCompiling"), "");
    }
    lista = await runCases(active, codigo, challenge.casos,
      (i) => ponerEstadoRun(total > 1 ? t("runningCase", { number: i + 1, total }) : t("running"), ""),
      () => runner === active && reto?.id === challenge.id);
  } catch (error) {
    if (runner === active && reto?.id === challenge.id) {
      resultados = null;
      pintarChips();
      pintarCaso();
      ponerEstadoRun(t("runUnavailable"), "mal");
      $("error").textContent = errorMessage(error);
      $("error").hidden = false;
    }
    return;
  } finally {
    corriendo = false;
    updateRunControls();
  }
  if (runner === active && reto?.id === challenge.id) mostrarResultados(challenge, codigo, lista);
}

function mostrarResultados(challenge: Challenge, codigo: string, lista: RunResult[]) {
  // Se guarda la comparación de cada caso junto a su resultado.
  resultados = lista.map((r, i) => ({ ...r, comparacion: comparar(r.salida, challenge.casos[i].salida_esperada) }));
  const pasa = (r: Result) => !r.error && r.comparacion.iguales;
  const aprobados = resultados.filter(pasa).length;
  const primeroMal = resultados.findIndex((r) => !pasa(r));
  casoVisto = primeroMal === -1 ? 0 : primeroMal;
  pintarChips();
  pintarCaso();

  if (primeroMal === -1) {
    codigoAprobado = codigo;
  } else {
    codigoAprobado = null;
  }
  $("btn-revisar").disabled = ai.disponible && editor.getValue() !== codigoAprobado;
  paintRunSummary();
  guardarIntento(challenge, aprobados, resultados.length, primeroMal === -1 ? "" : (resultados[primeroMal].error || ""));
}

function paintRunSummary() {
  if (!reto) return;
  if (!resultados) {
    ponerEstadoRun(reto.casos.length > 1 ? t("runCases", { count: reto.casos.length }) : t("runPrompt"), "");
    return;
  }
  const failed = resultados.findIndex((item) => item.error || !item.comparacion.iguales);
  const aprobados = resultados.filter((item) => !item.error && item.comparacion.iguales).length;
  const total = resultados.length;
  const deCasos = total > 1 ? t("casesCount", { passed: aprobados, total }) : "";
  if (failed === -1) {
    ponerEstadoRun(t("correct") + deCasos, "ok");
  } else {
    const r = resultados[failed];
    const caso = total > 1 ? t("casePrefix", { number: failed + 1 }) : "";
    ponerEstadoRun(r.agotado
      ? t("runTimedOut", { case: caso, count: deCasos })
      : r.error
      ? t("runError", { case: caso, count: deCasos })
      : t("wrongOutput", { case: caso, line: r.comparacion.primeraDiferente, count: deCasos }), "mal");
  }
}

// El intento va a SQLite: de ahí salen el progreso y los puntos débiles.
async function guardarIntento(challenge: Challenge, casosOk: number, casosTotal: number, error: string) {
  try {
    const r = await api<{ aprobado: boolean }>("/api/intentos", { metodo: "POST",
      cuerpo: { reto_id: challenge.id, casos_ok: casosOk, casos_total: casosTotal, error } });
    if (r.aprobado) {
      const corto = retos.find((x) => x.id === challenge.id);
      if (corto && !corto.aprobado) { corto.aprobado = true; llenarSelector(); }
    }
    await cargarMapa();   // estado de la unidad, retos aprobados, puntos débiles
  } catch { /* si falla, no se pierde el Run; sólo el registro */ }
}

// Chips "Caso 1 ✓  Caso 2 ✗" para cambiar de caso (sólo si hay más de uno).
function pintarChips() {
  const caja = $("chips-casos");
  caja.replaceChildren();
  if (!reto || reto.casos.length < 2) return;
  reto.casos.forEach((_, i) => {
    const b = document.createElement("button");
    const r = resultados && resultados[i];
    const ok = r && !r.error && r.comparacion && r.comparacion.iguales;
    b.className = "chip-caso" + (r ? (ok ? " ok" : " mal") : "") + (i === casoVisto ? " activo" : "");
    b.textContent = t("caseLabel", { number: i + 1 }) + (r ? (ok ? " ✓" : " ✗") : "");
    b.onclick = () => { casoVisto = i; pintarChips(); pintarCaso(); };
    caja.append(b);
  });
}

// Muestra entrada, error y las dos columnas del caso elegido.
function pintarCaso() {
  if (!reto) return;
  const caso = reto.casos[casoVisto];
  const entrada = $("entrada-caso");
  entrada.hidden = !caso.entrada.length;
  const label = reto.lenguaje === "python" ? t("inputReceives") : t("stdin");
  entrada.innerHTML = label + caso.entrada.map((e) => `<code>${enLinea(e)}</code>`).join(", ");

  const r = resultados && resultados[casoVisto];
  const errorEl = $("error");
  const textoError = r ? (r.stderr || "") + (r.error || "") : "";
  errorEl.hidden = !textoError;
  errorEl.textContent = textoError + (r && r.cortada ? t("truncated") : "");
  pintarSalidas(r ? r.salida : "", caso.salida_esperada);
  if (!r) $("salida-tuya").replaceChildren();   // antes del primer Run, sólo lo esperado
}

function ponerEstadoRun(texto: string, clase: string) {
  const el = $("estado-run");
  el.textContent = texto;
  el.className = "estado-run " + clase;
}

// Pinta las dos columnas línea por línea y marca en rojo las distintas.
function pintarSalidas(obtenida: string, esperada: string) {
  const r = comparar(obtenida, esperada);
  const tuya = $("salida-tuya");
  const suya = $("salida-esperada");
  tuya.replaceChildren();
  suya.replaceChildren();
  for (const fila of r.filas) {
    tuya.append(linea(fila.obtenida, fila.igual));
    suya.append(linea(fila.esperada, true));
  }
  if (!r.filas.length) suya.append(linea(t("noExpectedOutput"), true));
  return r;
}

function linea(texto: string | null, igual: boolean) {
  const div = document.createElement("div");
  div.className = "linea" + (igual ? "" : " distinta") + (texto === null ? " falta" : "");
  div.textContent = texto === null ? t("missingLine") : texto;
  return div;
}

// ---------- IA: chat de Ask AI y Revisar ----------
// Un chat por reto. Cada mensaje manda el código, el caso y la salida de
// ahora mismo más la conversación anterior, así puedes seguir el hilo.
function contextoReto(challenge: Challenge) {
  const r = resultados && resultados[casoVisto];
  return {
    reto_id: challenge.id,
    codigo: editor.getValue(),
    caso: casoVisto + 1,
    salida: r ? r.salida : "",
    error: r ? (r.stderr || "") + (r.error || "") : "",
    nivel: Number($("nivel").value),
  };
}

const chatReto = new Chat({
  lista: $("chat-lista"),
  entrada: $("chat-entrada"),
  boton: $("btn-chat-enviar"),
  beforeSend: requireAI,
  async enviar(pregunta, historial) {
    if (!reto) throw localizedError("challengeRequired");
    const datos = await api<{ pista: string }>("/api/ayuda", { metodo: "POST", cuerpo: { ...contextoReto(reto), pregunta, historial } });
    return datos.pista;
  },
});

// Ask AI abre el chat. Si todavía no hay conversación, pide la primera pista.
function abrirChat() {
  if (!requireAI() || !reto) return;
  mostrarPanel("panel-ayuda");
  if (!chatReto.mensajes.length && !chatReto.ocupado) pedirPista();
  else $("chat-entrada").focus();
}

async function pedirPista() {
  if (!requireAI() || !reto) return;
  mostrarPanel("panel-ayuda");
  const nivel = Number($("nivel").value);
  const ok = await chatReto.mandar(t("requestHint", { level: nivel }), {
    etiqueta: { key: "hintLabel", values: { level: nivel } },
    enviar: async (_texto, historial) => {
      if (!reto) throw localizedError("challengeRequired");
      const datos = await api<{ pista: string }>("/api/ayuda", { metodo: "POST",
        cuerpo: { ...contextoReto(reto), nivel, pregunta: "", historial } });
      return datos.pista;
    },
  });
  if (ok && reto) {
    $("nivel").value = String(Math.min(3, nivel + 1));
    guardado.escribir("nivel:" + reto.id, $("nivel").value);
  }
  $("chat-entrada").focus();
}

async function explainChallenge() {
  if (!requireAI() || !reto) return;
  const challenge = reto;
  mostrarPanel("panel-ayuda");
  await chatReto.mandar(t("explainRequest"), {
    etiqueta: { key: "explainChallenge" },
    enviar: async () => (await api<{ explicacion: string }>("/api/explicar", { metodo: "POST",
      cuerpo: { reto_id: challenge.id } })).explicacion,
  });
}

// Revisar entra en el mismo chat: después puedes preguntar sobre la revisión.
async function pedirRevision() {
  if (!requireAI() || !reto || editor.getValue() !== codigoAprobado) return;
  mostrarPanel("panel-ayuda");
  $("btn-revisar").disabled = true;
  const codigo = codigoAprobado;
  const challenge = reto;
  await chatReto.mandar(t("reviewRequest"), {
    etiqueta: { key: "review" },
    clase: "revision",
    enviar: async () => (await api<{ revision: string }>("/api/revisar", { metodo: "POST",
      cuerpo: { reto_id: challenge.id, codigo } })).revision,
  });
  $("btn-revisar").disabled = ai.disponible && editor.getValue() !== codigoAprobado;
}

// ---------- Generar reto ----------
function abrirGenerador() {
  if (!mapa?.unidades.length || !requireAI()) return;
  const select = $("gen-unidad");
  renderGenerationUnits();
  select.value = String(reto?.unidad ?? mapa.actual ?? mapa.unidades[0].numero);
  $("gen-estado").textContent = "";
  $("dialogo-generar").hidden = false;
}

function renderGenerationUnits() {
  if (!mapa) return;
  const select = $("gen-unidad");
  const selection = select.value;
  select.replaceChildren(...mapa.unidades.map((unit) =>
    new Option(`${unit.numero}. ${unit.titulo}`, String(unit.numero))));
  if (selection) select.value = selection;
}

async function generarReto(evento: SubmitEvent) {
  evento.preventDefault();
  if (!requireAI()) return;
  $("gen-ok").disabled = true;
  $("gen-cancelar").disabled = true;
  const inicio = Date.now();
  const reloj = setInterval(() => {
    $("gen-estado").textContent = t("writingChallenge", { seconds: elapsed(inicio) });
  }, 1000);
  try {
    const datos = await api<{ id: string; titulo: string }>("/api/generar", { metodo: "POST", cuerpo: {
      ruta_id: rutaId, unidad: Number($("gen-unidad").value),
      tema: $("gen-tema").value, dificultad: $("gen-dificultad").value } });
    $("dialogo-generar").hidden = true;
    $("gen-tema").value = "";
    await cargarMapa();
    await cargarRetos();
    await abrirReto(datos.id);
    $("gen-estado").textContent = "";
  } catch (e) {
    $("gen-estado").textContent = errorMessage(e);
  } finally {
    clearInterval(reloj);
    $("gen-ok").disabled = false;
    $("gen-cancelar").disabled = false;
  }
}

// ---------- Nueva ruta ----------
let modoRuta = "libro";

async function abrirNuevaRuta() {
  const lenguajes = await languageManager.refresh();
  const select = $("ruta-lenguaje");
  select.replaceChildren(new Option(t("noLanguage"), ""));
  for (const l of lenguajes) {
    if (l.id === "pdf") continue;
    const enabled = l.disponible || l.estado === "downloadable";
    const o = new Option(l.nombre + (enabled ? "" : t("runnerUnavailable")), l.id, false, l.id === "python");
    o.disabled = !enabled;
    o.dataset.languageName = l.nombre;
    select.append(o);
  }
  $("ruta-estado").textContent = "";
  $("dialogo-ruta").hidden = false;
}

function cambiarModoRuta(modo: string | undefined) {
  if (modo === undefined) return;
  modoRuta = modo;
  for (const p of routeTabs) p.classList.toggle("activa", p.dataset.modo === modo);
  $("ruta-libro").hidden = modo !== "libro";
  $("ruta-ia").hidden = modo !== "ia";
}

function pickedBookFormat() {
  return $("ruta-pdf").files?.[0]?.name.split(".").pop()?.toLowerCase() ?? "";
}

$("ruta-pdf").onchange = () => { $("ruta-pdf-privacidad").hidden = pickedBookFormat() !== "pdf"; };

async function crearRuta(evento: SubmitEvent) {
  evento.preventDefault();
  const lenguaje = $("ruta-lenguaje").value;
  let peticion;
  if (modoRuta === "libro") {
    const archivo = $("ruta-pdf").files?.[0];
    if (!archivo) { $("ruta-estado").textContent = t("chooseBook"); return; }
    const formato = pickedBookFormat();
    if (!["pdf", "epub", "md", "html", "zip"].includes(formato)) {
      $("ruta-estado").textContent = t("bookHelp");
      return;
    }
    if (formato === "pdf" && !requireAI()) return;
    const consulta = new URLSearchParams({ lenguaje, titulo: $("ruta-titulo").value });
    peticion = async () => {
      if (formato !== "pdf") {
        consulta.set("formato", formato);
        return api<{ id: string }>("/api/rutas/libro?" + consulta, { metodo: "POST", crudo: archivo });
      }
      if (!await languageManager.offer("pdf")) return;
      const body = await pdfUpload(archivo);
      return api<{ id: string }>("/api/rutas/libro/pdf?" + consulta, { metodo: "POST", crudo: body });
    };
  } else {
    if (!requireAI()) return;
    const tema = $("ruta-tema").value.trim();
    if (tema.length < 2) { $("ruta-estado").textContent = t("enterTopic"); return; }
    peticion = () => api<{ id: string }>("/api/rutas/ia", { metodo: "POST", cuerpo: {
      tema, nivel: $("ruta-nivel").value, objetivo: $("ruta-objetivo").value, lenguaje } });
  }
  $("ruta-ok").disabled = true;
  $("ruta-cancelar").disabled = true;
  const inicio = Date.now();
  const reloj = setInterval(() => {
    $("ruta-estado").textContent = t("creatingRoute", { seconds: elapsed(inicio) });
  }, 1000);
  try {
    const nueva = await peticion();
    if (!nueva) { $("ruta-estado").textContent = ""; return; }
    $("dialogo-ruta").hidden = true;
    await cargarRutas();
    await elegirRuta(nueva.id);
  } catch (e) {
    $("ruta-estado").textContent = errorMessage(e);
  } finally {
    clearInterval(reloj);
    $("ruta-ok").disabled = false;
    $("ruta-cancelar").disabled = false;
  }
}

// ---------- Pestañas, botones y diálogos ----------
const routeTabs = document.querySelectorAll<HTMLButtonElement>(".pestana-ruta");
const practiceTabs = document.querySelectorAll<HTMLButtonElement>(".pestana[data-panel]");
const practicePanels = document.querySelectorAll<HTMLElement>(".panel");

function mostrarPanel(id: string | undefined) {
  for (const p of practiceTabs) p.classList.toggle("activa", p.dataset.panel === id);
  for (const panel of practicePanels) panel.hidden = panel.id !== id;
  document.querySelector(".trabajo")!.classList.toggle("chat-abierto", id === "panel-ayuda");
  if (id === "panel-ayuda") requestAnimationFrame(() => { editor.refresh(); chatReto.bajar(); });
  else editor.refresh();
}
for (const p of practiceTabs) {
  p.onclick = () => {
    mostrarPanel(p.dataset.panel);
    if (p.dataset.panel === "panel-consola") $("consola-entrada").focus();
  };
}
for (const p of routeTabs) p.onclick = () => cambiarModoRuta(p.dataset.modo);

const shortcutDialog = $("dialogo-atajos");
const tourDialog = $("dialogo-recorrido");
const animationToggle = $("animaciones-ajustes");
const animationStatus = $("estado-animaciones-ajustes");
const animationFull = $("animaciones-completas");
let forceFull = guardado.leer("ambient-full") === "yes";
let savingAnimations = false;
const updateAnimationPreference = (enabled: boolean) => api("/api/perfil", {
  metodo: "POST", cuerpo: { animaciones: enabled },
});
const startTour = walkthrough(tourDialog, async () => {
  if (!profile.recorrido_visto) {
    await api("/api/perfil", { metodo: "POST", cuerpo: { recorrido_visto: true } });
    profile.recorrido_visto = true;
  }
}, changeLanguage, () => language ?? profile.idioma);

function modestComputer() {
  const cores = navigator.hardwareConcurrency || 8;
  const memory = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 8;
  // Two cores or 4 GB or less (deviceMemory is coarse and only in Chromium,
  // which includes the Windows app). The ambient also adapts if frames are slow.
  return cores <= 2 || memory <= 4;
}

function syncAnimations() {
  const reduced = reducedMotion.matches;
  const enabled = animations && !reduced;
  const ambientView = currentView === "vacia" || currentView === "mapa";
  document.documentElement.dataset.animaciones = String(enabled);
  $("recorrido-muestra").hidden = ambientView;
  $("movimiento-ajustes").hidden = !reduced;
  animationToggle.checked = enabled;
  animationToggle.disabled = reduced;
  animationToggle.setAttribute("aria-disabled", String(reduced || savingAnimations));
  animationFull.checked = forceFull;
  animationFull.disabled = !enabled;
  if ((!enabled && !lightStart) || forceFull) animationNotice.hidden = true;
  renderAmbient(enabled && ambientView, forceFull);
}

animationFull.onchange = () => {
  forceFull = animationFull.checked;
  if (forceFull) guardado.escribir("ambient-full", "yes");
  else guardado.borrar("ambient-full");
  syncAnimations();
};

animationToggle.onchange = async () => {
  if (savingAnimations || reducedMotion.matches) {
    syncAnimations();
    return;
  }
  animationStatus.textContent = "";
  lightStart = false;
  const previous = animations;
  animations = animationToggle.checked;
  savingAnimations = true;
  syncAnimations();
  try {
    await updateAnimationPreference(animations);
  } catch (error) {
    animations = previous;
    animationStatus.textContent = errorMessage(error);
  } finally {
    savingAnimations = false;
    syncAnimations();
  }
};
reducedMotion.addEventListener("change", syncAnimations);
$("btn-recorrido").onclick = () => {
  shortcutDialog.close();
  startTour($("btn-atajos"));
};

function openShortcuts() {
  if (document.querySelector("dialog[open], .dialogo-fondo:not([hidden])")) return;
  shortcutDialog.showModal();
}
$("btn-atajos").onclick = openShortcuts;
document.addEventListener("keydown", (event) => {
  if (!isShortcutHelp(event) || shortcutDialog.open) return;
  openShortcuts();
  if (shortcutDialog.open) event.preventDefault();
});

$("btn-continuar").onclick = continuePath;
$("btn-leer").onclick = () => {
  if (mapa?.unidades.length) return abrirLector(lector?.unidad ?? mapa.actual ?? mapa.unidades[0].numero);
};
$("btn-practicar").onclick = irAPractica;
$("btn-probar-reto").onclick = tryChallenge;
$("btn-bienvenida-ia").onclick = () => openSettings("ai");
$("btn-reintentar").onclick = retryRunner;
$("btn-mesa-reintentar").onclick = retryRunner;
for (const id of ["btn-cancelar-run", "btn-mesa-cancelar-run"] as const) {
  $(id).onclick = () => runner?.cancelar?.();
}
$("btn-run").onclick = ejecutar;
$("btn-mesa-run").onclick = ejecutarMesa;
$("btn-mesa-chat-nuevo").onclick = () => chatMesa.vaciar();
$("btn-reto-seccion").onclick = retoDeSeccion;
$("lector-mapa").onclick = () => irAlMapa();
$("lector-anterior").onclick = () => moverSeccion(-1);
$("lector-siguiente").onclick = () => moverSeccion(1);
$("lector-leccion").addEventListener("scroll", lessonAtEnd, { passive: true });
$("lector-seccion").onchange = () => {
  queueMicrotask(paintGuideButton);
  const reading = lector;
  if (!reading) return;
  const { value } = $("lector-seccion");
  if (value === "") {
    reading.indice = null;
    if (reading.mode === "lesson") $("lector-leccion").scrollTop = 0;
    else if (reading.mode === "book" && reading.chapterUrl) {
      $("lector-libro-html").src = reading.chapterUrl + "#chapter-start";
    } else if (mapa && reading.mode === "pdf") {
      const page = mapa.unidades.find((unit) => unit.numero === reading.unidad)?.pagina;
      goToPdfPage(page ?? 1);
    }
  } else {
    irASeccion(Number(value));
  }
};
$("lector-practicar").onclick = () => editorMesa.focus();
$("btn-volver-libro").onclick = () => { if (lector) abrirLector(lector.unidad); };
$("btn-ayuda").onclick = abrirChat;
$("btn-pista").onclick = pedirPista;
$("btn-explicar").onclick = explainChallenge;
$("btn-chat-nuevo").onclick = () => {
  chatReto.vaciar();
  if (reto) { $("nivel").value = "1"; guardado.borrar("nivel:" + reto.id); }
};
$("btn-revisar").onclick = pedirRevision;
$("btn-reiniciar").onclick = $("btn-mesa-reiniciar").onclick = () => {
  $("texto-reiniciar").textContent = t(currentView === "lector" ? "resetDeskConfirm" : "resetConfirm");
  $("dialogo").hidden = false;
};
$("dialogo-no").onclick = () => { $("dialogo").hidden = true; };
$("dialogo-si").onclick = async () => {
  const isDesk = currentView === "lector";
  const key = isDesk ? deskDraft : challengeDraft;
  const target = isDesk ? lector : reto;
  if (!key || !target) return;
  const oldKey = "oldKey" in target ? target.oldKey : "codigo:" + target.id;
  const cm = isDesk ? editorMesa : editor;
  const input = $("mesa-entrada");
  $("dialogo-si").disabled = true;
  cm.setOption("readOnly", true);
  if (isDesk) input.readOnly = true;
  if (await drafts.reset(key, oldKey) && key === (isDesk ? deskDraft : challengeDraft)) {
    if (isDesk) deskDraft = null;
    else challengeDraft = null;
    if ("codigo_inicial" in target) {
      lockedLines.setCode(target.codigo_inicial, target.lineas_bloqueadas ?? []);
      challengeDraft = key;
    } else {
      cm.setValue("");
      cm.clearHistory();
      input.value = "";
      deskDraft = key;
    }
  }
  cm.setOption("readOnly", false);
  if (isDesk) input.readOnly = false;
  $("dialogo-si").disabled = false;
  $("dialogo").hidden = true;
};
$("btn-generar").onclick = () => abrirGenerador();
$("gen-cancelar").onclick = () => { $("dialogo-generar").hidden = true; };
$("form-generar").onsubmit = generarReto;
$("btn-mapa").onclick = () => { if (mapa) irAlMapa(); };
$("btn-config-ia").onclick = () => openSettings();
$("btn-nueva-ruta").onclick = abrirNuevaRuta;
$("btn-vacia-nueva").onclick = abrirNuevaRuta;
$("ruta-cancelar").onclick = () => { $("dialogo-ruta").hidden = true; };
$("form-ruta").onsubmit = crearRuta;
$("selector").onchange = () => {
  const { value } = $("selector");
  if (value) abrirReto(value);
};
$("selector-ruta").onchange = () => elegirRuta($("selector-ruta").value);

async function refreshLanguage() {
  renderAIButtons();
  wizard.render();
  pintarBotonAutocompletar();
  setRunnerStatus(...runnerStatus);
  renderWelcome();
  languageManager.renderSettings();
  paintDraftStatus();
  paintUpdate();
  editor.getInputField().setAttribute("aria-label", t("codeEditor"));
  editorMesa.getInputField().setAttribute("aria-label", t("codeEditor"));
  chatMesa.pintar();
  chatReto.pintar();
  const languages = $("ruta-lenguaje").options;
  if (languages.length) {
    languages[0].textContent = t("noLanguage");
    for (const option of [...languages].slice(1)) {
      option.textContent = option.dataset.languageName + (option.disabled ? t("runnerUnavailable") : "");
    }
  }
  await cargarRutas();
  if (!rutaId) return;

  await cargarMapa();
  await cargarRetos();
  if (!$("dialogo-generar").hidden) renderGenerationUnits();
  const reading = lector;
  if (reading) {
    const unit = mapa?.unidades.find((item) => item.numero === reading.unidad);
    if (unit) {
      await renderReading(unit, reading, reading.indice);
      if (lector === reading) {
        pintarRetosLector();
        if (currentView === "lector") document.title = unit.titulo + " · Dojo";
        if (reading.ultimo && !corriendo) {
          $("mesa-salida").textContent = reading.ultimo.salida || t("noStdout");
        }
      }
    }
  }
  if (currentView === "practica" && reto) {
    const id = reto.id;
    const translated = await api<Challenge>("/api/retos/" + encodeURIComponent(id));
    if (currentView === "practica" && reto?.id === id) {
      reto = translated;
      renderChallenge($("pistas").querySelectorAll(".revelada").length);
      pintarChips();
      pintarCaso();
      if (!corriendo) paintRunSummary();
    }
  } else if (currentView === "practica") {
    showPractice();
  } else if (currentView === "mapa" && mapa) {
    document.title = mapa.titulo + " · Dojo";
  }
}

const languagePicker = $("selector-idioma");
const profile = await api<Profile>("/api/perfil?browser_lang=" + browserLanguage(navigator.language));
animations = profile.animaciones;
// A modest computer starts without animations until the learner chooses in
// Settings. A classmate had to find that switch because the app felt slow.
if (!profile.animaciones_elegidas && modestComputer()) {
  animations = false;
  lightStart = true;
  animationNotice.hidden = false;
  animationNotice.dataset.i18n = "animationsLowEnd";
  animationNotice.textContent = t("animationsLowEnd");
}
syncAnimations();
const updateToggle = $("buscar-actualizaciones");
let updateVersion: string | null = null;
let updateRequest = 0;
language = profile.idioma;
setMessages(await loadMessages(language));
translatePage(language);
if (profile.terminal_en_app) {
  const notice = $("terminal-running");
  async function watchTerminal() {
    try {
      await pollTerminalCheck(api, async (tool, status) => {
        if (tool === "python") {
          const python = await api<LanguageStatus>("/api/python-wasm");
          if (!python.disponible) {
            const size = new Intl.NumberFormat(language, { maximumFractionDigits: 1 })
              .format((python.download_bytes ?? 0) / 1_000_000);
            if (!window.confirm(t("languageConsent",
              { language: python.nombre, download: t("languageDownload", { size }) }))) {
              throw localizedError("terminalPythonDownload");
            }
            await api("/api/python-wasm", { metodo: "POST" });
          }
        }
        return crearRunner(tool, status, () => language, true);
      }, (active) => { notice.hidden = !active; });
    } catch { /* A closed or reloaded page is handled by the server deadline. */ }
    setTimeout(watchTerminal, 1000);
  }
  void watchTerminal();
}
editor.getInputField().setAttribute("aria-label", t("codeEditor"));
editorMesa.getInputField().setAttribute("aria-label", t("codeEditor"));
languagePicker.value = language;
updateToggle.checked = profile.buscar_actualizaciones;
$("version-dojo").textContent = "Dojo " + profile.version;
$("settings-version").textContent = $("version-dojo").textContent;
pintarBotonAutocompletar();

function paintUpdate() {
  const notice = $("aviso-actualizacion");
  notice.hidden = !updateToggle.checked || !updateVersion;
  $("version-disponible").textContent = updateVersion ? t("newVersion", { version: updateVersion }) : "";
}

async function checkBrowserUpdate() {
  const request = ++updateRequest;
  if (profile.escritorio || !updateToggle.checked) return;
  try {
    const { version } = await api<{ version: string | null }>("/api/actualizaciones", { metodo: "POST" });
    if (request !== updateRequest) return;
    updateVersion = version;
    paintUpdate();
  } catch { /* Offline checks are optional. */ }
}

updateToggle.onchange = async () => {
  const enabled = updateToggle.checked;
  updateToggle.disabled = true;
  $("estado-actualizaciones").textContent = "";
  try {
    await api("/api/perfil", { metodo: "POST", cuerpo: { buscar_actualizaciones: enabled } });
    paintUpdate();
    void checkBrowserUpdate();
  } catch (error) {
    updateToggle.checked = !enabled;
    $("estado-actualizaciones").textContent = errorMessage(error);
  } finally {
    updateToggle.disabled = false;
  }
};

async function changeLanguage(nextLanguage: string) {
  if (nextLanguage === language) return;
  const status = $("estado-idioma");
  languagePicker.disabled = true;
  status.textContent = "";
  try {
    const dictionary = await loadMessages(nextLanguage);
    await api("/api/perfil", { metodo: "POST", cuerpo: { idioma: nextLanguage } });
    language = nextLanguage;
    setMessages(dictionary);
    translatePage(language);
    await refreshLanguage();
  } catch (error) {
    status.textContent = errorMessage(error);
  } finally {
    languagePicker.value = language ?? profile.idioma;
    languagePicker.disabled = false;
  }
}
languagePicker.onchange = () => changeLanguage(languagePicker.value);

// ---------- Arranque ----------
renderAIButtons();
refreshAI().catch(() => {});
const [activa] = await Promise.all([cargarRutas(), languageManager.refresh()]);
if (activa) await cambiarRuta(activa, { vista: "ninguna" });
updateNavigation();
// Opens the view named in the URL hash: at startup and on the back and forward buttons.
async function routeFromHash() {
  const hash = location.hash.slice(1);
  if (hash === "inicio") {
    irABienvenida();
  } else if (rutaId && hash.startsWith("reto=")) {
    await abrirReto(decodeURIComponent(hash.slice(5)));
  } else if (rutaId && hash.startsWith("leer=")) {
    await abrirLector(Number(hash.slice(5)));
  } else if (rutaId && hash === "practicar") {
    await irAPractica();
  } else if (rutaId && (hash === "mapa" || !showWelcome({
    map: mapa, routes: rutas, visited: guardado.leer("visited"),
  }))) {
    irAlMapa();
  } else {
    irABienvenida();
  }
}

restoringHash = true;
try {
  await routeFromHash();
} finally {
  restoringHash = false;
}
if (!profile.recorrido_visto) startTour($("vista-vacia").hidden ? undefined : $("bienvenida-titulo"));
$("btn-inicio").onclick = irABienvenida;
window.addEventListener("popstate", () => {
  restoringHash = true;
  void routeFromHash().finally(() => { restoringHash = false; });
});
void checkBrowserUpdate();
