# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Gemini generateContent adapter."""

import re
from urllib.parse import quote

from servidor.ia import rest
from servidor.ia.errors import GEMINI_BUSY, GEMINI_DAILY_QUOTA
from servidor.ia.schema import provider_schema


def _retry_error(response):
    if response.status_code == 503:
        return GEMINI_BUSY
    if response.status_code != 429:
        return None
    try:
        error = response.json()["error"]
        reasons = {error.get("reason")}
        for detail in error.get("details", []):
            reasons.add(detail.get("reason"))
            if detail.get("@type") != "type.googleapis.com/google.rpc.QuotaFailure":
                continue
            for violation in detail.get("violations", []):
                quota = violation.get("quotaId", "")
                if "PerDay" in quota and violation.get("quotaValue") not in (0, "0"):
                    return GEMINI_DAILY_QUOTA
        message = error.get("message", "").lower()
        if (
            re.search(r"\b(?:daily|per[ _-]?day)\b", message)
            and re.search(r"\b(?:quota|limit)\b", message)
        ) or reasons & {"DAILY_LIMIT_EXCEEDED", "DAILY_QUOTA_EXCEEDED"}:
            return GEMINI_DAILY_QUOTA
        if reasons & {"MODEL_OVERLOADED", "OVERLOADED", "MODEL_CAPACITY_EXCEEDED", "SERVER_OVERLOADED"}:
            return GEMINI_BUSY
        if re.search(r"\b(?:overloaded|overload|high demand|high load|at capacity|model is busy)\b", message):
            return GEMINI_BUSY
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        pass
    return None


def complete(prompt, system, schema, model, timeout_s, key, *, retries=1):
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    if schema is not None:
        body["generationConfig"] = {"responseMimeType": "application/json",
                                    "responseSchema": provider_schema(schema, "gemini")}
    result = rest.post(f"https://generativelanguage.googleapis.com/v1beta/models/{quote(model, safe='')}:generateContent",
                       {"x-goog-api-key": key}, body, timeout_s, key, retry_error=_retry_error, retries=retries)
    candidate = result["candidates"][0]
    if candidate["finishReason"] == "STOP":
        return "".join(part.get("text", "") for part in candidate["content"]["parts"] if not part.get("thought"))
    return None
