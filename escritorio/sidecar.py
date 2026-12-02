# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Entries for the frozen web server and its existing Linux Rust worker."""

import _thread
import os
import sys
from threading import Thread

from servidor import launcher, runner_rust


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

    if sys.argv[1:3] == ["-m", "servidor.runner_rust"]:
        # In a frozen build sys.executable reruns this entry, even in a scope.
        del sys.argv[1:3]
        runner_rust.main()
        return 0

    if len(sys.argv) > 1 and sys.argv[1] == "--desktop-parent":
        del sys.argv[1]
        Thread(target=stop_with_parent, daemon=True).start()
    return launcher.main()


if __name__ == "__main__":
    raise SystemExit(main())
