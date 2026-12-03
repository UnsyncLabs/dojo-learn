// @ts-check
// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import { t } from "./i18n.mjs";

/**
 * @template {string} K
 * @param {K} id
 * @returns {K extends keyof DojoElements ? DojoElements[K] : HTMLElement}
 */
const byId = (id) => /** @type {K extends keyof DojoElements ? DojoElements[K] : HTMLElement} */ (
  document.getElementById(id));
const base = "/api/ia/conexion";
const providers = ["claude_cli", "codex_cli", "antigravity_cli"];

function steps(container, entries) {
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

export class AIWizard {
  constructor(api, current, refresh) {
    this.api = api;
    this.current = current;
    this.refresh = refresh;
    this.dialog = byId("dialogo-ia");
    this.provider = byId("ia-proveedor");
    this.key = byId("ia-clave");
    this.geminiKey = byId("ia-clave-gemini");
    this.message = byId("ia-estado");
    this.geminiMessage = byId("ia-estado-gemini");
    this.cards = {};
    this.details = {};
    this.notice = null;
    this.geminiAction = false;
    this.accepted = new Set();
    this.job = null;
    this.tested = null;
    this.pending = false;
    this.loading = false;

    for (const provider of providers) {
      const card = /** @type {HTMLElement} */ (byId("ia-tarjeta").content.firstElementChild.cloneNode(true));
      const title = card.querySelector("h3");
      title.id = `ia-${provider}`;
      card.setAttribute("aria-labelledby", title.id);
      const get = (suffix) => card.querySelector(".ai-" + suffix);
      this.cards[provider] = {
        title, account: get("card-account"), steps: get("steps"), help: get("card-help"),
        install: get("install"), download: get("download"), login: get("login"),
        loginLink: get("login-link"), test: get("test"), cancel: get("cancel"),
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
      this.geminiAction = false;
      this.load(true);
    };
    this.dialog.onclose = () => {
      clearTimeout(this.timer);
      this.key.value = "";
      this.geminiKey.value = "";
    };
    this.provider.onchange = () => {
      this.key.value = "";
      this.render();
    };
    byId("form-ia").onsubmit = (event) => {
      event.preventDefault();
      this.use(this.provider.value, false);
    };
    byId("form-ia-gemini").onsubmit = (event) => {
      event.preventDefault();
      this.use("gemini_api", true, this.geminiKey);
    };
    byId("ia-probar").onclick = () => this.use(this.provider.value, true);
    byId("ia-apagar").onclick = () => this.use(null, false);
  }

  open() {
    if (this.dialog.open) return;
    const active = this.current().proveedor;
    if (active?.endsWith("_api")) this.provider.value = active;
    this.notice = null;
    if (!this.pending) this.geminiAction = false;
    this.dialog.showModal();
    this.load(true);
  }

  async load(detect = false) {
    if (this.loading) {
      this.loadAgain = true;
      this.detectAgain ||= detect;
      return;
    }
    clearTimeout(this.timer);
    this.loading = true;
    this.render();
    try {
      const { job, tested } = await this.api(base);
      const completed = this.job?.state === "running" && job?.state !== "running";
      this.job = job;
      this.tested = tested;
      if (detect || completed) {
        const details = await Promise.all(providers.map((provider) => this.api(`${base}/${provider}`)));
        this.details = Object.fromEntries(providers.map((provider, index) => [provider, details[index]]));
      }
    } catch (error) {
      this.notice = { error: error.message };
    } finally {
      this.loading = false;
      this.render();
      if (this.dialog.open) {
        if (this.loadAgain) {
          const detectAgain = this.detectAgain;
          this.loadAgain = false;
          this.detectAgain = false;
          this.load(detectAgain);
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
      const installed = info?.installed;
      const signed = info?.session === "signed_in" || (info?.session === "unknown" && this.tested === provider);
      const ownJob = this.job?.provider === provider;
      const installFailed = ownJob && this.job.action === "install"
        && ["failed", "timeout"].includes(this.job.state);
      card.title.textContent = t("aiCard." + provider);
      card.account.textContent = t("aiAccount." + provider);
      card.steps.hidden = Boolean(info?.unavailable);
      steps(card.steps, [
        ["aiStepInstalled", !info ? "aiUnknown" : installed ? "aiYes" : "aiNo", installed],
        ["aiStepSignedIn", signed ? "aiYes" : info?.session === "signed_out" ? "aiNo" : "aiUnknown", signed],
        ["aiStepTested", this.tested === provider ? "aiYes" : "aiNo", this.tested === provider],
      ]);
      card.install.hidden = !info || installed || !info.installer;
      card.install.textContent = t("aiInstall");
      card.install.disabled = busy;
      card.download.hidden = !info?.download_page || installed || (Boolean(info.installer) && !installFailed);
      card.download.textContent = t("aiDownload");
      if (info?.download_page) card.download.href = info.download_page;
      card.login.hidden = !installed || Boolean(info.login_page) || signed;
      card.login.disabled = busy;
      card.login.textContent = t("aiSignIn");
      card.loginLink.hidden = !installed || !info.login_page || signed;
      card.loginLink.textContent = t("aiSignIn");
      if (info?.login_page) card.loginLink.href = info.login_page;
      card.test.hidden = !installed;
      card.test.disabled = busy || info?.session === "signed_out";
      card.test.textContent = t("aiTest");
      card.cancel.hidden = !ownJob || !running;
      card.cancel.disabled = this.pending;
      card.cancel.textContent = t("cancel");
      const help = info?.unavailable ?? (ownJob && ["running", "failed", "cancelled", "timeout"].includes(this.job.state)
        ? `aiJob.${this.job.action}.${this.job.state}`
        : installed && info.login_page && !signed ? "aiAgyLogin"
          : info && !installed && !info.installer ? "aiManualInstall"
            : current.proveedor === provider ? "aiActive" : null);
      const helpText = help ? t(help) : "";
      if (card.help.textContent !== helpText) card.help.textContent = helpText;
      card.help.hidden = !help;
    }

    // The free Gemini card has no step list, so it shows its own connected state.
    const geminiActive = current.proveedor === "gemini_api" && Boolean(current.disponible);
    const geminiStatus = byId("ia-gemini-activo");
    geminiStatus.hidden = !geminiActive;
    geminiStatus.textContent = geminiActive ? t("aiGeminiConnected") : "";
    this.geminiKey.required = !geminiActive;
    this.geminiKey.placeholder = geminiActive ? t("aiGeminiKeySaved") : "";

    const apiActive = current.proveedor === this.provider.value;
    const apiTested = this.tested === this.provider.value;
    steps(byId("ia-api-pasos"), [
      ["aiStepInstalled", "aiNotNeeded", true],
      ["aiStepSignedIn", apiActive && current.disponible ? "aiKeyReady" : "aiKeyOption", apiActive && current.disponible],
      ["aiStepTested", apiTested ? "aiYes" : "aiNo", apiTested],
    ]);
    for (const id of /** @type {const} */ ([
      "ia-proveedor", "ia-clave", "ia-guardar", "ia-probar", "ia-apagar", "ia-clave-gemini", "ia-guardar-gemini",
    ])) {
      byId(id).disabled = busy;
    }
    byId("ia-apagar").disabled ||= !current.proveedor;
    const message = this.notice?.error || t(this.notice?.key || current.motivo || "ai_ready");
    const localNotice = this.geminiAction && this.notice;
    const footerText = localNotice ? "" : message;
    const geminiText = localNotice ? message : "";
    if (this.message.textContent !== footerText) this.message.textContent = footerText;
    if (this.geminiMessage.textContent !== geminiText) this.geminiMessage.textContent = geminiText;
  }

  async act(operation, key, geminiAction = false) {
    if (this.pending) return;
    this.pending = true;
    this.geminiAction = geminiAction;
    this.notice = key ? { key } : null;
    this.render();
    try {
      await operation();
    } catch (error) {
      this.notice = { error: error.message };
    } finally {
      this.pending = false;
      await this.load();
    }
  }

  start(provider, action) {
    return this.act(async () => {
      await this.api(`${base}/${provider}/${action}`, { metodo: "POST" });
      this.job = { provider, action, state: "running" };
    });
  }

  install(provider) {
    const { installer } = this.details[provider];
    if (installer && window.confirm(t("aiInstallConfirm", {
      name: t("aiCard." + provider), url: installer,
    }))) this.start(provider, "install");
  }

  cancel() {
    return this.act(() => this.api(`${base}/cancelar`, { metodo: "POST" }));
  }

  agree(provider) {
    const storageKey = `dojo:ai-disclosure-v2:${provider}`;
    try { if (localStorage.getItem(storageKey) === "yes") return true; } catch { /* optional */ }
    if (this.accepted.has(provider)) return true;
    const claude = provider === "claude_cli" ? "\n\n" + t("aiClaudeTerms") : "";
    if (!window.confirm(t("aiSubscriptionDisclosure") + claude)) return false;
    this.accepted.add(provider);
    try { localStorage.setItem(storageKey, "yes"); } catch { /* optional */ }
    return true;
  }

  use(provider, probe, input = this.key) {
    const subscription = providers.includes(provider);
    if (subscription && !this.agree(provider)) return;
    const key = subscription ? "" : input.value.trim();
    input.value = "";
    return this.act(async () => {
      const previous = this.current().proveedor;
      if (previous !== provider || key) {
        await this.api("/api/ia", { metodo: "POST", cuerpo: { proveedor: provider, ...(key && { clave: key }) } });
      }
      await this.refresh();
      if (probe) {
        try {
          if (this.current().proveedor !== provider) throw new Error(t("aiSelectionChanged"));
          await this.api("/api/ia/probar", { metodo: "POST" });
        } catch (error) {
          if (subscription && previous !== provider) {
            await this.refresh();
            if (this.current().proveedor === provider) {
              await this.api("/api/ia", { metodo: "POST", cuerpo: { proveedor: previous } });
              await this.refresh();
            }
          }
          throw error;
        }
        this.notice = { key: "aiTestPassed" };
      } else {
        this.notice = null;
      }
    }, probe ? "aiTesting" : "aiSaving", input === this.geminiKey);
  }
}
