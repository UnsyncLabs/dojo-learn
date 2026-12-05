# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Read the Antigravity session from Windows Credential Manager."""

import ctypes as c
from ctypes import wintypes as w
import json

CRED_TYPE_GENERIC = 1
MAX_BLOB_SIZE = 64 * 1024


class Credential(c.Structure):
    _fields_ = [
        ("flags", w.DWORD), ("type", w.DWORD),
        ("target_name", w.LPWSTR), ("comment", w.LPWSTR),
        ("last_written", w.FILETIME), ("blob_size", w.DWORD), ("blob", c.c_void_p),
        ("persist", w.DWORD), ("attribute_count", w.DWORD), ("attributes", c.c_void_p),
        ("target_alias", w.LPWSTR), ("user_name", w.LPWSTR),
    ]


def reject_non_json_constant(_):
    raise ValueError("Invalid JSON constant")


def validate_blob(blob):
    if not 0 < len(blob) <= MAX_BLOB_SIZE:
        return None
    try:
        session = json.loads(blob.decode("utf-8"), parse_constant=reject_non_json_constant)
    except (ValueError, RecursionError):
        return None
    token = session.get("token") if isinstance(session, dict) else None
    if isinstance(token, dict) and all(
        isinstance(value, str) and value.strip()
        for value in (token.get("access_token"), token.get("refresh_token"))
    ):
        return blob
    return None


def read_agy_session():
    credential_ptr = c.POINTER(Credential)
    try:
        security = c.WinDLL("advapi32")
        read = security.CredReadW
        read.argtypes = (w.LPCWSTR, w.DWORD, w.DWORD, c.POINTER(credential_ptr))
        read.restype = w.BOOL
        free = security.CredFree
        free.argtypes = (c.c_void_p,)
        free.restype = None
        credential = credential_ptr()
        if not read("gemini:antigravity", CRED_TYPE_GENERIC, 0, c.byref(credential)):
            return None
        try:
            record = credential.contents
            if record.blob and 0 < record.blob_size <= MAX_BLOB_SIZE:
                return validate_blob(c.string_at(record.blob, record.blob_size))
        finally:
            free(credential)
    except (OSError, AttributeError, ValueError, c.ArgumentError):
        pass
    return None
