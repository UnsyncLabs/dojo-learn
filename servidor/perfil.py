# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Load optional preferences for practice and route prompts."""

import os
import tempfile
from threading import Lock

import yaml

from servidor.i18n import LANGUAGES

from servidor.paths import data_dir


def load_profile() -> dict:
    try:
        content = (data_dir() / "perfil.yaml").read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    try:
        profile = yaml.safe_load(content)
    except yaml.YAMLError:
        raise ValueError("Invalid perfil.yaml") from None
    if profile is None:
        return {}
    if not isinstance(profile, dict):
        raise ValueError("perfil.yaml debe contener un mapa")
    interests = profile.get("intereses", [])
    if not isinstance(interests, list) or any(not isinstance(item, str) for item in interests):
        raise ValueError("intereses debe ser una lista de textos en perfil.yaml")
    return profile


def practice_context(profile: dict) -> str:
    interests = ", ".join(item.strip() for item in profile.get("intereses", []) if item.strip())
    if interests:
        return f"Varía los contextos de práctica según estos intereses: {interests}."
    return "Varía los contextos de práctica con temas neutros como compras, notas o clima."


_profile_lock = Lock()


def language(default="es") -> str:
    preferred = load_profile().get("idioma")
    return preferred if preferred in tuple(LANGUAGES) else default


def check_updates(profile: dict) -> bool:
    return profile.get("buscar_actualizaciones") is not False


def save_preferences(language: str | None = None, updates: bool | None = None) -> dict:
    if language is not None and language not in LANGUAGES:
        raise ValueError("Invalid profile language")
    with _profile_lock:
        profile = load_profile()
        if language is not None:
            profile["idioma"] = language
        if updates is not None:
            profile["buscar_actualizaciones"] = updates
        _save_profile(profile)
        return profile


def save_ai(provider: str | None, before_replace=None) -> None:
    with _profile_lock:
        profile = load_profile()
        config = profile.get("ia")
        if not isinstance(config, dict):
            config = {}
        config["proveedor"] = provider
        profile["ia"] = config
        _save_profile(profile, before_replace)


def _save_profile(profile, before_replace=None):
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
