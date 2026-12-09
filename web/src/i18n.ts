// Copyright Joshua Garcia Nieves (Y0shm4st3r)
// Escrito con Codex (gpt-6.2-sol)

type Messages = Record<string, string>;
export type MessageValues = Record<string, string | number | boolean | null | undefined>;

let messages: Messages = {};

export function browserLanguage(language?: string | null) {
  return language?.toLowerCase().startsWith("es") ? "es" : "en";
}

export function deskInputLabel(language?: string | null) {
  return language === "python" ? "deskInput" : "deskStdin";
}

export async function loadMessages(language: string): Promise<Messages> {
  const response = await fetch(new URL(`../i18n/${language}.json`, import.meta.url));
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return await response.json() as Messages;
}

export function setMessages(dictionary: Messages) {
  messages = dictionary;
}

export function t(key: string | null | undefined, values: MessageValues = {}) {
  // "<key>_one" is the singular form, used when count is 1.
  const one = key && String(values.count) === "1" ? messages[key + "_one"] : undefined;
  return (one ?? messages[key ?? ""] ?? key ?? "").replace(/\{(\w+)\}/g, (_, name: string) => String(values[name] ?? ""));
}

export function translatePage(language: string) {
  document.documentElement.lang = language;
  for (const element of document.querySelectorAll("[data-i18n]")) {
    element.textContent = t(element.getAttribute("data-i18n"));
  }
  for (const attribute of ["placeholder", "title", "aria-label"]) {
    for (const element of document.querySelectorAll(`[data-i18n-${attribute}]`)) {
      element.setAttribute(attribute, t(element.getAttribute(`data-i18n-${attribute}`)));
    }
  }
}

export function localizedError(key: string, values?: MessageValues) {
  const error = new Error(t(key, values));
  Object.defineProperty(error, "message", { get: () => t(key, values) });
  return error;
}

export function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}
