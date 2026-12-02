# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Anthropic Messages adapter."""

from servidor.ia import rest
from servidor.ia.schema import provider_schema


def complete(prompt, system, schema, model, timeout_s, key):
    body = {"model": model, "system": system, "max_tokens": 8192,
            "messages": [{"role": "user", "content": prompt}]}
    if schema is not None:
        # Sonnet 5.5 rejects forced tool_choice. Native JSON output works with
        # its adaptive thinking and leaves the full validation to Dojo.
        body["output_config"] = {"format": {"type": "json_schema", "schema": provider_schema(schema, "anthropic")}}
    result = rest.post("https://api.anthropic.com/v1/messages",
                       {"x-api-key": key, "anthropic-version": "2023-06-01"}, body, timeout_s, key)
    if result["stop_reason"] == "end_turn":
        return "\n".join(part["text"] for part in result["content"] if part["type"] == "text")
    return None
