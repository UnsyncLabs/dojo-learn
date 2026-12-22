// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import { errorMessage, t } from "./i18n.js";
import type { AIStatus, Api } from "./types/api.js";
import type { DojoElements } from "./types/dom.js";
import { store } from "./store.js";

// These controls are declared in index.html.
function byId<K extends string>(id: K): K extends keyof DojoElements ? DojoElements[K] : HTMLElement {
  return document.getElementById(id) as K extends keyof DojoElements ? DojoElements[K] : HTMLElement;
}

interface ConnectionJob {
  provider: string;
  action: "install" | "login";
  state: string;
  detail?: string;
  exit_code?: number;
}

interface ConnectionStatus {
  job: ConnectionJob | null;
  tested: string | null;
}

interface ConnectionDetails {
  installed: boolean;
  session: "signed_in" | "signed_out" | "unknown";
  installer: string | null;
  download_page: string | null;
  login_command: string | null;
  unavailable?: string;
}

interface ProviderCard {
  title: HTMLElement;
  account: HTMLElement;
  steps: HTMLElement;
  help: HTMLElement;
  install: HTMLButtonElement;
  download: HTMLAnchorElement;
  login: HTMLButtonElement;
  test: HTMLButtonElement;
  cancel: HTMLButtonElement;
}
const base = "/api/ia/conexion";
const providers = ["claude_cli", "codex_cli", "antigravity_cli"];
const freeCards = ["gemini", "groq"] as const;
type FreeCard = typeof freeCards[number];
export type SettingsSection = "general" | "components" | "ai" | "terminal";

function steps(container: HTMLElement, entries: [label: string, value: string, done: boolean | undefined][]) {
  // Text and color both convey the state of each step.
  container.replaceChildren(...entries.map(([label, value, done]) => {
    const item = document.createElement("li");
    const title = document.createElement("span");
    const state = document.createElement("strong");
    title.textContent = t(label);
    state.textContent = t(value);
    item.dataset.done = done ? "true" : "false";
    item.append(title, state);
    return item;
  }));
}

interface ModelPreferences {
  modelo: string | null;
  opciones: string[];
  nivel_modelos: { rapido: string | null; listo: string | null };
  respaldo_flash?: boolean | null;
  url?: string;
}

interface AISettings {
  por_proveedor: Record<string, ModelPreferences>;
  prioridad: PriorityEntry[];
  claves_configuradas: string[];
  claves_almacenamiento: Record<string, "keyring" | "file" | undefined>;
  claves_conflicto: string[];
  llavero_estado: "ready" | "locked" | "unavailable" | "file";
  respaldo_proveedor_gratis: boolean;
}

interface PriorityEntry {
  proveedor: string;
  activo: boolean;
  gratis?: boolean;
}

export function providerNames(providers: string[]) {
  return providers.map(provider => t(`aiProvider.${provider}`)).join(" → ");
}

export function aiRecipients(status: AIStatus) {
  return providerNames(status.proveedores ?? (status.proveedor ? [status.proveedor] : []));
}

export function priorityRows(entries: PriorityEntry[], busy: boolean, change: (index: number, action: string) => void,
  freeFallback = false) {
  return entries.map((entry, index) => {
    const row = document.createElement("li");
    const controls = document.createElement("div");
    const name = t(`aiProvider.${entry.proveedor}`);
    const label = document.createElement("label");
    const enabled = document.createElement("input");
    enabled.type = "checkbox";
    enabled.id = `ai-priority-${entry.proveedor}-toggle`;
    const suspended = entry.gratis && !freeFallback;
    enabled.checked = entry.activo && !suspended;
    enabled.disabled = busy || Boolean(suspended);
    enabled.onchange = () => change(index, "toggle");
    const provider = document.createElement("span");
    provider.textContent = entry.gratis ? t("aiPriorityFree", { name }) : name;
    label.append(enabled, provider);
    // The position is drawn here, not by the list marker: WebKitGTK paints the
    // marker over the checkbox when the item holds a grid.
    const position = document.createElement("span");
    position.className = "ai-priority-position";
    position.setAttribute("aria-hidden", "true");
    position.textContent = `${index + 1}.`;
    controls.append(position, label);
    for (const [action, offset, arrow] of [["up", -1, "↑"], ["down", 1, "↓"]] as const) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn";
      button.id = `ai-priority-${entry.proveedor}-${action}`;
      button.textContent = arrow;
      button.setAttribute("aria-label", t(action === "up" ? "aiPriorityUp" : "aiPriorityDown", { name }));
      button.disabled = busy || !entries[index + offset];
      button.onclick = () => change(index, action);
      controls.append(button);
    }
    row.append(controls);
    return row;
  });
}

const modelsByTier = "@tiers";

class ModelPicker {
  private select: HTMLSelectElement;
  private input?: HTMLInputElement;
  private custom?: HTMLElement;
  private fallback?: HTMLInputElement;
  private fallbackLabel?: HTMLElement;
  private fallbackPreference: boolean | null = null;
  private savedModel = "";
  private provider = "";

  constructor(private suffix: "" | "-gemini" | "-groq") {
    this.select = byId(`ia-modelo${suffix}`);
    this.select.onchange = () => this.render();
    if (suffix === "-groq") return;
    this.input = byId(`ia-modelo-id${suffix}`);
    this.custom = byId(`ia-modelo-otro${suffix}`);
    this.fallback = byId(`ia-respaldo${suffix}`);
    this.fallbackLabel = byId(`ia-respaldo-opcion${suffix}`);
    this.input.oninput = () => this.render();
    this.fallback.onchange = () => { this.fallbackPreference = this.fallback!.checked; };
  }

  load(provider: string, preferences: ModelPreferences) {
    this.provider = provider;
    this.savedModel = preferences.modelo ?? "";
    this.fallbackPreference = preferences.respaldo_flash ?? null;
    const { opciones, nivel_modelos } = preferences;
    const separateTiers = Boolean(nivel_modelos.rapido && nivel_modelos.listo
      && nivel_modelos.rapido !== nivel_modelos.listo);
    const options = opciones.map((model) => new Option(model, model));
    if (separateTiers) options.unshift(new Option("", modelsByTier));
    if (this.input) options.push(new Option("", ""));
    this.select.replaceChildren(...options);
    this.select.value = separateTiers ? modelsByTier : opciones.includes(this.savedModel) ? this.savedModel
      : this.input ? "" : opciones[0];
    if (this.input) {
      this.input.value = this.select.value ? "" : this.savedModel;
      this.input.pattern = provider === "openrouter_api" ? "[A-Za-z0-9._\\/\\-]+(?::[A-Za-z0-9_\\-]+)?"
        : provider === "local_api" ? "[A-Za-z0-9._\\/\\-]+(?::[A-Za-z0-9._\\-]+)?(?:@[A-Za-z0-9._\\-]+)?"
          : "[A-Za-z0-9._\\/\\-]{1,100}";
    }
    this.render();
  }

  private get model() {
    return this.select.value === modelsByTier ? this.savedModel : this.select.value || this.input?.value || "";
  }

  render(disabled = this.select.disabled) {
    this.select.disabled = disabled;
    for (const option of this.select.options) {
      const key = option.value === modelsByTier ? "aiModelsByTier"
        : option.value ? `aiModelOption.${option.value}` : "aiOtherModel";
      const label = t(key);
      option.textContent = label === key ? option.value : label;
    }
    if (this.custom && this.input && this.fallback && this.fallbackLabel) {
      this.custom.hidden = Boolean(this.select.value);
      this.input.required = !this.custom.hidden;
      this.input.disabled = disabled || this.custom.hidden;
      this.fallbackLabel.hidden = this.provider !== "gemini_api";
      this.fallback.disabled = disabled || this.fallbackLabel.hidden || this.model === "gemini-3.8-flash";
      this.fallback.checked = this.model !== "gemini-3.8-flash"
        && (this.fallbackPreference ?? this.model === "gemini-4-hydrogen");
    }
    if (!this.suffix) {
      byId("ia-modelo-requerido").hidden = this.provider !== "openai_api";
      byId("ia-cupo-openrouter").hidden = this.provider !== "openrouter_api";
    }
  }

  settings() {
    if (this.input && !this.input.reportValidity()) return null;
    return {
      ...(this.select.value !== modelsByTier && { modelo: this.model }),
      ...(this.provider === "gemini_api" && this.fallbackPreference !== null
        ? { respaldo_flash: this.fallbackPreference } : {}),
    };
  }
}

export class AIWizard {
  private dialog = byId("dialogo-ia");
  private tabs = [...this.dialog.querySelectorAll<HTMLButtonElement>('[role="tab"]')];
  private provider = byId("ia-proveedor");
  private key = byId("ia-clave");
  private order = byId("ia-prioridad");
  private recipients = byId("ia-destinatarios");
  private freeFallback = byId("ia-respaldo-gratis");
  private settings: AISettings | null = null;
  private apiModel = new ModelPicker("");
  private localUrl = byId("ia-url-local");
  private localModels: string[] = [];
  private freeModels = { gemini: new ModelPicker("-gemini"), groq: new ModelPicker("-groq") };
  private modelPreferences: AISettings["por_proveedor"] | null = null;
  private message = byId("ia-estado");
  private cards: Record<string, ProviderCard> = {};
  private details: Partial<Record<string, ConnectionDetails>> = {};
  private notice: { key?: string; error?: string } | null = null;
  private actionCard?: FreeCard;
  private accepted = new Set<string>();
  private job: ConnectionJob | null = null;
  private tested: string | null = null;
  private pending = false;
  private loading = false;
  private loadAgain = false;
  private detectAgain = false;
  private refreshKeyringAgain = false;
  private timer?: ReturnType<typeof setTimeout>;

  constructor(private api: Api, private current: () => AIStatus, private refresh: () => Promise<void>) {
    const layout = matchMedia("(width < 700px)");
    const tablist = this.dialog.querySelector('[role="tablist"]')!;
    const syncOrientation = () => tablist.setAttribute("aria-orientation", layout.matches ? "horizontal" : "vertical");
    syncOrientation();
    layout.addEventListener("change", syncOrientation);
    this.tabs.forEach((tab, index) => {
      tab.onclick = () => this.selectTab(tab);
      tab.onkeydown = (event) => {
        const previous = event.key === "ArrowUp" || (layout.matches && event.key === "ArrowLeft");
        const next = event.key === "ArrowDown" || (layout.matches && event.key === "ArrowRight");
        if (!previous && !next) return;
        event.preventDefault();
        const count = this.tabs.length;
        const selected = this.tabs[(index + (previous ? count - 1 : 1)) % count];
        this.selectTab(selected);
        selected.focus();
      };
    });
    for (const provider of providers) {
      const card = byId("ia-tarjeta").content.firstElementChild!.cloneNode(true) as HTMLElement;
      const title = card.querySelector("h3")!;
      title.id = `ia-${provider}`;
      card.setAttribute("aria-labelledby", title.id);
      const get = <T extends HTMLElement>(suffix: string) => card.querySelector<T>(".ai-" + suffix)!;
      this.cards[provider] = {
        title, account: get("card-account"), steps: get("steps"), help: get("card-help"),
        install: get("install"), download: get("download"), login: get("login"),
        test: get("test"), cancel: get("cancel"),
      };
      this.cards[provider].install.onclick = () => this.install(provider);
      this.cards[provider].login.onclick = () => this.start(provider, "login");
      this.cards[provider].test.onclick = () => this.use(provider, true);
      this.cards[provider].cancel.onclick = () => this.cancel();
      byId("ia-tarjetas").insertBefore(card, byId("ia-tarjeta-api"));
    }

    byId("ia-cerrar").onclick = () => this.dialog.close();
    byId("ia-detectar").onclick = () => {
      this.notice = null;
      this.actionCard = undefined;
      this.settings = null;
      this.modelPreferences = null;
      this.load(true, true);
    };
    this.dialog.onclose = () => {
      clearTimeout(this.timer);
      this.key.value = "";
      for (const card of freeCards) byId(`ia-clave-${card}`).value = "";
    };
    this.provider.onchange = () => {
      this.key.value = "";
      this.loadApiModel();
      this.render();
      if (this.provider.value === "local_api" && !this.localModels.length) void this.findLocalModels();
    };
    byId("form-ia").onsubmit = (event) => {
      event.preventDefault();
      this.use(this.provider.value, false);
    };
    for (const card of freeCards) {
      byId(`form-ia-${card}`).onsubmit = (event) => {
        event.preventDefault();
        this.use(`${card}_api`, true, card);
      };
      byId(`ia-borrar-${card}`).onclick = () => this.removeKey(`${card}_api`, card);
    }
    byId("ia-borrar-api").onclick = () => this.removeKey(this.provider.value);
    byId("ia-local-buscar").onclick = () => void this.findLocalModels();
    byId("ia-probar").onclick = () => this.use(this.provider.value, true);
    this.freeFallback.onchange = () => {
      const enabled = this.freeFallback.checked;
      void this.act(async () => {
        await this.api("/api/perfil", { metodo: "POST", cuerpo: { respaldo_proveedor_gratis: enabled } });
        this.settings = null;
        await this.refresh();
      });
    };
    byId("ia-apagar").onclick = () => this.use(null, false);
  }

  private selectTab(selected: HTMLElement) {
    for (const tab of this.tabs) {
      const active = tab === selected;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      byId(tab.getAttribute("aria-controls")!).hidden = !active;
    }
  }

  open(section?: SettingsSection) {
    if (section) this.selectTab(byId(`settings-tab-${section}`));
    if (this.dialog.open) return;
    const active = this.current().proveedor;
    if (active && [...this.provider.options].some(option => option.value === active)) this.provider.value = active;
    this.notice = null;
    this.settings = null;
    this.modelPreferences = null;
    if (!this.pending) this.actionCard = undefined;
    this.dialog.showModal();
    this.load(true);
  }

  private loadApiModel() {
    if (!this.modelPreferences) return;
    const provider = this.provider.value;
    const preferences = this.modelPreferences[provider];
    if (provider !== "local_api") {
      this.apiModel.load(provider, preferences);
      return;
    }
    if (!this.localUrl.value) this.localUrl.value = preferences.url ?? "";
    // The local server's own list, plus the saved model if it is not there yet.
    const saved = preferences.modelo;
    const options = saved && !this.localModels.includes(saved) ? [saved, ...this.localModels] : this.localModels;
    this.apiModel.load(provider, { ...preferences, opciones: options });
  }

  private findLocalModels() {
    const url = this.localUrl.value.trim();
    if (!this.localUrl.reportValidity() || !url) return;
    return this.act(async () => {
      try {
        const { modelos } = await this.api<{ modelos: string[] }>("/api/ia/local/modelos", {
          metodo: "POST", cuerpo: { url },
        });
        this.localModels = modelos;
      } catch {
        this.localModels = [];
        this.notice = { key: "aiLocalUnreachable" };
        return;
      }
      this.loadApiModel();
      this.notice = this.localModels.length
        ? { error: t("aiLocalFound", { count: this.localModels.length }) } : { key: "aiLocalNone" };
    }, "aiTesting");
  }

  async load(detect = false, refreshKeyring = false) {
    if (this.loading) {
      this.loadAgain = true;
      this.detectAgain ||= detect;
      this.refreshKeyringAgain ||= refreshKeyring;
      return;
    }
    clearTimeout(this.timer);
    this.loading = true;
    this.render();
    try {
      if (refreshKeyring) {
        this.settings = await this.api<AISettings>("/api/ia/redetectar", { metodo: "POST" });
        await this.refresh();
      } else if (!this.settings) {
        this.settings = await this.api<AISettings>("/api/ia");
      }
      const { job, tested } = await this.api<ConnectionStatus>(base);
      if (!this.modelPreferences) {
        this.modelPreferences = this.settings.por_proveedor;
        this.loadApiModel();
        for (const card of freeCards) {
          const provider = `${card}_api`;
          this.freeModels[card].load(provider, this.modelPreferences[provider]);
        }
      }
      const completed = this.job?.state === "running" && job?.state !== "running";
      this.job = job;
      this.tested = tested;
      if (detect || completed) {
        const details = await Promise.all(providers.map((provider) => this.api<ConnectionDetails>(`${base}/${provider}`)));
        this.details = Object.fromEntries(providers.map((provider, index) => [provider, details[index]]));
      }
    } catch (error) {
      this.notice = { error: errorMessage(error) };
    } finally {
      this.loading = false;
      this.render();
      if (this.dialog.open) {
        if (this.loadAgain) {
          const detectAgain = this.detectAgain;
          this.loadAgain = false;
          const refreshKeyringAgain = this.refreshKeyringAgain;
          this.detectAgain = false;
          this.refreshKeyringAgain = false;
          this.load(detectAgain, refreshKeyringAgain);
        } else if (this.job?.state === "running") {
          this.timer = setTimeout(() => this.load(), 2000);
        }
      }
    }
  }

  render() {
    if (!this.dialog.open) return;
    const current = this.current();
    const running = this.job?.state === "running";
    const busy = this.pending || running;
    byId("ia-detectar").disabled = busy || this.loading;
    for (const [provider, card] of Object.entries(this.cards)) {
      const info = this.details[provider];
      const installed = Boolean(info?.installed);
      const signed = info?.session === "signed_in" || (info?.session === "unknown" && this.tested === provider);
      const ownJob = this.job?.provider === provider ? this.job : null;
      const installFailed = ownJob?.action === "install"
        && ["failed", "timeout"].includes(ownJob.state);
      card.title.textContent = t("aiCard." + provider);
      card.account.textContent = t("aiAccount." + provider);
      card.steps.hidden = Boolean(info?.unavailable);
      steps(card.steps, [
        ["aiStepInstalled", !info ? "aiUnknown" : installed ? "aiYes" : "aiNo", installed],
        ["aiStepSignedIn", signed ? "aiYes" : info?.session === "signed_out" ? "aiNo" : "aiUnknown", signed],
        ["aiStepTested", this.tested === provider ? "aiYes" : "aiNo", this.tested === provider],
      ]);
      card.install.hidden = !info || installed || !info?.installer;
      card.install.textContent = t("aiInstall");
      card.install.disabled = busy;
      card.download.hidden = !info?.download_page || installed || (Boolean(info?.installer) && !installFailed);
      card.download.textContent = t("aiDownload");
      if (info?.download_page) card.download.href = info.download_page;
      card.login.hidden = !installed || (signed && provider !== "antigravity_cli");
      card.login.disabled = busy;
      card.login.textContent = t(signed ? "aiSignInAgain" : "aiSignIn");
      card.test.hidden = !installed;
      card.test.disabled = busy || info?.session === "signed_out";
      card.test.textContent = t("aiTest");
      card.cancel.hidden = !ownJob || !running;
      card.cancel.disabled = this.pending;
      card.cancel.textContent = t("cancel");
      const help = info?.unavailable ?? (ownJob && ["running", "failed", "cancelled", "timeout"].includes(ownJob.state)
        ? `aiJob.${ownJob.action}.${ownJob.detail ?? ownJob.state}`
        : info && !installed && !info.installer ? "aiManualInstall"
          : current.proveedor === provider ? "aiActive" : null);
      const messages = help ? [t(help, { code: ownJob?.exit_code ?? "" })] : [];
      if (installed && info?.login_command && !signed && !running) {
        messages.push(t("aiAgyLogin", { command: info.login_command }));
      }
      const helpText = messages.join(" ");
      if (card.help.textContent !== helpText) card.help.textContent = helpText;
      card.help.hidden = !helpText;
    }

    const modelDisabled = busy || !this.modelPreferences;
    for (const card of freeCards) {
      const provider = `${card}_api`;
      const active = Boolean(this.settings?.claves_configuradas.includes(provider));
      const status = byId(`ia-${card}-activo`);
      const key = byId(`ia-clave-${card}`);
      const location = this.renderKeyStorage(provider, status, byId(`ia-borrar-${card}`), busy);
      status.hidden = !active;
      if (active && !location) {
        status.textContent = t("aiFreeConnected", { provider: card === "gemini" ? "Gemini" : "Groq" });
      }
      key.required = !active;
      key.placeholder = active ? t("aiGeminiKeySaved") : "";
      key.disabled = busy;
      byId(`ia-guardar-${card}`).disabled = modelDisabled;
      this.freeModels[card].render(modelDisabled);
    }

    const local = this.provider.value === "local_api";
    byId("ia-local-opcion").hidden = !local;
    byId("ia-clave-opcion").hidden = local;
    this.localUrl.disabled = byId("ia-local-buscar").disabled = busy;
    const apiActive = local || Boolean(this.settings?.claves_configuradas.includes(this.provider.value));
    this.renderKeyStorage(this.provider.value, byId("ia-api-almacenamiento"), byId("ia-borrar-api"), busy);
    const apiTested = this.tested === this.provider.value;
    steps(byId("ia-api-pasos"), [
      ["aiStepInstalled", "aiNotNeeded", true],
      ["aiStepSignedIn", local ? "aiNotNeeded" : apiActive ? "aiKeyReady" : "aiKeyOption", apiActive],
      ["aiStepTested", apiTested ? "aiYes" : "aiNo", apiTested],
    ]);
    for (const id of [
      "ia-proveedor", "ia-clave", "ia-guardar", "ia-probar", "ia-apagar",
    ] as const) {
      byId(id).disabled = busy;
    }
    this.apiModel.render(modelDisabled);
    byId("ia-guardar").disabled ||= modelDisabled;
    byId("ia-probar").disabled ||= modelDisabled;
    byId("ia-apagar").disabled ||= !this.settings?.prioridad.some(entry => entry.activo);
    const priority = this.priorityEntries();
    const freeFallback = this.settings?.respaldo_proveedor_gratis === true;
    this.freeFallback.checked = freeFallback;
    this.freeFallback.disabled = busy || this.loading || !this.settings;
    const disclosed = providerNames(priority.filter(entry => entry.activo && (freeFallback || !entry.gratis))
      .map(entry => entry.proveedor));
    this.order.replaceChildren(...priorityRows(priority, busy || this.loading, (index, action) => {
      void this.changePriority(priority, index, action);
    }, freeFallback));
    this.recipients.textContent = t(disclosed ? "aiPriorityDisclosure" : "aiPriorityEmpty", { providers: disclosed });
    const message = this.notice?.error || t(this.notice?.key || current.motivo || "ai_ready");
    const footer = [];
    if (!this.actionCard || !this.notice) footer.push(message);
    if (this.settings?.llavero_estado === "locked") footer.push(t("aiKeyringLocked"));
    const footerText = footer.join(" ");
    if (this.message.textContent !== footerText) this.message.textContent = footerText;
    for (const card of freeCards) {
      const status = byId(`ia-estado-${card}`);
      const text = this.actionCard === card && this.notice ? message : "";
      if (status.textContent !== text) status.textContent = text;
    }
  }

  private renderKeyStorage(provider: string, status: HTMLElement, button: HTMLButtonElement, busy: boolean) {
    const location = this.settings?.claves_almacenamiento[provider];
    const messages = location ? [t(`aiKeyStorage.${location}`)] : [];
    if (this.settings?.claves_conflicto.includes(provider)) messages.push(t("aiKeyringConflict"));
    status.textContent = messages.join(" ");
    status.hidden = button.hidden = !location;
    button.disabled = busy;
    return location;
  }

  private removeKey(provider: string, card?: FreeCard) {
    if (!window.confirm(t("aiDeleteKeyConfirm", { provider: t(`aiProvider.${provider}`) }))) return;
    return this.act(async () => {
      await this.api(`/api/ia/claves/${encodeURIComponent(provider)}`, { metodo: "DELETE" });
      this.settings = null;
      this.tested = null;
      await this.refresh();
    }, undefined, card);
  }

  private priorityEntries(): PriorityEntry[] {
    if (!this.settings) return [];
    const active = this.settings.prioridad;
    const connected = [
      ...this.settings.claves_configuradas,
      ...providers.filter(provider => this.details[provider]?.session === "signed_in" || this.tested === provider),
    ];
    return [...active, ...connected.filter(provider => !active.some(entry => entry.proveedor === provider))
      .map(proveedor => ({ proveedor, activo: false }))];
  }

  private async changePriority(entries: PriorityEntry[], index: number, action: string) {
    const entry = entries[index];
    if (action === "toggle") {
      if (!entry.activo && providers.includes(entry.proveedor) && !this.agree(entry.proveedor)) {
        this.render();
        byId(`ai-priority-${entry.proveedor}-toggle`)?.focus();
        return;
      }
      entries[index] = { ...entry, activo: !entry.activo };
    } else {
      const next = action === "up" ? index - 1 : index + 1;
      [entries[index], entries[next]] = [entries[next], entries[index]];
    }
    await this.act(async () => {
      const priority = await this.api<PriorityEntry[]>("/api/ia/prioridad", { metodo: "PUT", cuerpo: entries });
      if (this.settings) this.settings.prioridad = priority;
      await this.refresh();
    });
    const control = byId(`ai-priority-${entry.proveedor}-${action}`) as HTMLButtonElement | null;
    (control?.disabled ? byId(`ai-priority-${entry.proveedor}-toggle`) : control)?.focus();
  }

  async act(operation: () => Promise<unknown>, key?: string, card?: FreeCard) {
    if (this.pending) return;
    this.pending = true;
    this.actionCard = card;
    this.notice = key ? { key } : null;
    this.render();
    try {
      await operation();
    } catch (error) {
      this.notice = { error: errorMessage(error) };
    } finally {
      this.pending = false;
      await this.load();
    }
  }

  start(provider: string, action: ConnectionJob["action"]) {
    return this.act(async () => {
      await this.api(`${base}/${provider}/${action}`, { metodo: "POST" });
      this.job = { provider, action, state: "running" };
    });
  }

  install(provider: string) {
    const installer = this.details[provider]?.installer;
    if (installer && window.confirm(t("aiInstallConfirm", {
      name: t("aiCard." + provider), url: installer,
    }))) this.start(provider, "install");
  }

  cancel() {
    return this.act(() => this.api(`${base}/cancelar`, { metodo: "POST" }));
  }

  agree(provider: string) {
    const storageKey = `ai-disclosure-v2:${provider}`;
    if (store.read(storageKey) === "yes") return true;
    if (this.accepted.has(provider)) return true;
    const claude = provider === "claude_cli" ? "\n\n" + t("aiClaudeTerms") : "";
    if (!window.confirm(t("aiSubscriptionDisclosure", { provider: t(`aiProvider.${provider}`) }) + claude)) return false;
    this.accepted.add(provider);
    store.write(storageKey, "yes");
    return true;
  }

  async use(provider: string | null, probe: boolean, card?: FreeCard) {
    const subscription = provider !== null && providers.includes(provider);
    if (subscription && !this.agree(provider)) return;
    const isApi = provider !== null && !subscription;
    const input = card ? byId(`ia-clave-${card}`) : this.key;
    // A quick click can arrive before the model list loads; wait for it instead of
    // ignoring the click.
    if (isApi && !this.modelPreferences) {
      if (!this.loading) void this.load();
      for (let i = 0; i < 200 && !this.modelPreferences; i++) {
        await new Promise((resolve) => setTimeout(resolve, 50));
      }
    }
    const model = isApi ? (card ? this.freeModels[card] : this.apiModel).settings() : null;
    if (isApi && (!this.modelPreferences || !model)) {
      this.actionCard = card;
      this.notice = { key: "aiModelsUnavailable" };
      this.render();
      return;
    }
    const local = provider === "local_api";
    const url = local ? this.localUrl.value.trim() : "";
    if (local && (!this.localUrl.reportValidity() || !url)) return;
    const key = subscription || local ? "" : input.value.trim();
    input.value = "";
    return this.act(async () => {
      const test = async () => this.api<{ modelo?: string; aviso?: string }>(
        `/api/ia/probar?proveedor=${encodeURIComponent(provider!)}`, { metodo: "POST" });
      const tested = subscription && probe ? await test() : null;
      const saved = await this.api<ModelPreferences>("/api/ia", {
        metodo: "POST", cuerpo: { proveedor: provider, agregar: true, ...(key && { clave: key }), ...(url && { url }), ...model },
      });
      if (isApi && this.modelPreferences) {
        this.modelPreferences[provider] = saved;
        if (provider === this.provider.value) this.loadApiModel();
        for (const freeCard of freeCards) {
          if (provider === `${freeCard}_api`) this.freeModels[freeCard].load(provider, saved);
        }
      }
      this.settings = null;
      await this.refresh();
      if (probe) {
        const result = tested ?? await test();
        const message = result.modelo ? t("aiTestPassedModel", { model: result.modelo }) : t("aiTestPassed");
        this.notice = { error: result.aviso ? `${message} ${result.aviso}` : message };
      } else {
        this.notice = null;
      }
    }, probe ? "aiTesting" : "aiSaving", card);
  }
}
