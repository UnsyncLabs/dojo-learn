// SPDX-License-Identifier: MIT
// Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

import { errorMessage, localizedError, t } from "./i18n.js";
import type { Api } from "./types/api.js";
import type { LanguageRunner, RunCase, RunResult, RunnerStatus } from "./types/runner.js";

const ENDPOINT = "/api/terminal-ui/comprobar";

export async function runCases(runner: LanguageRunner, code: string, cases: RunCase[],
  onCase = (_index: number) => {}, isCurrent = () => true): Promise<RunResult[]> {
  if (runner.correrCasos) return runner.correrCasos(code, cases.map(({ entrada }) => ({ entrada })));
  const results: RunResult[] = [];
  for (const [index, { entrada }] of cases.entries()) {
    if (!isCurrent()) break;
    onCase(index);
    results.push(await runner.correr(code, entrada));
  }
  return results;
}

interface TerminalJob {
  id: string;
  lenguaje: string;
  codigo: string;
  casos: RunCase[];
}

export async function pollTerminalCheck(api: Api,
  createRunner: (language: string, status: RunnerStatus) => Promise<LanguageRunner | null>,
  notice: (active: boolean) => void) {
  const job = await api<Partial<TerminalJob>>(ENDPOINT, { metodo: "POST" });
  if (!job.id || job.codigo === undefined || !job.lenguaje || !job.casos) return;
  notice(true);
  const signal = AbortSignal.timeout(170_000);
  let runner: LanguageRunner | null = null;
  let body;
  try {
    // A fresh runner has its own frame and lifecycle, independent of the editor.
    let settle!: (error?: Error) => void;
    const ready = new Promise<Error | undefined>((resolve) => { settle = resolve; });
    const stop = () => {
      settle(localizedError("terminalRunTimedOut"));
      runner?.detener();
      runner = null;
    };
    signal.addEventListener("abort", stop, { once: true });
    try {
      runner = await createRunner(job.lenguaje, (text, state, translate) => {
        if (state === "ok") settle();
        else if (state === "mal" || state === "downloadable") settle(new Error(translate?.() || text));
      });
      signal.throwIfAborted();
      if (!runner) throw localizedError("terminalRunUnavailable");
      const error = await ready;
      if (error) throw error;
      const results = await runCases(runner, job.codigo, job.casos, undefined, () => !signal.aborted);
      signal.throwIfAborted();
      body = { resultados: results.map((result) => ({
        salida: result.salida.length <= 65_536 ? result.salida : "",
        error: (result.compilacion ? result.stderr || result.error
          : result.error || (result.cortada || result.salida.length > 65_536
            ? t("terminalOutputTooLarge") : "")).slice(0, 1200),
        compilacion: result.compilacion === true,
      })) };
    } finally {
      signal.removeEventListener("abort", stop);
      runner?.detener();
    }
  } catch (error) {
    body = { error: (signal.aborted ? t("terminalRunTimedOut") : errorMessage(error)).slice(0, 1200) };
  }
  try {
    await api(ENDPOINT + "/" + encodeURIComponent(job.id), { metodo: "POST", cuerpo: body });
  } finally {
    notice(false);
  }
}
