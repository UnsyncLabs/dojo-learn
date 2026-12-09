# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""OpenAI Responses and OpenAI-compatible Chat Completions adapters."""

import json
import re

from servidor.ia import rest
from servidor.ia.errors import DAILY_QUOTA, PROVIDER_BUSY, ErrorIA

CHAT_ENDPOINTS = {
    "groq_api": "https://api.groq.com/openai/v1/chat/completions",
    "openrouter_api": "https://openrouter.ai/api/v1/chat/completions",
}


def complete(prompt, system, schema, model, timeout_s, key):
    body = {"model": model, "instructions": system, "input": prompt, "store": False}
    if schema is not None:
        body["text"] = {"format": {"type": "json_schema", "name": "dojo_response",
                                   "strict": True, "schema": schema}}
    result = rest.post("https://api.openai.com/v1/responses",
                       {"Authorization": f"Bearer {key}"}, body, timeout_s, key)
    if result["status"] == "completed":
        return "".join(part["text"] for item in result["output"] if item["type"] == "message"
                       for part in item["content"] if part["type"] == "output_text")
    return None


def _chat_error(status, error):
    if status == 503:
        return PROVIDER_BUSY
    if status != 429 or not isinstance(error, dict):
        return None
    details = json.dumps(error, ensure_ascii=False).lower()
    if re.search(r"\b(?:daily|per[ _-]?day|rpd|tpd)\b", details):
        return DAILY_QUOTA
    if re.search(r"\b(?:overload(?:ed)?|saturat(?:ed|ion)|at capacity|high demand|busy)\b", details):
        return PROVIDER_BUSY
    return None


def _retry_error(response):
    if response.status_code != 429:
        return _chat_error(response.status_code, None)
    try:
        return _chat_error(429, response.json().get("error"))
    except (ValueError, AttributeError, RecursionError):
        return None


def chat_complete(provider, prompt, system, schema, model, timeout_s, key, *, retries=1, endpoint=None):
    body = {"model": model}
    if schema is not None:
        system += "\nReturn only a JSON object matching this schema:\n" + json.dumps(schema, ensure_ascii=False)
        body["response_format"] = {"type": "json_object"}
    body["messages"] = [{"role": "system", "content": system}, {"role": "user", "content": prompt}]
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    result = rest.post(endpoint or CHAT_ENDPOINTS[provider], headers, body, timeout_s, key,
                       retry_error=_retry_error, retries=retries)
    if isinstance(error := result.get("error"), dict):
        status = error.get("code")
        code = _chat_error(status, error)
        if status in (401, 403):
            code = "sin_clave"
        raise ErrorIA(code or ("limite" if status == 429 else "proveedor"), status=status)
    choice = result["choices"][0]
    if choice["finish_reason"] == "stop":
        return choice["message"]["content"]
    return None
