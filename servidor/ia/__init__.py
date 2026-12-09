# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Provider selection and the shared text/structured completion contract."""

import hashlib
import re
from contextlib import contextmanager
from contextvars import ContextVar
from functools import partial
from threading import Lock
from time import monotonic
from typing import Literal

from servidor import i18n, perfil
from servidor.ia import anthropic_api, antigravity_cli, claude_cli, cli, codex_cli, gemini_api, local_api, openai_api, rest
from servidor.ia.errors import DAILY_QUOTA, GEMINI_BUSY, GEMINI_DAILY_QUOTA, PROVIDER_BUSY, ErrorIA
from servidor.ia.modelos import FREE_MODELS, GEMINI_FLASH_MODEL, GEMINI_FREE_MODEL, MODELS, MODEL_OPTIONS, valid_model
from servidor.ia.schema import validate
from servidor.ia.secrets import (
    KEY_NAMES, KeyFileError, KeyringUnavailable, delete_key, environment_key, get_key, key_snapshot, refresh_keyring,
    save_key, valid_key,
)

PROVIDERS = {
    "anthropic_api": anthropic_api.complete,
    "openai_api": openai_api.complete,
    "gemini_api": gemini_api.complete,
    "groq_api": partial(openai_api.chat_complete, "groq_api"),
    "openrouter_api": partial(openai_api.chat_complete, "openrouter_api"),
    "codex_cli": codex_cli.complete,
    "antigravity_cli": antigravity_cli.complete,
    "claude_cli": claude_cli.complete,
    "local_api": local_api.complete,
}
PROVIDER_NAMES = {
    "groq_api": "Groq", "gemini_api": "Gemini", "openrouter_api": "OpenRouter",
    "anthropic_api": "Anthropic", "openai_api": "OpenAI",
    "claude_cli": "Claude", "codex_cli": "Codex", "antigravity_cli": "Antigravity",
    "local_api": "IA local",
}
QUOTA_ERRORS = {DAILY_QUOTA, GEMINI_DAILY_QUOTA}
FALLBACK_ERRORS = QUOTA_ERRORS | {
    "limite", GEMINI_BUSY, PROVIDER_BUSY, "proveedor", "tiempo", "sin_proveedor", "sin_clave",
    "ai_codex_sign_in", "ai_antigravity_sign_in", "ai_claude_sign_in",
}
INVALID_RESULT = (AttributeError, IndexError, KeyError, ValueError, TypeError, RecursionError)
_config_lock = Lock()
_config_update_lock = Lock()
_request_lock = Lock()
_request_active = False
_config_revision = 0
_tested = None
# The request task and its worker thread share this dictionary.
response_metadata: ContextVar[dict | None] = ContextVar("ai_response_metadata", default=None)


def configure(provider, key=None, *, model=None, models=None, flash_fallback=None, append=False, url=None):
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
    if url is not None and (provider != "local_api" or not local_api.valid_url(url)):
        raise ValueError("Invalid local AI URL")
    if reason := cli.unavailable_reason(provider):
        raise ErrorIA(reason)
    with _config_update_lock:
        profile = perfil.load_profile()
        config = profile.get("ia", {})
        priority = None
        if append or isinstance(config, dict) and "prioridad" in config:
            priority = _priority(profile, key_snapshot(FREE_MODELS)[0])
            if provider is None:
                priority = [{**item, "activo": False} for item in priority]
            elif all(item["proveedor"] != provider for item in priority):
                priority.append({"proveedor": provider, "activo": True})
            provider_to_save = _first_enabled(priority)
        else:
            provider_to_save = provider
        saved_key = {}

        def persist_key():
            saved_key["clave_almacenamiento"] = save_key(provider, key)

        config = perfil.save_ai(provider_to_save, persist_key if key is not None else None,
                                models=models, flash_fallback=flash_fallback, priority=priority, selection=provider,
                                url=url)
        with _config_lock:
            _config_revision += 1
            if not append or provider is None or key is not None or models is not None or url is not None:
                _tested = None
                perfil.save_tested(None)
        if provider in MODEL_OPTIONS:
            saved_key.update(_model_preferences(config, provider))
        return saved_key


def remove_key(provider):
    global _config_revision, _tested
    if provider not in KEY_NAMES:
        raise ValueError("Invalid API provider")
    with _config_update_lock:
        delete_key(provider)
        with _config_lock:
            _config_revision += 1
            _tested = None
            perfil.save_tested(None)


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
    if provider == "local_api":
        url = _provider_preferences(config, provider).get("url")
        preferences["url"] = url if local_api.valid_url(url) else local_api.DEFAULT_URL
    return preferences


def _priority(profile, keys):
    config = profile.get("ia", {})
    if not isinstance(config, dict):
        raise ValueError("Invalid AI settings")
    if "prioridad" in config:
        priority = _validate_priority(config["prioridad"])
    else:
        active = config.get("proveedor")
        priority = [{"proveedor": active, "activo": True}] if isinstance(active, str) and active in PROVIDERS else []
    if (perfil.free_fallback_enabled(profile) and _first_enabled(priority)
            and not any(item.get("gratis") for item in priority)):
        listed = {item["proveedor"] for item in priority}
        target = next((provider for provider in FREE_MODELS
                       if provider not in listed and keys[provider].value), None)
        if target:
            priority.append({"proveedor": target, "activo": True, "gratis": True})
    return priority


def _validate_priority(value):
    if not isinstance(value, list) or len(value) > len(PROVIDERS):
        raise ValueError("Invalid AI provider priority")
    seen = set()
    priority = []
    for item in value:
        if not isinstance(item, dict) or item.keys() - {"proveedor", "activo", "gratis"}:
            raise ValueError("Invalid AI provider priority")
        provider = item.get("proveedor")
        if (not isinstance(provider, str) or provider not in PROVIDERS or provider in seen
                or type(item.get("activo")) is not bool or type(item.get("gratis", False)) is not bool
                or item.get("gratis") and provider not in FREE_MODELS):
            raise ValueError("Invalid AI provider priority")
        seen.add(provider)
        priority.append(dict(item))
    return priority


def _first_enabled(priority):
    return next((item["proveedor"] for item in priority if item["activo"]), None)


def save_priority(value):
    global _config_revision
    priority = _validate_priority(value)
    with _config_update_lock:
        perfil.save_ai(_first_enabled(priority), priority=priority)
        with _config_lock:
            _config_revision += 1
    return priority


def model_preferences():
    profile = perfil.load_profile()
    config = profile.get("ia", {})
    if not isinstance(config, dict):
        raise ValueError("Invalid AI settings")
    keys, keyring_state = key_snapshot()
    return {"proveedor": config.get("proveedor"),
            "respaldo_proveedor_gratis": perfil.free_fallback_enabled(profile),
            "prioridad": _priority(profile, keys),
            "claves_configuradas": [provider for provider, key in keys.items()
                                   if key.value or environment_key(provider)],
            "claves_almacenamiento": {provider: key.location for provider, key in keys.items() if key.location},
            "claves_conflicto": [provider for provider, key in keys.items() if key.conflict],
            "llavero_estado": keyring_state,
            "por_proveedor": {provider: _model_preferences(config, provider) for provider in MODEL_OPTIONS}}


def _settings(config, provider, keys):
    try:
        if provider not in PROVIDERS:
            return None, {}, None, "sin_proveedor"
        if reason := cli.unavailable_reason(provider):
            return None, {}, None, reason
        models = _models(config, provider)
        # Keep the older profile format readable, including existing CLI model IDs.
        if any(model is not None and not (valid_model(model, provider) or isinstance(model, str)
               and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}", model)) for model in models.values()):
            return provider, {}, None, "configura_modelos"
        if provider == "local_api":
            return provider, models, None, None if all(models.values()) else "configura_modelos"
        if provider in KEY_NAMES:
            if not all(models.values()):
                return provider, models, None, "configura_modelos"
            saved = keys.get(provider)
            key = environment_key(provider) or (saved.value if saved else None)
            return provider, models, key, None if key else "sin_clave"
        if provider in cli.BINARIES and cli.executable(provider) is None:
            return provider, models, None, "sin_proveedor"
        if provider == "codex_cli" and cli.codex_auth_file() is None:
            return provider, models, None, "ai_codex_sign_in"
        if provider == "antigravity_cli" and not cli.agy_signed_in():
            return provider, models, None, "ai_antigravity_sign_in"
        return provider, models, None, None
    except (OSError, ValueError, TypeError, AttributeError):
        return provider if isinstance(provider, str) and provider in PROVIDERS else None, {}, None, "proveedor"


def _scheduled(profile, keys, only=None):
    config = profile.get("ia", {})
    priority = _priority(profile, keys)
    if only is not None:
        entry = next((item for item in priority if item["proveedor"] == only), {"proveedor": only})
        return config, [{**entry, "activo": True}]
    free_fallback = perfil.free_fallback_enabled(profile)
    return config, [item for item in priority if item["activo"] and (free_fallback or not item.get("gratis"))]


def status():
    try:
        config, scheduled, keys = _request_settings()
    except (OSError, ValueError):
        return {"proveedor": None, "disponible": False, "motivo": "proveedor", "nivel_modelos": {}}
    settings = [_settings(config, item["proveedor"], keys) for item in scheduled]
    fallback = settings[0] if settings else (None, {}, None, "sin_proveedor")
    provider, models, _, reason = next((item for item in settings if item[3] is None), fallback)
    result = {"proveedor": provider, "disponible": reason is None, "motivo": reason, "nivel_modelos": models}
    if scheduled and (reason is None or "prioridad" in config):
        result["proveedores"] = [item["proveedor"] for item in scheduled]
    return result


def completar(prompt: str, sistema: str, *, esquema: dict | None,
              nivel: Literal["rapido", "listo"], idioma: Literal["es", "en"],
              timeout_s: float) -> str | dict:
    result, _, _, _ = _complete(prompt, sistema, esquema, nivel, idioma, timeout_s)
    return result


def _request_settings(only=None):
    profile = perfil.load_profile()
    config = profile.get("ia", {})
    if not isinstance(config, dict):
        raise ValueError("Invalid AI settings")
    # The free tier can add a provider based on the saved API keys.
    priority = _validate_priority(config.get("prioridad", []))
    candidates = {item["proveedor"] for item in priority if item["activo"]}
    candidates.update(provider for provider in (config.get("proveedor"), only) if isinstance(provider, str))
    free_providers = FREE_MODELS if perfil.free_fallback_enabled(profile) else ()
    keys = key_snapshot(tuple(provider for provider in KEY_NAMES if provider in free_providers
                              or (provider in candidates and not environment_key(provider))))[0]
    config, scheduled = _scheduled(profile, keys, only)
    return config, scheduled, keys


@contextmanager
def _claim_request():
    global _request_active
    if not _request_lock.acquire(blocking=False):
        raise ErrorIA("limite")
    try:
        if _request_active:
            raise ErrorIA("limite")
        _request_active = True
    finally:
        _request_lock.release()
    try:
        yield
    finally:
        with _request_lock:
            _request_active = False


def _complete(prompt, system, schema, tier, language, timeout_s, *, only=None):
    with _claim_request():
        try:
            config, scheduled, keys = _request_settings(only)
        except (OSError, ValueError):
            raise ErrorIA("proveedor") from None
        candidates = [(item, _settings(config, item["proveedor"], keys)) for item in scheduled]
        system += "\n" + i18n.instruction(language)
        deadline = monotonic() + timeout_s
        first_error = None
        ready = sum(reason is None for _, (_, _, _, reason) in candidates)
        for index, (item, (provider, models, key, reason)) in enumerate(candidates):
            if reason:
                first_error = first_error or ErrorIA("proveedor" if reason == "configura_modelos" else reason)
                continue
            remaining = deadline - monotonic()
            if remaining <= 0:
                break
            # Divide the remaining budget among ready providers. Each share includes transport retries.
            attempt_timeout = remaining / ready
            ready -= 1
            model = models[tier]
            free_only = item.get("gratis", False)
            if free_only and model not in FREE_MODELS[provider]:
                model = FREE_MODELS[provider][0]
            try:
                result, model, notice = _try_provider(
                    config, provider, prompt, system, schema, model, key, attempt_timeout, language, free_only)
            except ErrorIA as error:
                if error.codigo not in FALLBACK_ERRORS and error.status not in (429, 503):
                    raise (first_error or error) from None
                first_error = first_error or error
                continue
            if index:
                source = PROVIDER_NAMES[scheduled[0]["proveedor"]]
                target = PROVIDER_NAMES[provider]
                message = "provider_fallback"
                if first_error.codigo in QUOTA_ERRORS:
                    message = "free_provider_quota_fallback"
                elif first_error.codigo in {"limite", GEMINI_BUSY, PROVIDER_BUSY}:
                    message = "free_provider_busy_fallback"
                notice = i18n.message(message, language, source=source, target=target)
            elif len(scheduled) > 1:
                answered = i18n.message("provider_answered", language, target=PROVIDER_NAMES[provider])
                notice = f"{answered} {notice}" if notice else answered
            if notice:
                _announce(notice)
            return result, model, notice, provider
        raise first_error or ErrorIA("tiempo" if candidates else "sin_proveedor")


def _try_provider(config, provider, prompt, system, schema, model, key, timeout, language, free_only):
    backend = PROVIDERS[provider]
    options = {"retries": 0} if free_only else {}
    deadline = monotonic() + timeout
    try:
        return _validate_result(backend(prompt, system, schema, model, timeout, key, **options), schema, key), model, None
    except ErrorIA as error:
        flash = _provider_preferences(config, provider).get("respaldo_flash")
        remaining = deadline - monotonic()
        if (provider != "gemini_api" or error.codigo != GEMINI_BUSY or model == GEMINI_FLASH_MODEL
                or not (flash is True or flash is None and model == GEMINI_FREE_MODEL) or remaining <= 0):
            raise
        try:
            result = _validate_result(
                backend(prompt, system, schema, GEMINI_FLASH_MODEL, remaining, key, retries=0), schema, key)
        except (ErrorIA, *INVALID_RESULT):
            raise error from None
        notice = i18n.message(
            "gemini_hydrogen_fallback" if model == GEMINI_FREE_MODEL else "gemini_model_fallback", language)
        return result, GEMINI_FLASH_MODEL, notice
    except INVALID_RESULT:
        raise ErrorIA("respuesta_invalida") from None


def _validate_result(result, schema, key):
    result = validate(result, schema)
    if key and rest.contains_secret(result, key):
        raise ErrorIA("respuesta_invalida")
    return result


def _announce(notice):
    if (metadata := response_metadata.get()) is not None:
        metadata["notice"] = notice


def probe(language, provider=None):
    global _tested
    with _config_lock:
        revision = _config_revision
        _tested = None
        perfil.save_tested(None)
    try:
        primary = provider or _first_enabled(_request_settings()[1])
    except (OSError, ValueError):
        raise ErrorIA("proveedor") from None
    answer, model, notice, responder = _complete(
        "Reply OK.", "Reply only with OK.", None, "rapido", language, 20, only=provider)
    # Small local models often add a period: "OK."
    if answer.strip().rstrip(".!").upper() != "OK":
        raise ErrorIA("respuesta_invalida")
    with _config_lock:
        if revision == _config_revision and responder == primary:
            _tested = responder
            try:
                perfil.save_tested({"proveedor": responder, "clave": _key_fingerprint(responder)})
            except (OSError, ValueError):
                pass
    return model, notice


# A short hash of the key that passed the test. A key changed outside Dojo
# (another value in the keyring or the environment) no longer matches, so an
# old "tested" mark is not shown for a key nobody has tried.
def _key_fingerprint(provider):
    if provider not in KEY_NAMES:
        return ""
    value = environment_key(provider) or key_snapshot((provider,))[0][provider].value or ""
    return hashlib.sha256(value.encode()).hexdigest()[:16]


def _saved_tested():
    try:
        record = perfil.saved_tested()
        if record is None or not isinstance(provider := record.get("proveedor"), str) or provider not in MODELS:
            return None
        return provider if record.get("clave") == _key_fingerprint(provider) else None
    except (OSError, ValueError):
        return None


def tested_provider():
    with _config_lock:
        tested = _tested
    if tested is None:
        tested = _saved_tested()
    if tested is None:
        return None
    try:
        keys = key_snapshot((tested,))[0] if tested in KEY_NAMES and not environment_key(tested) else {}
        _, _, _, reason = _settings(perfil.load_profile().get("ia", {}), tested, keys)
    except (OSError, ValueError):
        return None
    return tested if reason is None else None
