# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Load optional preferences for practice and route prompts."""

import os
import tempfile
from threading import RLock

import yaml

from servidor.i18n import LANGUAGES

from servidor.paths import data_dir


_profile_lock = RLock()


def load_profile() -> dict:
    with _profile_lock:
        return _load_profile()


def _load_profile() -> dict:
    try:
        content = (data_dir() / "perfil.yaml").read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    try:
        profile = yaml.safe_load(content)
    except yaml.YAMLError:
        raise ValueError("Invalid perfil.yaml") from None
    if profile is None:
        profile = {}
    if not isinstance(profile, dict):
        raise ValueError("perfil.yaml debe contener un mapa")
    interests = profile.get("intereses", [])
    if not isinstance(interests, list) or any(not isinstance(item, str) for item in interests):
        raise ValueError("intereses debe ser una lista de textos en perfil.yaml")
    if "respaldo_proveedor_gratis" not in profile:
        from servidor.ia.modelos import FREE_MODELS

        config = profile.get("ia")
        priority = config.get("prioridad") if isinstance(config, dict) else None
        profile["respaldo_proveedor_gratis"] = isinstance(priority, list) and any(
            isinstance(item, dict) and item.get("activo") is True and item.get("gratis") is True
            and isinstance(item.get("proveedor"), str) and item["proveedor"] in FREE_MODELS for item in priority
        )
        try:
            _save_profile(profile)
        except OSError:
            pass  # Keep the migrated value in memory; a later save writes it.
    return profile


def practice_context(profile: dict) -> str:
    interests = ", ".join(item.strip() for item in profile.get("intereses", []) if item.strip())
    if interests:
        return f"Varía los contextos de práctica según estos intereses: {interests}."
    return "Varía los contextos de práctica con temas neutros como compras, notas o clima."


def language(default="es") -> str:
    preferred = load_profile().get("idioma")
    return preferred if preferred in tuple(LANGUAGES) else default


def check_updates(profile: dict) -> bool:
    return profile.get("buscar_actualizaciones") is not False


def free_fallback_enabled(profile: dict) -> bool:
    return profile.get("respaldo_proveedor_gratis") is True


def save_preferences(language: str | None = None, updates: bool | None = None,
                     *, free_fallback: bool | None = None, animations: bool | None = None,
                     walkthrough: bool | None = None) -> dict:
    if language is not None and language not in LANGUAGES:
        raise ValueError("Invalid profile language")
    with _profile_lock:
        profile = load_profile()
        if language is not None:
            profile["idioma"] = language
        if updates is not None:
            profile["buscar_actualizaciones"] = updates
        if free_fallback is not None:
            profile["respaldo_proveedor_gratis"] = free_fallback
        if animations is not None:
            profile["animaciones"] = animations
        if walkthrough is not None:
            profile["recorrido_visto"] = walkthrough
        _save_profile(profile)
        return profile


def save_ai(provider: str | None, before_replace=None, *, models=None, flash_fallback=None,
            priority=None, selection=None, url=None) -> dict:
    with _profile_lock:
        profile = load_profile()
        config = profile.get("ia")
        if not isinstance(config, dict):
            config = {}
        by_provider = config.setdefault("por_proveedor", {})
        if not isinstance(by_provider, dict):
            raise ValueError("Invalid AI provider settings")
        previous = config.get("proveedor")
        if isinstance(previous, str) and "modelos" in config:
            by_provider.setdefault(previous, {}).setdefault("modelos", config.pop("modelos"))
        if models is not None or flash_fallback is not None or url is not None:
            selection = by_provider.setdefault(selection or provider, {})
            if not isinstance(selection, dict):
                raise ValueError("Invalid AI provider settings")
            if models is not None:
                previous_models = selection.get("modelos")
                selection["modelos"] = {**(previous_models if isinstance(previous_models, dict) else {}), **models}
            if flash_fallback is not None:
                selection["respaldo_flash"] = flash_fallback
            if url is not None:
                selection["url"] = url
        if priority is not None:
            config["prioridad"] = priority
        config["proveedor"] = provider
        profile["ia"] = config
        _save_profile(profile, before_replace)
        return config


def save_tested(record: dict | None) -> None:
    """Remember the last provider that passed the connection test, or forget it."""
    with _profile_lock:
        profile = load_profile()
        config = profile.get("ia")
        if not isinstance(config, dict):
            if record is None:
                return
            config = profile["ia"] = {}
        if record is None:
            if "probado" not in config:
                return
            config.pop("probado")
        else:
            config["probado"] = record
        _save_profile(profile)


def saved_tested() -> dict | None:
    config = load_profile().get("ia")
    record = config.get("probado") if isinstance(config, dict) else None
    return record if isinstance(record, dict) else None


def _save_profile(profile, before_replace=None):
    profile.setdefault("respaldo_proveedor_gratis", False)
    root = data_dir()
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, delete=False) as stream:
        temp = stream.name
        try:
            yaml.safe_dump(profile, stream, allow_unicode=True, sort_keys=False)
            stream.close()
            if before_replace is not None:
                before_replace()
            os.replace(temp, root / "perfil.yaml")
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
