# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Entries for the frozen web server and Linux language workers."""

import _thread
import os
import sys
from threading import Thread

from servidor import launcher, runner_compiled, runner_rust


def stop_with_parent():
    # The desktop holds the pipe open. Closing it requests Uvicorn shutdown
    # even if the desktop was terminated without running its exit handler.
    os.read(sys.stdin.fileno(), 1)
    _thread.interrupt_main()


def main():
    if sys.platform.startswith("linux") and getattr(sys, "frozen", False):
        # External programs should use the system loader paths.
        original = os.environ.get("LD_LIBRARY_PATH_ORIG")
        if original is None:
            os.environ.pop("LD_LIBRARY_PATH", None)
        else:
            os.environ["LD_LIBRARY_PATH"] = original

    if sys.argv[1:] == ["--keyring-selftest"]:
        from servidor.ia.secrets import keyring_selftest

        try:
            location = keyring_selftest()
        except (OSError, RuntimeError):
            raise SystemExit("keyring self-test failed") from None
        print(f"keyring self-test: {location}")
        return 0

    if sys.argv[1:] == ["--keyring-backend"]:
        from servidor.ia.secrets import keyring_diagnostic

        backend, location = keyring_diagnostic()
        print(f"keyring backend: {backend}; storage: {location}")
        return 0

    workers = {"servidor.runner_rust": runner_rust.main, "servidor.runner_compiled": runner_compiled.main}
    if sys.argv[1:2] == ["-m"] and len(sys.argv) >= 3 and sys.argv[2] in workers:
        # In a frozen build sys.executable reruns this entry, even in a scope.
        worker = workers[sys.argv[2]]
        del sys.argv[1:3]
        worker()
        return 0

    if len(sys.argv) > 1 and sys.argv[1] == "--desktop-parent":
        del sys.argv[1]
        Thread(target=stop_with_parent, daemon=True).start()
    return launcher.main()


if __name__ == "__main__":
    raise SystemExit(main())
