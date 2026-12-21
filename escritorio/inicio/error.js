// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Claude (Opus 5.5)
// Explains why the local server is not available. The desktop shell passes
// the reason in ?reason=; an antivirus block is the usual cause on Windows.
const REASONS = {
  blocked: [
    "Dojo no pudo abrir su servidor. Suele pasar cuando un antivirus lo bloquea o lo pone en cuarentena.",
    "Dojo could not open its server. This usually happens when an antivirus blocks or quarantines it.",
  ],
  exited: [
    "El servidor se cerró al arrancar. Un antivirus puede cerrarlo, o puede haber fallado: el detalle está en dojo.log.",
    "The server closed while starting. An antivirus may have closed it, or it failed: dojo.log has the details.",
  ],
  timeout: [
    "El servidor no respondió en 90 segundos. Un antivirus que lo revisa puede tardar así la primera vez.",
    "The server did not answer within 90 seconds. An antivirus scanning it can take this long the first time.",
  ],
  stopped: [
    "El servidor se detuvo mientras Dojo estaba abierto.",
    "The server stopped while Dojo was open.",
  ],
  navigation: [
    "La ventana no pudo abrir la página de Dojo.",
    "The window could not open Dojo's page.",
  ],
};
const ANTIVIRUS = new Set(["blocked", "exited", "timeout"]);

const reason = new URLSearchParams(location.search).get("reason") ?? "";
const windows = /Windows/.test(navigator.userAgent);
const texts = REASONS[reason];
if (texts) {
  for (const [id, text] of [["motivo-es", texts[0]], ["motivo-en", texts[1]]]) {
    const node = document.getElementById(id);
    node.textContent = text;
    node.hidden = false;
  }
  const code = document.getElementById("codigo");
  code.textContent = `Código / Code: ${reason}`;
  code.hidden = false;
}
if (windows && (ANTIVIRUS.has(reason) || !texts)) {
  for (const box of document.querySelectorAll("[data-antivirus]")) box.hidden = false;
}
const folder = windows ? "%LOCALAPPDATA%\\dojo-learn"
  : /Mac OS X/.test(navigator.userAgent) ? "~/Library/Application Support/dojo-learn"
  : "~/.local/share/dojo-learn";
for (const node of document.querySelectorAll("[data-log]")) node.textContent = folder;
