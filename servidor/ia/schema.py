# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Server-side validation for the schema vocabulary used by the generators."""

import json
import math

from servidor.ia.errors import ErrorIA

TYPES = {
    "object": (dict,),
    "array": (list,),
    "string": (str,),
    "integer": (int,),
    "number": (int, float),
    "boolean": (bool,),
    "null": (type(None),),
}
KEYWORDS = {"type", "properties", "required", "additionalProperties", "items",
            "minItems", "maxItems", "minLength", "maxLength", "description", "title"}


def matches(value, schema):
    if schema.keys() - KEYWORDS or type(value) not in TYPES.get(schema.get("type"), ()):
        return False
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        extra = value.keys() - properties.keys()
        additional = schema.get("additionalProperties", True)
        return (not set(schema.get("required", ())) - value.keys()
                and (not extra or additional is True
                     or isinstance(additional, dict) and all(matches(value[key], additional) for key in extra))
                and all(matches(value[key], properties[key]) for key in value.keys() & properties.keys()))
    if isinstance(value, list):
        return (schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", len(value))
                and ("items" not in schema or all(matches(item, schema["items"]) for item in value)))
    if isinstance(value, str):
        return schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", len(value))
    return not isinstance(value, float) or math.isfinite(value)


def provider_schema(schema, provider):
    # These APIs support different subsets of JSON Schema. Keep unsupported
    # size constraints in the field description and enforce them in validate.
    omitted = {"minLength", "maxLength"}
    if provider == "anthropic":
        omitted.update({"minItems", "maxItems"})
    else:
        omitted.add("additionalProperties")
    result = {key: value for key, value in schema.items() if key not in omitted}
    bounds = {
        "minLength": "At least {} characters.", "maxLength": "At most {} characters.",
        "minItems": "At least {} items.", "maxItems": "At most {} items.",
    }
    notes = [template.format(schema[key]) for key, template in bounds.items()
             if key in schema and key in omitted]
    if notes:
        result["description"] = " ".join(filter(None, [schema.get("description"), *notes]))
    if provider == "gemini":
        result["type"] = schema["type"].upper()
    if "properties" in schema:
        result["properties"] = {key: provider_schema(value, provider) for key, value in schema["properties"].items()}
    if "items" in schema:
        result["items"] = provider_schema(schema["items"], provider)
    return result


def validate(result, schema):
    if schema is None:
        if isinstance(result, str) and result.strip():
            return result.strip()
    else:
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except (ValueError, RecursionError):
                raise ErrorIA("respuesta_invalida") from None
        try:
            if isinstance(result, dict) and matches(result, schema):
                return result
        except RecursionError:
            pass
    raise ErrorIA("respuesta_invalida")
