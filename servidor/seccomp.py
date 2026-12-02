# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Build the optional execution filter as classic BPF for bubblewrap."""

import ctypes
import errno
import os
from contextlib import contextmanager

from servidor.ejecutor import SinAislamiento

ALLOW = 0x7FFF0000
ERRNO = 0x00050000


def libseccomp():
    try:
        library = ctypes.CDLL("libseccomp.so.2")
    except OSError:
        return None
    library.seccomp_init.argtypes = [ctypes.c_uint32]
    library.seccomp_init.restype = ctypes.c_void_p
    library.seccomp_release.argtypes = [ctypes.c_void_p]
    library.seccomp_release.restype = None
    library.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    library.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    library.seccomp_export_bpf.argtypes = [ctypes.c_void_p, ctypes.c_int]
    return library


@contextmanager
def execution_filter():
    library = libseccomp()
    if library is None:
        yield None
        return
    context = library.seccomp_init(ALLOW)
    if not context:
        raise SinAislamiento("libseccomp no pudo crear el filtro de Rust")
    try:
        for name in (b"socket", b"ptrace", b"mount", b"unshare", b"clone3", b"keyctl"):
            syscall = library.seccomp_syscall_resolve_name(name)
            if syscall == -1:
                continue
            # ENOSYS lets libc fall back to clone for ordinary threads.
            error = errno.ENOSYS if name == b"clone3" else errno.EPERM
            if library.seccomp_rule_add(context, ERRNO | error, syscall, 0):
                raise SinAislamiento("libseccomp no pudo añadir la regla " + name.decode())
        fd = os.memfd_create("dojo-seccomp")
        try:
            if library.seccomp_export_bpf(context, fd):
                raise SinAislamiento("libseccomp no pudo exportar el filtro de Rust")
            yield fd
        finally:
            os.close(fd)
    finally:
        library.seccomp_release(context)
