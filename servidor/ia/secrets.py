# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Store provider keys in the OS keyring or a private dotenv file."""

import logging
import os
import stat
import sys
import tempfile
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from threading import Event, Lock, Thread
from time import monotonic, sleep
from uuid import UUID, uuid4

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
KEYRING_TIMEOUT = 1.5
FILE_LOCK_TIMEOUT = 3.0
WINDOWS_BLOB_LIMIT = 2560
_lock = Lock()
_pending = None
_pending_write = False
_sessions = {}
_native_backends = {
    "keyring.backends.SecretService.Keyring",
    "keyring.backends.Windows.WinVaultKeyring",
    "keyring.backends.libsecret.Keyring",
    "keyring.backends.kwallet.DBusKeyring",
    "keyring.backends.kwallet.DBusKeyringKWallet4",
}


class KeyFileError(OSError):
    """The existing key file could not be read safely."""


class KeyringUnavailable(OSError):
    """The credential store could not complete an operation."""


class KeyringLocked(KeyringUnavailable):
    pass


class KeyringTimeout(KeyringUnavailable):
    pass


@dataclass(frozen=True)
class StoredKey:
    value: str | None
    location: str | None
    conflict: bool = False


class KeyringSession:
    def __init__(self):
        self.backend = None
        self.state = None
        self.cache = {}

    def call(self, operation, *args, mutating=False):
        try:
            return _bounded(operation, *args, mutating=mutating)
        except KeyringLocked:
            self.state = "locked"
            raise
        except KeyringTimeout:
            self.state = "unavailable"
            logger.warning("The system keyring did not respond in time.")
            raise
        except Exception:
            self.state = "unavailable"
            logger.warning("Cannot access the system keyring.")
            raise KeyringUnavailable("Cannot access the system keyring.") from None

    def detect(self):
        if self.state is None:
            try:
                self.backend = self.call(_keyring_backend)
            except KeyringUnavailable:
                return None
            self.state = "ready" if self.backend is not None else "file"
        return self.backend if self.state == "ready" else None


def _bounded(operation, *args, mutating=False):
    # Keep at most one abandoned native call in flight. A refresh can retry
    # once it returns. Daemon threads cannot hold the server open on exit.
    global _pending, _pending_write
    if _pending is not None and not _pending.is_set():
        raise KeyringTimeout("The system keyring is still busy.")
    done = Event()
    result = []
    errors = []

    def worker():
        try:
            result.append(operation(*args))
        except Exception as error:
            errors.append(error)
        finally:
            done.set()

    _pending = done
    _pending_write = mutating
    Thread(target=worker, daemon=True).start()
    if not done.wait(KEYRING_TIMEOUT):
        raise KeyringTimeout("The system keyring did not respond in time.")
    if errors:
        raise errors[0]
    return result[0]


def _backend_name(backend):
    cls = type(backend)
    return f"{cls.__module__}.{cls.__name__}"


def _usable_backend(selected):
    # Packaged macOS binaries do not yet have a stable signing identity.
    if sys.platform == "darwin":
        return None
    candidates = (selected.backends if _backend_name(selected) == "keyring.backends.chainer.ChainerBackend"
                  else [selected])
    return next((backend for backend in candidates if _backend_name(backend) in _native_backends), None)


class SecretServiceWithoutPrompts:
    """Use Secret Storage directly, including when KWallet hosts Secret Service."""

    @contextmanager
    def collection(self):
        import secretstorage

        try:
            with closing(secretstorage.dbus_init()) as connection:
                # get_default_collection can prompt to create a missing collection.
                collection = secretstorage.Collection(connection)
                if collection.is_locked():
                    raise KeyringLocked("The default collection is locked.")
                yield collection
        except secretstorage.LockedException:
            raise KeyringLocked("The default collection or item is locked.") from None

    def check(self):
        with self.collection():
            pass

    @staticmethod
    def attributes(service, provider):
        return {"service": service, "username": provider, "application": SERVICE}

    def get_password(self, service, provider):
        with self.collection() as collection:
            item = next(collection.search_items(self.attributes(service, provider)), None)
            return item.get_secret().decode("utf-8") if item is not None else None

    def set_password(self, service, provider, value):
        from secretstorage.util import SS_PREFIX, format_secret, open_session

        with self.collection() as collection:
            attributes = self.attributes(service, provider)
            for item in collection.search_items(attributes):
                item.ensure_not_locked()
            session = open_session(collection.connection)
            properties = {
                SS_PREFIX + "Item.Label": ("s", f"Dojo ({provider})"),
                SS_PREFIX + "Item.Attributes": ("a{ss}", attributes),
            }
            path, prompt = collection._collection.call(
                "CreateItem", "a{sv}(oayays)b", properties,
                format_secret(session, value.encode("utf-8"), "text/plain"), True,
            )
            # Even if the collection locks after our check, never run a prompt.
            if path == "/" or prompt != "/":
                raise KeyringLocked("Storing the key requires a keyring prompt.")

    def delete_password(self, service, provider):
        with self.collection() as collection:
            for item in collection.search_items(self.attributes(service, provider)):
                item.ensure_not_locked()
                prompt, = item._item.call("Delete", "")
                if prompt != "/":
                    raise KeyringLocked("Deleting the key requires a keyring prompt.")


class WindowsCredentials:
    """Use one Credential Manager target per provider within a service."""

    def __init__(self, backend):
        self.backend = backend
        self.backend.persist = "local machine"

    def get_password(self, service, provider):
        record = self.backend._read_credential(f"{provider}@{service}")
        return record.value if record is not None else None

    def set_password(self, service, provider, value):
        self.backend._set_password(f"{provider}@{service}", provider, value)

    def delete_password(self, service, provider):
        self.backend._delete_password(f"{provider}@{service}")


def _native_adapter(backend):
    if sys.platform == "win32":
        return WindowsCredentials(backend)
    adapter = SecretServiceWithoutPrompts()
    adapter.check()
    return adapter


def _keyring_backend():
    if keyring is None or sys.platform == "darwin":
        return None
    backend = _usable_backend(keyring.get_keyring())
    return _native_adapter(backend) if backend is not None else None


def _session(root):
    if root not in _sessions:
        _sessions[root] = KeyringSession()
    return _sessions[root]


def refresh_keyring():
    with _lock:
        _sessions.pop(data_dir(), None)


def keyring_diagnostic():
    with _lock:
        session = KeyringSession()
        try:
            selected = session.call(keyring.get_keyring) if keyring is not None else None
        except KeyringUnavailable:
            selected = None
        if session.state is None:
            session.detect()
        location = "keyring" if session.state == "ready" else session.state
        return _backend_name(selected) if selected is not None else "unavailable", location


def keyring_selftest():
    """Exercise the native store without accessing any provider key."""
    with _lock:
        session = KeyringSession()
        backend = session.detect()
        if backend is None:
            if sys.platform != "darwin":
                raise RuntimeError("The system keyring is unavailable.")
            return session.state
        provider = uuid4().hex
        value = uuid4().hex
        service = "dojo-learn-selftest"
        try:
            session.call(backend.set_password, service, provider, value, mutating=True)
            if session.call(backend.get_password, service, provider) != value:
                raise RuntimeError("Keyring self-test readback failed.")
        finally:
            _remove_verified(session, backend, service, provider)
        return "keyring"


@contextmanager
def _file_lock(root):
    root.mkdir(parents=True, exist_ok=True)
    lock_path = root / "claves.lock"
    flags = (os.O_CREAT | os.O_RDWR | os.O_BINARY if os.name == "nt"
             else os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK)
    fd = os.open(lock_path, flags, 0o600)
    prior = _pending
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise KeyFileError("The key lock is not a regular file.")
        if os.name == "nt":
            import msvcrt

            def acquire():
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            def acquire():
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

        deadline = monotonic() + FILE_LOCK_TIMEOUT
        while True:
            try:
                acquire()
                break
            except OSError as error:
                if monotonic() >= deadline:
                    raise KeyFileError("Could not acquire the key file lock.") from error
                sleep(0.025)
        yield
    finally:
        if _pending is not prior and _pending_write and not _pending.is_set():
            # Keep other processes out while a timed-out native write finishes.
            def release_when_done(done):
                done.wait()
                os.close(fd)

            Thread(target=release_when_done, args=(_pending,), daemon=True).start()
        else:
            os.close(fd)


def _service(root, *, create=False):
    path = root / "keyring-id"
    try:
        identifier = UUID(path.read_text(encoding="ascii").strip()).hex
    except FileNotFoundError:
        if not create:
            return None
        identifier = uuid4().hex
        _replace_private(path, identifier + "\n")
    except (OSError, ValueError):
        raise KeyFileError("Cannot read the keyring ID.") from None
    return f"{SERVICE}:{identifier}"


def read_keys():
    return _read_keys(data_dir())


def _read_keys(root):
    path = root / "claves.env"
    try:
        if os.name == "nt":
            metadata = path.lstat()
            if (not stat.S_ISREG(metadata.st_mode)
                    or metadata.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                raise KeyFileError("claves.env is not a regular file.")
            fd = os.open(path, os.O_RDONLY | os.O_BINARY)
        else:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return {}
    except OSError:
        raise KeyFileError("Cannot safely open claves.env.") from None
    try:
        with os.fdopen(fd, encoding="utf-8") as stream:
            metadata = os.fstat(stream.fileno())
            if not stat.S_ISREG(metadata.st_mode):
                raise KeyFileError("claves.env is not a regular file.")
            if os.name == "nt":
                _check_windows_file(stream.fileno())
            elif metadata.st_mode & 0o077 or metadata.st_uid != os.geteuid():
                raise KeyFileError("claves.env is not a private file.")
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
    except (OSError, UnicodeError):
        raise KeyFileError("Cannot safely read claves.env.") from None


def valid_key(value):
    return bool(value) and all("!" <= character <= "~" and character not in {"'", '"'}
                               for character in value)


def environment_key(provider):
    value = os.environ.get(KEY_NAMES[provider], "").strip()
    return value if valid_key(value) else None


def _windows_user_sid():
    import ctypes as c
    from servidor.ia import appcontainer as win

    # GetCurrentProcessToken is a pseudo handle on all supported Windows versions.
    token = win.P(-4)
    get_token = win.api(win.security, "GetTokenInformation", win.w.BOOL,
                        win.P, win.D, win.P, win.D, c.POINTER(win.D))
    size = win.D()
    get_token(token, 1, None, 0, c.byref(size))  # TokenUser
    if not size.value:
        raise c.WinError(c.get_last_error())
    buffer = c.create_string_buffer(size.value)
    win.checked(get_token(token, 1, buffer, size, c.byref(size)))
    return win.sid_text(win.P.from_buffer(buffer))


def _check_windows_file(fd):
    import ctypes as c
    import msvcrt
    from servidor.ia import appcontainer as win

    get_security_info = win.api(win.security, "GetSecurityInfo", win.D, win.P, win.D, win.D,
                                c.POINTER(win.P), win.P, c.POINTER(win.P), win.P, c.POINTER(win.P))
    get_ace = win.api(win.security, "GetAce", win.w.BOOL, win.P, win.D, c.POINTER(win.P))
    owner, dacl, descriptor = win.P(), win.P(), win.P()
    flags = win.DACL_SECURITY_INFORMATION | win.OWNER_SECURITY_INFORMATION
    win.check_status(get_security_info(msvcrt.get_osfhandle(fd), win.SE_FILE_OBJECT, flags,
                                       c.byref(owner), None, c.byref(dacl), None, c.byref(descriptor)))
    try:
        if not dacl:
            raise KeyFileError("claves.env has an unrestricted DACL.")
        # Accept the default Windows profile ACL used by older versions.
        allowed = {_windows_user_sid(), "S-1-5-18", "S-1-5-32-544"}
        if not owner or win.sid_text(owner) not in allowed:
            raise KeyFileError("claves.env is owned by another Windows account.")
        # An ACL stores AceCount as a WORD at offset 4. A basic allow ACE
        # stores its SID after the four-byte ACE header and DWORD access mask.
        ace_count = c.c_ushort.from_address(dacl.value + 4).value
        for index in range(ace_count):
            ace = win.P()
            win.checked(get_ace(dacl, index, c.byref(ace)))
            ace_type = c.c_ubyte.from_address(ace.value).value
            if ace_type == 1:  # ACCESS_DENIED_ACE_TYPE
                continue
            if ace_type != 0 or win.sid_text(ace.value + 8) not in allowed:
                raise KeyFileError("claves.env grants access to another Windows account.")
    finally:
        win.local_free(descriptor)


def _restrict_windows_file(path):
    # Apply the existing Win32 DACL primitives to the empty temporary file.
    from ctypes import byref
    from ctypes.wintypes import BOOL
    from servidor.ia import appcontainer as win

    owner = _windows_user_sid()
    descriptor, dacl = win.P(), win.P()
    present, defaulted = BOOL(), BOOL()
    win.checked(win.convert_descriptor(f"D:P(A;;FA;;;{owner})", 1, byref(descriptor), None))
    try:
        win.checked(win.get_dacl(descriptor, byref(present), byref(dacl), byref(defaulted)))
        flags = win.DACL_SECURITY_INFORMATION | win.PROTECTED_DACL_SECURITY_INFORMATION
        win.check_status(win.set_security(str(path), win.SE_FILE_OBJECT, flags, None, None, dacl, None))
    finally:
        win.local_free(descriptor)


def _replace_private(path: Path, text):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        try:
            if os.name == "nt":
                _restrict_windows_file(Path(stream.name))
            else:
                os.fchmod(stream.fileno(), 0o600)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            os.replace(stream.name, path)
        finally:
            stream.close()
            if os.path.exists(stream.name):
                os.unlink(stream.name)


def _write_keys(keys):
    _replace_private(data_dir() / "claves.env", "".join(f"{name}={secret}\n" for name, secret in keys.items()))


def _fits_keyring(value):
    return sys.platform != "win32" or len(value.encode("utf-16-le")) <= WINDOWS_BLOB_LIMIT


def _store_verified(session, backend, service, provider, value):
    session.call(backend.set_password, service, provider, value, mutating=True)
    if session.call(backend.get_password, service, provider) != value:
        raise KeyringUnavailable("Could not verify the system keyring write.")


def _remove_verified(session, backend, service, provider):
    if session.call(backend.get_password, service, provider) is not None:
        session.call(backend.delete_password, service, provider, mutating=True)
        if session.call(backend.get_password, service, provider) is not None:
            raise KeyringUnavailable("Could not verify the system keyring deletion.")


def _restore(session, backend, service, provider, previous):
    try:
        if previous is None:
            _remove_verified(session, backend, service, provider)
        else:
            _store_verified(session, backend, service, provider, previous)
    except KeyringUnavailable:
        logger.error("Could not restore the previous system keyring entry.")
        raise


def _load_key(root, session, provider, keys):
    name = KEY_NAMES[provider]
    value = keys.get(name)
    fallback = StoredKey(value, "file" if value else None)
    backend = session.detect()
    if backend is None:
        return fallback
    service = _service(root)
    try:
        previous = session.call(backend.get_password, service, provider) if service else None
        if value is None:
            return StoredKey(previous, "keyring") if isinstance(previous, str) and valid_key(previous) else fallback
        if previous is not None and previous != value:
            logger.warning("A provider has different keys in the system keyring and claves.env.")
            if isinstance(previous, str) and valid_key(previous):
                return StoredKey(previous, "keyring", conflict=True)
            return StoredKey(value, "file", conflict=True)
        if previous is None:
            if not _fits_keyring(value):
                return fallback
            service = _service(root, create=True)
            _store_verified(session, backend, service, provider, value)
        _write_keys({entry: key for entry, key in keys.items() if entry != name})
        del keys[name]
        return StoredKey(value, "keyring")
    except KeyringUnavailable:
        return fallback
    except KeyFileError:
        raise
    except OSError:
        logger.warning("Cannot finish migrating a provider key from claves.env.")
        return fallback


def key_snapshot(providers=KEY_NAMES):
    root = data_dir()
    with _lock:
        session = _session(root)
        missing = [provider for provider in providers if provider not in session.cache]
        if missing:
            with _file_lock(root):
                keys = read_keys()
                for provider in missing:
                    session.cache[provider] = _load_key(root, session, provider, keys)
        return {provider: session.cache[provider] for provider in providers}, session.state


def stored_key(provider):
    item = key_snapshot((provider,))[0][provider]
    return item.value, item.location


def get_key(provider):
    return environment_key(provider) or stored_key(provider)[0]


def key_status(provider):
    value, location = stored_key(provider)
    return bool(value or environment_key(provider)), location


def _save_in_keyring(session, backend, service, provider, value, keys):
    try:
        previous = session.call(backend.get_password, service, provider)
    except KeyringUnavailable:
        return False
    try:
        _store_verified(session, backend, service, provider, value)
    except KeyringTimeout:
        # A native write might still finish. Preserve the file and report the
        # failure instead of claiming a successful save.
        raise
    except KeyringUnavailable:
        return False
    name = KEY_NAMES[provider]
    if name in keys:
        try:
            _write_keys({entry: key for entry, key in keys.items() if entry != name})
        except OSError:
            _restore(session, backend, service, provider, previous)
            raise
    return True


def save_key(provider, value):
    root = data_dir()
    name = KEY_NAMES[provider]
    with _lock, _file_lock(root):
        session = _session(root)
        session.cache.pop(provider, None)
        keys = read_keys()
        backend = session.detect()
        service = _service(root)
        if backend is not None and _fits_keyring(value):
            service = _service(root, create=True)
            if _save_in_keyring(session, backend, service, provider, value, keys):
                session.cache[provider] = StoredKey(value, "keyring")
                return "keyring"
        if service is not None and sys.platform != "darwin":
            # An older key left in the keyring would win over the file once
            # the keyring answers again. Remove it before saving to the file.
            if backend is None:
                raise KeyringUnavailable("Cannot remove the previous system keyring entry.")
            _remove_verified(session, backend, service, provider)
        keys[name] = value
        _write_keys(keys)
        session.cache[provider] = StoredKey(value, "file")
        return "file"


def delete_key(provider):
    root = data_dir()
    name = KEY_NAMES[provider]
    with _lock, _file_lock(root):
        session = _session(root)
        session.cache.pop(provider, None)
        keys = read_keys()
        service = _service(root)
        if service is not None and sys.platform != "darwin":
            backend = session.detect()
            if backend is None:
                raise KeyringUnavailable("Cannot verify deletion from the system keyring.")
            _remove_verified(session, backend, service, provider)
        if name in keys:
            del keys[name]
            _write_keys(keys)
        session.cache[provider] = StoredKey(None, None)
