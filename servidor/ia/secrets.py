# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Read a restricted dotenv file without evaluating shell syntax."""

import logging
import os
import stat
import tempfile

from servidor.paths import data_dir

KEY_NAMES = {
    "anthropic_api": "ANTHROPIC_API_KEY",
    "openai_api": "OPENAI_API_KEY",
    "gemini_api": "GEMINI_API_KEY",
    "groq_api": "GROQ_API_KEY",
    "openrouter_api": "OPENROUTER_API_KEY",
}
logger = logging.getLogger(__name__)


def read_keys():
    path = data_dir() / "claves.env"
    try:
        if os.name == "nt":
            # Windows permissions come from the user data directory's ACL.
            metadata = path.lstat()
            if (not stat.S_ISREG(metadata.st_mode)
                    or metadata.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                return {}
            fd = os.open(path, os.O_RDONLY | os.O_BINARY)
        else:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return {}
    except OSError:
        logger.warning("Cannot safely open claves.env.")
        return {}
    with os.fdopen(fd, encoding="utf-8", errors="replace") as stream:
        mode = os.fstat(stream.fileno()).st_mode
        if not stat.S_ISREG(mode) or (os.name != "nt" and mode & 0o077):
            logger.warning("Ignoring claves.env because it is not a private regular file (expected mode 600).")
            return {}
        keys = {}
        for record in stream:
            name, sep, value = record.strip().partition("=")
            if sep and name.strip() in KEY_NAMES.values():
                value = value.strip()
                if len(value) >= 2 and value[0] in {"'", '"'} and value[-1] == value[0]:
                    value = value[1:-1]
                if valid_key(value):
                    keys[name.strip()] = value
        return keys


def valid_key(value):
    return bool(value) and all("!" <= character <= "~" and character not in {"'", '"'}
                               for character in value)


def get_key(provider):
    name = KEY_NAMES[provider]
    value = os.environ.get(name, "").strip()
    return value if valid_key(value) else read_keys().get(name)


def save_key(provider, value):
    keys = read_keys()
    keys[KEY_NAMES[provider]] = value
    root = data_dir()
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, delete=False) as stream:
        try:
            if os.name != "nt":
                os.fchmod(stream.fileno(), 0o600)
            for name, secret in keys.items():
                stream.write(f"{name}={secret}\n")
            stream.close()
            os.replace(stream.name, root / "claves.env")
        finally:
            if os.path.exists(stream.name):
                os.unlink(stream.name)
