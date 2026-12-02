# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex
"""Gemini generateContent adapter."""

from servidor.ia import rest
from servidor.ia.schema import provider_schema


def complete(prompt, system, schema, model, timeout_s, key):
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    if schema is not None:
        body["generationConfig"] = {"responseMimeType": "application/json",
                                    "responseSchema": provider_schema(schema, "gemini")}
    result = rest.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                       {"x-goog-api-key": key}, body, timeout_s, key)
    candidate = result["candidates"][0]
    if candidate["finishReason"] == "STOP":
        return "".join(part.get("text", "") for part in candidate["content"]["parts"] if not part.get("thought"))
    return None
