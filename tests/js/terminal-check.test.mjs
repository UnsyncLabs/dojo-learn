// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import assert from "node:assert/strict";
import { test } from "node:test";
import { pollTerminalCheck } from "../../web/dist/terminal-check.js";

const endpoint = "/api/terminal-ui/comprobar";

test("a terminal job uses its own runner and reports its cases", async () => {
  const actions = [];
  const editor = Object.freeze({ code: "unsubmitted editor draft", view: "#reto=other" });
  const job = { id: "job-1", codigo: "terminal code", lenguaje: "python",
    casos: [{ entrada: ["first"] }, { entrada: ["second"] }] };

  await pollTerminalCheck(async (path, options) => {
    actions.push([path, options]);
    return path === endpoint ? job : {};
  }, async (language, status) => {
    assert.equal(language, "python");
    status("ready", "ok");
    return {
      listo: true,
      async correr(code, lines) {
        assert.equal(code, job.codigo);
        return { salida: lines[0], stderr: "", error: "", cortada: false };
      },
      detener() { actions.push("stop"); },
    };
  }, (active) => actions.push(active));

  assert.deepEqual(actions, [
    [endpoint, { metodo: "POST" }],
    true,
    "stop",
    [endpoint + "/job-1", { metodo: "POST", cuerpo: {
      resultados: [
        { salida: "first", error: "", compilacion: false },
        { salida: "second", error: "", compilacion: false },
      ],
    } }],
    false,
  ]);
  assert.deepEqual(editor, { code: "unsubmitted editor draft", view: "#reto=other" });
});

test("an empty poll neither loads a runner nor changes the notice", async () => {
  await pollTerminalCheck(async () => ({}), () => assert.fail("no job"), () => assert.fail("no notice"));
});
