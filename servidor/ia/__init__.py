# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Provider selection and the shared text/structured completion contract."""

import re
from contextvars import ContextVar
from functools import partial
from threading import Lock
from time import monotonic
from typing import Literal

from servidor import i18n, perfil
from servidor.ia import anthropic_api, antigravity_cli, claude_cli, cli, codex_cli, gemini_api, openai_api, rest
from servidor.ia.errors import DAILY_QUOTA, GEMINI_BUSY, GEMINI_DAILY_QUOTA, PROVIDER_BUSY, ErrorIA
from servidor.ia.modelos import FREE_MODELS, GEMINI_FLASH_MODEL, GEMINI_FREE_MODEL, MODELS, MODEL_OPTIONS, valid_model
from servidor.ia.schema import validate
from servidor.ia.secrets import KEY_NAMES, get_key, read_keys, save_key, valid_key

PROVIDERS = {
    "anthropic_api": anthropic_api.complete,
    "openai_api": openai_api.complete,
    "gemini_api": gemini_api.complete,
    "groq_api": partial(openai_api.chat_complete, "groq_api"),
    "openrouter_api": partial(openai_api.chat_complete, "openrouter_api"),
    "codex_cli": codex_cli.complete,
    "antigravity_cli": antigravity_cli.complete,
    "claude_cli": claude_cli.complete,
}
PROVIDER_NAMES = {
    "groq_api": "Groq", "gemini_api": "Gemini", "openrouter_api": "OpenRouter",
    "anthropic_api": "Anthropic", "openai_api": "OpenAI",
    "claude_cli": "Claude", "codex_cli": "Codex", "antigravity_cli": "Antigravity",
}
QUOTA_ERRORS = {DAILY_QUOTA, GEMINI_DAILY_QUOTA}
FALLBACK_ERRORS = QUOTA_ERRORS | {"limite", GEMINI_BUSY, PROVIDER_BUSY}
INVALID_RESULT = (AttributeError, IndexError, KeyError, ValueError, TypeError, RecursionError)
_config_lock = Lock()
_request_lock = Lock()
_config_revision = 0
_tested = None
# The request task and its worker thread share this dictionary.
response_metadata: ContextVar[dict | None] = ContextVar("ai_response_metadata", default=None)


def configure(provider, key=None, *, model=None, models=None, flash_fallback=None):
    global _config_revision, _tested
    if provider is not None and provider not in MODELS:
        raise ValueError("Invalid AI provider")
    if key is not None and (provider not in KEY_NAMES or not valid_key(key)):
        raise ValueError("Invalid AI key")
    if model is not None:
        if models is not None:
            raise ValueError("Specify a model or models by tier")
        models = dict.fromkeys(("rapido", "listo"), model)
    if models is not None and (provider not in MODEL_OPTIONS or not models
                               or models.keys() - {"rapido", "listo"}
                               or not all(valid_model(model, provider) for model in models.values())):
        raise ValueError("Invalid AI model")
    if flash_fallback is not None and (provider != "gemini_api" or not isinstance(flash_fallback, bool)):
        raise ValueError("Invalid fallback setting")
    if reason := cli.unavailable_reason(provider):
        raise ErrorIA(reason)
    with _config_lock:
        config = perfil.save_ai(provider, (lambda: save_key(provider, key)) if key is not None else None,
                       models=models, flash_fallback=flash_fallback)
        _config_revision += 1
        _tested = None
        return _model_preferences(config, provider) if provider in MODEL_OPTIONS else {}


def _provider_preferences(config, provider):
    selections = config.get("por_proveedor", {})
    if not isinstance(selections, dict):
        return {}
    preferences = selections.get(provider, {})
    return preferences if isinstance(preferences, dict) else {}


def _models(config, provider):
    legacy = config.get("modelos", {}) if provider == config.get("proveedor") else {}
    overrides = _provider_preferences(config, provider).get("modelos", legacy)
    if not isinstance(overrides, dict):
        raise ValueError("Invalid AI model settings")
    return {tier: overrides.get(tier, default) for tier, default in MODELS[provider].items()}


def _model_preferences(config, provider):
    models = _models(config, provider)
    preferences = {"modelo": models["rapido"], "nivel_modelos": models, "opciones": MODEL_OPTIONS[provider]}
    if provider == "gemini_api":
        preferences["respaldo_flash"] = _provider_preferences(config, provider).get("respaldo_flash")
    return preferences


def model_preferences():
    with _config_lock:
        profile = perfil.load_profile()
        config = profile.get("ia", {})
        if not isinstance(config, dict):
            raise ValueError("Invalid AI settings")
        return {"proveedor": config.get("proveedor"),
                "respaldo_proveedor_gratis": perfil.free_fallback_enabled(profile),
                "por_proveedor": {provider: _model_preferences(config, provider) for provider in MODEL_OPTIONS}}


def _settings(config=None):
    provider = None
    try:
        if config is None:
            config = perfil.load_profile().get("ia", {})
        provider = config.get("proveedor")
        if provider not in PROVIDERS:
            return None, {}, None, "sin_proveedor"
        if reason := cli.unavailable_reason(provider):
            return None, {}, None, reason
        models = _models(config, provider)
        # Keep the older profile format readable, including existing CLI model IDs.
        if any(model is not None and not (valid_model(model, provider) or isinstance(model, str)
               and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}", model)) for model in models.values()):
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
    result, _, _, _ = _complete(prompt, sistema, esquema, nivel, idioma, timeout_s)
    return result


def _complete(prompt, system, schema, tier, language, timeout_s):
    if not _request_lock.acquire(blocking=False):
        raise ErrorIA("limite")
    try:
        with _config_lock:
            try:
                profile = perfil.load_profile()
            except (OSError, ValueError):
                raise ErrorIA("proveedor") from None
            config = profile.get("ia", {})
            provider, models, key, reason = _settings(config)
        if reason is not None:
            raise ErrorIA("proveedor" if reason == "configura_modelos" else reason)
        model = models[tier]
        backend = PROVIDERS[provider]
        system += "\n" + i18n.instruction(language)
        deadline = monotonic() + timeout_s
        notice = None
        try:
            result = _validate_result(backend(prompt, system, schema, model, timeout_s, key), schema, key)
        except ErrorIA as error:
            flash = _provider_preferences(config, provider).get("respaldo_flash")
            try_flash = (provider == "gemini_api" and error.codigo == GEMINI_BUSY and model != GEMINI_FLASH_MODEL
                         and (flash is True or flash is None and model == GEMINI_FREE_MODEL))
            remaining = deadline - monotonic()
            if try_flash and remaining > 0:
                try:
                    result = _validate_result(
                        backend(prompt, system, schema, GEMINI_FLASH_MODEL, remaining, key, retries=0), schema, key)
                except (ErrorIA, *INVALID_RESULT):
                    pass
                else:
                    notice = i18n.message(
                        "gemini_hydrogen_fallback" if model == GEMINI_FREE_MODEL else "gemini_model_fallback",
                        language)
                    _announce(notice)
                    return result, GEMINI_FLASH_MODEL, notice, provider
            if not perfil.free_fallback_enabled(profile) or (
                error.codigo not in FALLBACK_ERRORS and error.status not in (429, 503)
            ):
                raise
            remaining = deadline - monotonic()
            if remaining <= 0 or not (target := _free_target(config, provider, tier)):
                raise
            alternate, model, alternate_key = target
            try:
                result = _validate_result(
                    PROVIDERS[alternate](prompt, system, schema, model, remaining, alternate_key, retries=0),
                    schema, alternate_key)
            except (ErrorIA, *INVALID_RESULT):
                raise error from None
            notice = i18n.message(
                "free_provider_quota_fallback" if error.codigo in QUOTA_ERRORS else "free_provider_busy_fallback",
                language, source=PROVIDER_NAMES[provider], target=PROVIDER_NAMES[alternate])
            _announce(notice)
            provider = alternate
        except INVALID_RESULT:
            raise ErrorIA("respuesta_invalida") from None
        return result, model, notice, provider
    finally:
        _request_lock.release()


def _validate_result(result, schema, key):
    result = validate(result, schema)
    if key and rest.contains_secret(result, key):
        raise ErrorIA("respuesta_invalida")
    return result


def _free_target(config, active, tier):
    try:
        keys = read_keys()
    except OSError:
        return None
    for provider, options in FREE_MODELS.items():
        key = keys.get(KEY_NAMES[provider])
        if provider == active or not key:
            continue
        models = _provider_preferences(config, provider).get("modelos")
        model = models.get(tier) if isinstance(models, dict) else None
        return provider, model if model in options else options[0], key
    return None


def _announce(notice):
    if (metadata := response_metadata.get()) is not None:
        metadata["notice"] = notice


def probe(language):
    global _tested
    with _config_lock:
        provider, _, _, _ = _settings()
        revision = _config_revision
        _tested = None
    answer, model, notice, responder = _complete("Reply OK.", "Reply only with OK.", None, "rapido", language, 20)
    if answer.upper() != "OK":
        raise ErrorIA("respuesta_invalida")
    with _config_lock:
        if revision == _config_revision and responder == provider:
            _tested = provider
    return model, notice


def tested_provider():
    with _config_lock:
        provider, _, _, reason = _settings()
        return provider if reason is None and provider == _tested else None
