# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Store provider keys in the OS keyring or a private, restricted dotenv file."""

import logging
import os
import stat
import sys
import tempfile
from threading import Lock

try:
    import keyring
except ImportError:
    keyring = None

from servidor.paths import data_dir

KEY_NAMES = {
    "anthropic_api": "ANTHROPIC_API_KEY",
    "openai_api": "OPENAI_API_KEY",
    "gemini_api": "GEMINI_API_KEY",
    "groq_api": "GROQ_API_KEY",
    "openrouter_api": "OPENROUTER_API_KEY",
}
logger = logging.getLogger(__name__)
SERVICE = "dojo-learn"
_lock = Lock()
_native_backends = {
    "keyring.backends.SecretService.Keyring",
    "keyring.backends.Windows.WinVaultKeyring",
    "keyring.backends.libsecret.Keyring",
}


def _backend_name(backend):
    cls = type(backend)
    return f"{cls.__module__}.{cls.__name__}"


def _usable_backend(selected):
    # Packaged macOS binaries do not yet have a stable signing identity.
    if sys.platform == "darwin":
        return None
    candidates = selected.backends if _backend_name(selected) == "keyring.backends.chainer.ChainerBackend" else [selected]
    return next((backend for backend in candidates if _backend_name(backend) in _native_backends), None)


def _keyring_backend():
    if keyring is None or sys.platform == "darwin":
        return None
    try:
        return _usable_backend(keyring.get_keyring())
    except Exception:
        # System backends can fail with platform-specific exceptions.
        logger.warning("Cannot access the system keyring.")
        return None


def keyring_diagnostic():
    if keyring is None:
        raise RuntimeError("The packaged keyring library is missing.")
    if sys.platform == "linux":
        from keyring.backends import SecretService

        if not hasattr(SecretService, "exceptions"):
            raise RuntimeError("The packaged Secret Service backend is missing its dependencies.")
    selected = keyring.get_keyring()
    return _backend_name(selected), "keyring" if _usable_backend(selected) is not None else "file"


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


def _environment_key(provider):
    value = os.environ.get(KEY_NAMES[provider], "").strip()
    return value if valid_key(value) else None


def _write_keys(keys):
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


def _store_verified(backend, provider, value):
    try:
        backend.set_password(SERVICE, provider, value)
        return backend.get_password(SERVICE, provider) == value
    except Exception:
        logger.warning("Cannot verify a provider key in the system keyring.")
        return False


def stored_key(provider):
    """Return the saved value and location, migrating a legacy key on first access."""
    name = KEY_NAMES[provider]
    with _lock:
        keys = read_keys()
        backend = _keyring_backend()
        if name in keys:
            value = keys[name]
            if backend is None or not _store_verified(backend, provider, value):
                return value, "file"
            del keys[name]
            try:
                _write_keys(keys)
            except OSError:
                logger.warning("Cannot finish migrating a provider key from claves.env.")
                return value, "file"
            return value, "keyring"
        if backend is not None:
            try:
                value = backend.get_password(SERVICE, provider)
                if isinstance(value, str) and valid_key(value):
                    return value, "keyring"
            except Exception:
                logger.warning("Cannot read a provider key from the system keyring.")
        return None, None


def get_key(provider):
    return _environment_key(provider) or stored_key(provider)[0]


def key_status(provider):
    value, location = stored_key(provider)
    return bool(value or _environment_key(provider)), location


def save_key(provider, value):
    with _lock:
        name = KEY_NAMES[provider]
        keys = read_keys()
        backend = _keyring_backend()
        if backend is not None and _store_verified(backend, provider, value):
            if name in keys:
                del keys[name]
                _write_keys(keys)
            return "keyring"
        keys[name] = value
        _write_keys(keys)
        return "file"


def delete_key(provider):
    with _lock:
        name = KEY_NAMES[provider]
        keys = read_keys()
        backend = _keyring_backend()
        if backend is not None:
            try:
                if backend.get_password(SERVICE, provider) is not None:
                    backend.delete_password(SERVICE, provider)
                    if backend.get_password(SERVICE, provider) is not None:
                        raise OSError("The keyring did not remove the provider key.")
            except Exception:
                raise OSError("Cannot delete a provider key from the system keyring.") from None
        if name in keys:
            del keys[name]
            _write_keys(keys)
