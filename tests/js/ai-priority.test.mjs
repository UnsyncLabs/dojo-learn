// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { aiRecipients, priorityRows } from "../../web/dist/ai-wizard.js";
import { setMessages } from "../../web/dist/i18n.js";

test("AI priority offers native keyboard controls with provider names and identifies recipients in order", (context) => {
  setMessages(JSON.parse(readFileSync(new URL("../../web/i18n/en.json", import.meta.url))));
  context.after(() => { delete globalThis.document; });
  globalThis.document = {
    createElement(tag) {
      return {
        tag, attributes: {}, children: [],
        append(...children) { this.children.push(...children); },
        setAttribute(name, value) { this.attributes[name] = value; },
      };
    },
  };

  const calls = [];
  const entries = [
    { proveedor: "gemini_api", activo: true },
    { proveedor: "claude_cli", activo: false },
  ];
  const [first, second] = priorityRows(entries, false, (...args) => calls.push(args));
  const [position, label, up, down] = first.children[0].children;
  const [secondPosition, , secondUp, secondDown] = second.children[0].children;
  // The number is drawn as text so WebKitGTK cannot paint it over the checkbox.
  assert.equal(position.textContent, "1.");
  assert.equal(position.attributes["aria-hidden"], "true");
  assert.equal(secondPosition.textContent, "2.");
  const [checkbox, name] = label.children;
  assert.equal(label.tag, "label");
  assert.equal(name.textContent, "Gemini API");
  assert.equal(checkbox.tag, "input");
  assert.equal(checkbox.type, "checkbox");
  assert.equal(checkbox.checked, true);
  assert.equal(up.disabled, true);
  assert.equal(down.tag, "button");
  assert.equal(down.type, "button");
  assert.equal(down.attributes["aria-label"], "Move Gemini API down");
  assert.equal(down.disabled, false);
  assert.equal(secondUp.attributes["aria-label"], "Move Claude CLI up");
  assert.equal(secondDown.disabled, true);
  checkbox.onchange();
  down.onclick();
  secondUp.onclick();
  assert.deepEqual(calls, [[0, "toggle"], [0, "down"], [1, "up"]]);
  assert.equal(aiRecipients({
    proveedor: "claude_cli", proveedores: ["gemini_api", "claude_cli"],
  }), "Gemini API → Claude CLI");
});
