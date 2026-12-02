# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""OpenAI Responses adapter."""

from servidor.ia import rest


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
