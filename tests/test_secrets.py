# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import os
import stat
from types import SimpleNamespace

import pytest

from servidor.ia import secrets

PROVIDER = "groq_api"
NAME = secrets.KEY_NAMES[PROVIDER]
VALUE = "private-test-value"
ACCOUNT = ("dojo-learn", PROVIDER)


class FakeBackend:
    def __init__(self):
        self.keys = {}
        self.readback = None

    def set_password(self, service, account, value):
        self.keys[(service, account)] = value

    def get_password(self, service, account):
        if self.readback == "error":
            raise RuntimeError(VALUE)
        if self.readback == "mismatch":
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
    return tmp_path / "claves.env", native, keyring


def write_legacy(path, content=f"{NAME}={VALUE}\n"):
    path.write_text(content, encoding="utf-8")
    path.chmod(0o600)


def test_migrates_matching_key_without_losing_other_entries(key_storage):
    path, backend, _ = key_storage
    write_legacy(path, f"{NAME}='{VALUE}'\nGEMINI_API_KEY=other-key\n")
    assert secrets.stored_key(PROVIDER) == (VALUE, "keyring")
    assert backend.keys == {ACCOUNT: VALUE}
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
    assert backend.keys == {ACCOUNT: VALUE}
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


def test_chained_backend_uses_only_approved_native_backend(key_storage):
    _, native, keyring = key_storage
    insecure = backend_class("keyrings.alt.file", "PlaintextKeyring")()
    chain = backend_class("keyring.backends.chainer", "ChainerBackend")()
    chain.backends = [insecure, native]
    keyring.get_keyring = lambda: chain
    assert secrets.save_key(PROVIDER, VALUE) == "keyring"
    assert native.keys == {ACCOUNT: VALUE}
    assert insecure.keys == chain.keys == {}


def test_environment_wins_over_keyring(key_storage, monkeypatch):
    _, backend, _ = key_storage
    assert secrets.save_key(PROVIDER, VALUE) == "keyring"
    monkeypatch.setenv(NAME, " environment-key ")
    backend.readback = "error"
    assert secrets.get_key(PROVIDER) == "environment-key"


def test_delete_removes_key_from_file_and_keyring(key_storage):
    path, backend, _ = key_storage
    backend.keys[ACCOUNT] = VALUE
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
