# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Claude (Opus 5.5)
"""Local models through an OpenAI-compatible server (Ollama, LM Studio, llama.cpp)."""

import re
from urllib.parse import urlsplit

import httpx

from servidor import perfil
from servidor.ia import openai_api
from servidor.ia.errors import ErrorIA

DEFAULT_URL = "http://127.0.0.1:11434/v1"  # Ollama; LM Studio uses :1234/v1
MAX_URL = 300
_THINKING = re.compile(r"<think>.*?</think>", re.DOTALL)
_FENCE = re.compile(r"^```[A-Za-z]*\n(.*)\n```$", re.DOTALL)


def valid_url(url):
    if not isinstance(url, str) or not url or len(url) > MAX_URL or any(c.isspace() for c in url):
        return False
    try:
        parts = urlsplit(url)
        parts.port  # raises ValueError for a bad port
    except ValueError:
        return False
    return parts.scheme in ("http", "https") and bool(parts.hostname) and not parts.query and not parts.fragment


def saved_url():
    config = perfil.load_profile().get("ia", {})
    selection = config.get("por_proveedor", {}).get("local_api", {}) if isinstance(config, dict) else {}
    url = selection.get("url") if isinstance(selection, dict) else None
    return url if valid_url(url) else DEFAULT_URL


def _clean(text):
    # Reasoning models print their thoughts first; Dojo only wants the answer.
    if not isinstance(text, str):
        return text
    text = _THINKING.sub("", text).strip()
    match = _FENCE.match(text)
    return match.group(1).strip() if match else text


def complete(prompt, system, schema, model, timeout_s, key, *, retries=1):
    endpoint = saved_url().rstrip("/") + "/chat/completions"
    return _clean(openai_api.chat_complete(
        "local_api", prompt, system, schema, model, timeout_s, key, retries=retries, endpoint=endpoint))


def list_models(url, timeout_s=5):
    if not valid_url(url):
        raise ValueError("Invalid local AI URL")
    try:
        with httpx.Client(timeout=timeout_s, trust_env=False) as client:
            response = client.get(url.rstrip("/") + "/models")
        response.raise_for_status()
        data = response.json().get("data", [])
        return sorted({item["id"] for item in data if isinstance(item, dict) and isinstance(item.get("id"), str)
                       and len(item["id"]) <= 100})[:200]
    except (httpx.HTTPError, ValueError, AttributeError, TypeError):
        raise ErrorIA("proveedor") from None
