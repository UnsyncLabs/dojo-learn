# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Paths for the installed examples and local user data."""

import logging
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = (ROOT / "dojo.sh").is_file()
WEB = ROOT / "web" if REPO else ROOT / "servidor" / "web_assets"
EXAMPLES = ROOT / "ejemplos" if REPO else ROOT / "servidor" / "examples"
logger = logging.getLogger(__name__)


def platform_data_dir(platform: str) -> Path:
    if platform == "win32":
        local = os.environ.get("LOCALAPPDATA")
        base = Path(local) if local else Path.home() / "AppData" / "Local"
    elif platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path.home() / ".local" / "share"
    return base / "dojo-learn"


def data_dir() -> Path:
    override = os.environ.get("DOJO_DATOS")
    if override:
        return Path(override).resolve()
    return (ROOT / "datos" if REPO else platform_data_dir(sys.platform)).resolve()


def content_dir(kind: str) -> Path:
    return Path(os.environ.get(f"DOJO_{kind.upper()}") or data_dir() / kind)


def load_catalog(kind, load):
    return merge_catalog(kind, load(content_dir(kind)), load(EXAMPLES / kind))


def merge_catalog(kind, user, examples):
    for key in sorted(user.keys() & examples.keys()):
        logger.warning("El ID %s de %s existe en datos y en ejemplos; se usan los datos del usuario.",
                       key, kind)
    return {**user, **{key: value for key, value in examples.items() if key not in user}}


def writable_yaml(kind: str, item_id: str, folder: Path | None) -> Path:
    folder = folder if folder is not None else content_dir(kind)
    filename = f"{item_id}.yaml"
    if Path(filename).name != filename:
        raise ValueError(f"ID inválido: {item_id!r}")
    target = folder / filename
    if target.resolve().is_relative_to(EXAMPLES.resolve()):
        raise ValueError("Los ejemplos son de sólo lectura")
    folder.mkdir(parents=True, exist_ok=True)
    return target
