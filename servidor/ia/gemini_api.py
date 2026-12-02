# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Gemini generateContent adapter."""

from servidor.ia import rest
from servidor.ia.errors import GEMINI_DAILY_QUOTA
from servidor.ia.schema import provider_schema


def _rate_limit_code(response):
    try:
        for detail in response.json()["error"]["details"]:
            if detail.get("@type") != "type.googleapis.com/google.rpc.QuotaFailure":
                continue
            for violation in detail.get("violations", []):
                quota = violation.get("quotaId", "")
                if "PerDay" in quota and quota.endswith("-FreeTier") and violation.get("quotaValue") not in (0, "0"):
                    return GEMINI_DAILY_QUOTA
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        pass
    return "limite"


def complete(prompt, system, schema, model, timeout_s, key):
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    if schema is not None:
        body["generationConfig"] = {"responseMimeType": "application/json",
                                    "responseSchema": provider_schema(schema, "gemini")}
    result = rest.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                       {"x-goog-api-key": key}, body, timeout_s, key, rate_limit_code=_rate_limit_code)
    candidate = result["candidates"][0]
    if candidate["finishReason"] == "STOP":
        return "".join(part.get("text", "") for part in candidate["content"]["parts"] if not part.get("thought"))
    return None
