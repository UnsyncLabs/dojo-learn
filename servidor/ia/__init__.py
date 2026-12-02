# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Provider selection and the shared text/structured completion contract."""

import re
from threading import Lock
from typing import Literal

from servidor import i18n, perfil
from servidor.ia import anthropic_api, antigravity_cli, claude_cli, cli, codex_cli, gemini_api, openai_api, rest
from servidor.ia.errors import ErrorIA
from servidor.ia.modelos import MODELS
from servidor.ia.schema import validate
from servidor.ia.secrets import KEY_NAMES, get_key, save_key, valid_key

PROVIDERS = {
    "anthropic_api": anthropic_api.complete,
    "openai_api": openai_api.complete,
    "gemini_api": gemini_api.complete,
    "codex_cli": codex_cli.complete,
    "antigravity_cli": antigravity_cli.complete,
    "claude_cli": claude_cli.complete,
}
_config_lock = Lock()
_request_lock = Lock()
_config_revision = 0
_tested = None


def configure(provider, key=None):
    global _config_revision, _tested
    if provider is not None and provider not in MODELS:
        raise ValueError("Invalid AI provider")
    if key is not None and (provider not in KEY_NAMES or not valid_key(key)):
        raise ValueError("Invalid AI key")
    if reason := cli.unavailable_reason(provider):
        raise ErrorIA(reason)
    with _config_lock:
        perfil.save_ai(provider, (lambda: save_key(provider, key)) if key is not None else None)
        _config_revision += 1
        _tested = None


def _settings():
    provider = None
    try:
        config = perfil.load_profile().get("ia", {})
        provider = config.get("proveedor")
        if provider not in PROVIDERS:
            return None, {}, None, "sin_proveedor"
        if reason := cli.unavailable_reason(provider):
            return None, {}, None, reason
        overrides = config.get("modelos", {})
        models = {tier: overrides.get(tier, model) for tier, model in
                  MODELS.get(provider, dict.fromkeys(("rapido", "listo"))).items()}
        if any(model is not None and (not isinstance(model, str)
               or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}", model)) for model in models.values()):
            return provider, {}, None, "configura_modelos"
        if provider in KEY_NAMES:
            if not all(models.values()):
                return provider, models, None, "configura_modelos"
            key = get_key(provider)
            return provider, models, key, None if key else "sin_clave"
        if provider in cli.BINARIES and cli.executable(provider) is None:
            return provider, models, None, "sin_proveedor"
        if provider == "codex_cli" and cli.codex_auth_file() is None:
            return provider, models, None, "ai_codex_sign_in"
        return provider, models, None, None
    except (OSError, ValueError, TypeError, AttributeError):
        return provider if isinstance(provider, str) and provider in PROVIDERS else None, {}, None, "proveedor"


def status():
    with _config_lock:
        provider, models, _, reason = _settings()
    return {"proveedor": provider, "disponible": reason is None, "motivo": reason,
            "nivel_modelos": models}


def completar(prompt: str, sistema: str, *, esquema: dict | None,
              nivel: Literal["rapido", "listo"], idioma: Literal["es", "en"],
              timeout_s: float) -> str | dict:
    if not _request_lock.acquire(blocking=False):
        raise ErrorIA("limite")
    try:
        with _config_lock:
            provider, models, key, reason = _settings()
        if reason is not None:
            raise ErrorIA("proveedor" if reason == "configura_modelos" else reason)
        try:
            result = PROVIDERS[provider](prompt, sistema + "\n" + i18n.instruction(idioma),
                                         esquema, models[nivel], timeout_s, key)
        except (AttributeError, IndexError, KeyError, ValueError, TypeError, RecursionError):
            raise ErrorIA("respuesta_invalida") from None
        result = validate(result, esquema)
        if key and rest.contains_secret(result, key):
            raise ErrorIA("respuesta_invalida")
        return result
    finally:
        _request_lock.release()


def probe(language):
    global _tested
    with _config_lock:
        provider, _, _, _ = _settings()
        revision = _config_revision
        _tested = None
    answer = completar("Reply OK.", "Reply only with OK.", esquema=None, nivel="rapido",
                       idioma=language, timeout_s=20)
    if answer.upper() != "OK":
        raise ErrorIA("respuesta_invalida")
    with _config_lock:
        if revision == _config_revision:
            _tested = provider


def tested_provider():
    with _config_lock:
        provider, _, _, reason = _settings()
        return provider if reason is None and provider == _tested else None
