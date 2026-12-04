# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Shared transport with one retry and sanitized errors."""

import time

import httpx

from servidor.ia.errors import ErrorIA


def contains_secret(value, key):
    if isinstance(value, str):
        return key in value
    if isinstance(value, dict):
        return any(key in name or contains_secret(item, key) for name, item in value.items())
    if isinstance(value, list):
        return any(contains_secret(item, key) for item in value)
    return False


def post(url, headers, body, timeout_s, key, *, retry_error=None, retries=1):
    try:
        with httpx.Client(timeout=timeout_s, trust_env=False) as client:
            for attempt in range(retries + 1):
                response = client.post(url, headers=headers, json=body)
                status = response.status_code
                if status == 429 or 500 <= status < 600:
                    if retry_error and (code := retry_error(response)):
                        raise ErrorIA(code)
                    if attempt < retries:
                        time.sleep(0.25)
                        continue
                    raise ErrorIA("limite" if status == 429 else "proveedor", status=status)
                # Gemini answers a bad key with 400 and reason API_KEY_INVALID.
                if status in (401, 403) or (status == 400 and "API_KEY_INVALID" in response.text):
                    raise ErrorIA("sin_clave")
                if not response.is_success:
                    raise ErrorIA("proveedor")
                result = response.json()
                if not isinstance(result, dict) or contains_secret(result, key):
                    raise ErrorIA("respuesta_invalida")
                return result
    except httpx.TimeoutException:
        raise ErrorIA("tiempo") from None
    except (httpx.HTTPError, UnicodeError):
        raise ErrorIA("proveedor") from None
    except (ValueError, RecursionError):
        raise ErrorIA("respuesta_invalida") from None
