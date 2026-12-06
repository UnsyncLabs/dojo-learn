# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)

import os
import stat
from threading import Event
from time import monotonic
from types import SimpleNamespace

import pytest

from servidor.ia import secrets

native_adapter = secrets._native_adapter

PROVIDER = "groq_api"
NAME = secrets.KEY_NAMES[PROVIDER]
VALUE = "private-test-value"
def account(path):
    identifier = (path.parent / "keyring-id").read_text(encoding="ascii").strip()
    return f"dojo-learn:{identifier}", PROVIDER


class FakeBackend:
    def __init__(self):
        self.keys = {}
        self.readback = None
        self.get_calls = []

    def set_password(self, service, account, value):
        self.keys[(service, account)] = value

    def get_password(self, service, account):
        self.get_calls.append((service, account))
        if self.readback == "error" and (service, account) in self.keys:
            raise RuntimeError(VALUE)
        if self.readback == "mismatch" and (service, account) in self.keys:
            return "different-value"
        return self.keys.get((service, account))

    def delete_password(self, service, account):
        del self.keys[(service, account)]


def backend_class(module, name):
    return type(name, (FakeBackend,), {"__module__": module})


@pytest.fixture
def key_storage(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.delenv(NAME, raising=False)
    monkeypatch.setattr(secrets, "sys", SimpleNamespace(platform="linux"))
    native = backend_class("keyring.backends.SecretService", "Keyring")()
    keyring = SimpleNamespace(get_keyring=lambda: native)
    monkeypatch.setattr(secrets, "keyring", keyring)
    monkeypatch.setattr(secrets, "_native_adapter", lambda backend: backend)
    return tmp_path / "claves.env", native, keyring


def write_legacy(path, content=f"{NAME}={VALUE}\n"):
    path.write_text(content, encoding="utf-8")
    path.chmod(0o600)


def test_migrates_matching_key_without_losing_other_entries(key_storage):
    path, backend, _ = key_storage
    write_legacy(path, f"{NAME}='{VALUE}'\nGEMINI_API_KEY=other-key\n")
    assert secrets.stored_key(PROVIDER) == (VALUE, "keyring")
    assert backend.keys == {account(path): VALUE}
    assert path.read_text(encoding="utf-8") == "GEMINI_API_KEY=other-key\n"
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert secrets.get_key(PROVIDER) == VALUE


@pytest.mark.parametrize("readback", ["error", "mismatch"])
def test_migration_keeps_file_when_readback_cannot_be_verified(key_storage, caplog, readback):
    path, backend, _ = key_storage
    write_legacy(path, f'{NAME}="{VALUE}"\n')
    original = path.read_bytes()
    backend.readback = readback
    assert secrets.stored_key(PROVIDER) == (VALUE, "file")
    assert backend.keys == {account(path): VALUE}
    assert path.read_bytes() == original
    assert VALUE not in caplog.text


@pytest.mark.parametrize(("module", "name"), [
    ("keyring.backends.fail", "Keyring"),
    ("keyring.backends.null", "Keyring"),
    ("keyrings.alt.file", "PlaintextKeyring"),
    ("keyrings.alt.other", "Keyring"),
    ("third_party", "PlaintextKeyring"),
])
def test_unusable_backends_fall_back_to_file(key_storage, module, name):
    path, _, keyring = key_storage
    insecure = backend_class(module, name)()
    keyring.get_keyring = lambda: insecure
    assert secrets.save_key(PROVIDER, VALUE) == "file"
    assert secrets.key_status(PROVIDER) == (True, "file")
    assert secrets.get_key(PROVIDER) == VALUE
    assert path.exists()
    assert insecure.keys == {}


@pytest.mark.parametrize(("module", "name"), [
    ("keyring.backends.SecretService", "Keyring"),
    ("keyring.backends.kwallet", "DBusKeyring"),
    ("keyring.backends.kwallet", "DBusKeyringKWallet4"),
])
def test_chained_backend_uses_only_approved_native_backend(key_storage, module, name):
    path, _, keyring = key_storage
    native = backend_class(module, name)()
    insecure = backend_class("keyrings.alt.file", "PlaintextKeyring")()
    chain = backend_class("keyring.backends.chainer", "ChainerBackend")()
    chain.backends = [insecure, native]
    keyring.get_keyring = lambda: chain
    assert secrets.save_key(PROVIDER, VALUE) == "keyring"
    assert native.keys == {account(path): VALUE}
    assert insecure.keys == chain.keys == {}


def test_environment_wins_over_keyring(key_storage, monkeypatch):
    _, backend, _ = key_storage
    assert secrets.save_key(PROVIDER, VALUE) == "keyring"
    monkeypatch.setenv(NAME, " environment-key ")
    backend.readback = "error"
    assert secrets.get_key(PROVIDER) == "environment-key"


def test_delete_removes_key_from_file_and_keyring(key_storage):
    path, backend, _ = key_storage
    secrets._service(path.parent, create=True)
    backend.keys[account(path)] = VALUE
    write_legacy(path, f"{NAME}={VALUE}\nGEMINI_API_KEY=other-key\n")
    secrets.delete_key(PROVIDER)
    secrets.delete_key(PROVIDER)
    assert backend.keys == {}
    assert path.read_text(encoding="utf-8") == "GEMINI_API_KEY=other-key\n"
    assert secrets.key_status(PROVIDER) == (False, None)


def test_macos_defaults_to_file(key_storage, monkeypatch):
    path, backend, _ = key_storage
    monkeypatch.setattr(secrets, "sys", SimpleNamespace(platform="darwin"))
    assert secrets.save_key(PROVIDER, VALUE) == "file"
    assert secrets.key_status(PROVIDER) == (True, "file")
    assert path.exists()
    assert backend.keys == {}


def test_save_removes_file_entry_and_rolls_back_on_file_error(key_storage, monkeypatch):
    path, backend, _ = key_storage
    assert secrets.save_key(PROVIDER, VALUE) == "keyring"
    write_legacy(path, f"{NAME}=legacy-key\nGEMINI_API_KEY=other-key\n")
    original = path.read_bytes()

    def fail_write(_keys):
        raise OSError("disk full")

    with monkeypatch.context() as patch:
        patch.setattr(secrets, "_write_keys", fail_write)
        with pytest.raises(OSError, match="disk full"):
            secrets.save_key(PROVIDER, "new-key")
    assert backend.keys == {account(path): VALUE}
    assert path.read_bytes() == original
    assert secrets.save_key(PROVIDER, "new-key") == "keyring"
    assert backend.keys == {account(path): "new-key"}
    assert path.read_text(encoding="utf-8") == "GEMINI_API_KEY=other-key\n"


def test_failed_file_cleanup_removes_new_keyring_entry(key_storage, monkeypatch):
    path, backend, _ = key_storage
    write_legacy(path)

    def fail_write(_keys):
        raise OSError("disk full")

    monkeypatch.setattr(secrets, "_write_keys", fail_write)
    with pytest.raises(OSError, match="disk full"):
        secrets.save_key(PROVIDER, "new-key")
    assert not backend.keys
    assert path.read_text(encoding="utf-8") == f"{NAME}={VALUE}\n"


def test_conflicting_migration_keeps_both_values(key_storage, caplog):
    path, backend, _ = key_storage
    secrets.save_key(PROVIDER, VALUE)
    write_legacy(path, f"{NAME}=different-key\n")
    original = path.read_bytes()
    secrets.refresh_keyring()
    keys, _ = secrets.key_snapshot((PROVIDER,))
    assert keys[PROVIDER] == secrets.StoredKey(VALUE, "keyring", conflict=True)
    assert backend.keys == {account(path): VALUE}
    assert path.read_bytes() == original
    assert VALUE not in caplog.text and "different-key" not in caplog.text


@pytest.mark.parametrize("cannot_access", ["backend_unavailable", "delete_error"])
def test_delete_preserves_file_if_keyring_is_unverifiable(key_storage, monkeypatch, cannot_access):
    path, backend, keyring = key_storage
    secrets.save_key(PROVIDER, VALUE)
    write_legacy(path)
    original = path.read_bytes()

    def fail_delete(*_args):
        raise RuntimeError(VALUE)

    if cannot_access == "backend_unavailable":
        keyring.get_keyring = lambda: None
    else:
        monkeypatch.setattr(backend, "delete_password", fail_delete)
    secrets.refresh_keyring()
    with pytest.raises(secrets.KeyringUnavailable):
        secrets.delete_key(PROVIDER)
    assert path.read_bytes() == original
    assert backend.keys == {account(path): VALUE}


@pytest.mark.parametrize("contents", [b"\xff", b"ANTHROPIC_API_KEY=legacy-key\n"])
def test_unreadable_file_is_not_overwritten(key_storage, contents):
    path, backend, _ = key_storage
    if contents.isascii() and os.name == "nt":
        pytest.skip("requires POSIX file mode bits")
    path.write_bytes(contents)
    path.chmod(0o644 if contents.isascii() else 0o600)
    with pytest.raises(secrets.KeyFileError, match="claves.env"):
        secrets.read_keys()
    with pytest.raises(secrets.KeyFileError, match="claves.env"):
        secrets.save_key(PROVIDER, VALUE)
    assert path.read_bytes() == contents
    assert not backend.keys


def test_windows_credential_limit_is_utf16_and_large_keys_stay_in_file(key_storage, monkeypatch):
    path, backend, _ = key_storage
    monkeypatch.setattr(secrets, "sys", SimpleNamespace(platform="win32"))
    assert secrets._fits_keyring("x" * 1280)
    assert secrets._fits_keyring("𐐀" * 640)
    assert not secrets._fits_keyring("𐐀" * 641)
    assert secrets.save_key(PROVIDER, VALUE) == "keyring"
    assert secrets.save_key(PROVIDER, "x" * 1281) == "file"
    assert not backend.keys
    assert secrets.get_key(PROVIDER) == "x" * 1281
    assert path.exists()


def test_locked_collection_does_not_unlock_and_redetect_retries(key_storage, monkeypatch):
    import sys

    path, backend, _ = key_storage
    write_legacy(path)
    locked = True
    calls = []

    class Collection:
        def __init__(self, connection):
            calls.append(connection)

        def is_locked(self):
            return locked

        def unlock(self):
            pytest.fail("Dojo must not unlock the collection")

    monkeypatch.setitem(sys.modules, "secretstorage", SimpleNamespace(
        dbus_init=lambda: SimpleNamespace(close=lambda: None), Collection=Collection,
        LockedException=type("LockedException", (Exception,), {}),
    ))
    monkeypatch.setattr(secrets, "_native_adapter", native_adapter)
    started = monotonic()
    keys, state = secrets.key_snapshot((PROVIDER,))
    assert monotonic() - started < secrets.KEYRING_TIMEOUT
    assert state == "locked" and keys[PROVIDER].location == "file"
    assert secrets.key_snapshot((PROVIDER,))[1] == "locked"
    assert len(calls) == 1

    locked = False
    monkeypatch.setattr(secrets, "_native_adapter", lambda _backend: backend)
    secrets.refresh_keyring()
    assert secrets.stored_key(PROVIDER) == (VALUE, "keyring")
    assert backend.keys == {account(path): VALUE}


def test_timed_out_backend_is_disabled_until_redetect(key_storage, monkeypatch):
    path, _, keyring = key_storage
    write_legacy(path)
    pending = Event()
    returned = Event()
    detect = keyring.get_keyring
    monkeypatch.setattr(secrets, "KEYRING_TIMEOUT", 0.05)

    def slow_detect():
        pending.wait(3)
        returned.set()
        return detect()

    keyring.get_keyring = slow_detect
    try:
        assert secrets.stored_key(PROVIDER) == (VALUE, "file")
        assert secrets.key_snapshot((PROVIDER,))[1] == "unavailable"
        assert not returned.is_set()
        assert secrets.save_key(PROVIDER, "updated-file-key") == "file"
        assert secrets.get_key(PROVIDER) == "updated-file-key"
    finally:
        pending.set()
        assert secrets._pending.wait(2)
    keyring.get_keyring = detect
    secrets.refresh_keyring()
    assert secrets.stored_key(PROVIDER) == ("updated-file-key", "keyring")


def test_data_directories_have_separate_services(key_storage, monkeypatch):
    path, backend, _ = key_storage
    secrets.save_key(PROVIDER, VALUE)
    other = path.parent / "other"
    monkeypatch.setenv("DOJO_DATOS", str(other))
    assert secrets.get_key(PROVIDER) is None
    secrets.save_key(PROVIDER, "other-key")
    assert len(backend.keys) == 2
    monkeypatch.setenv("DOJO_DATOS", str(path.parent))
    assert secrets.get_key(PROVIDER) == VALUE


def test_new_key_is_not_saved_over_an_unreachable_keyring_entry(key_storage):
    # The old keyring entry would win once the keyring answers again.
    path, backend, keyring = key_storage
    assert secrets.save_key(PROVIDER, "old-key") == "keyring"
    native = keyring.get_keyring
    keyring.get_keyring = lambda: None
    secrets.refresh_keyring()
    with pytest.raises(secrets.KeyringUnavailable):
        secrets.save_key(PROVIDER, "new-key")
    assert not path.exists()
    keyring.get_keyring = native
    secrets.refresh_keyring()
    assert secrets.save_key(PROVIDER, "new-key") == "keyring"
    assert secrets.key_snapshot((PROVIDER,))[0][PROVIDER] == secrets.StoredKey("new-key", "keyring")


def test_key_saved_to_file_removes_the_old_keyring_entry(key_storage, monkeypatch):
    path, backend, _ = key_storage
    assert secrets.save_key(PROVIDER, "old-key") == "keyring"
    monkeypatch.setattr(secrets, "_fits_keyring", lambda _value: False)
    assert secrets.save_key(PROVIDER, "new-key") == "file"
    assert backend.keys == {}
    secrets.refresh_keyring()
    assert secrets.stored_key(PROVIDER) == ("new-key", "file")
