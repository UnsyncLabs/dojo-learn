# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Per-user launchers for the installed sidecar."""

import os
import shlex
import shutil
import stat
import sys
from dataclasses import dataclass
from pathlib import Path
from threading import Lock

WINDOWS_MARKER = b"@rem Dojo Learn terminal launcher\r\n"
COMMAND_LOCK = Lock()


def windows_user_path():
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            value, kind = winreg.QueryValueEx(key, "Path")
        if kind == winreg.REG_EXPAND_SZ:
            return winreg.ExpandEnvironmentStrings(value)
        return value if kind == winreg.REG_SZ else ""
    except OSError:
        return ""


class CommandConflict(Exception):
    """A launcher already exists at the target path."""


@dataclass(frozen=True)
class TerminalCommand:
    executable: Path
    path: Path | None
    batch: bytes | None = None

    @classmethod
    def windows(cls, executable, local_appdata, encoding="oem"):
        relative = executable.relative_to(local_appdata) if executable.is_relative_to(local_appdata) else None
        target = str(relative if relative is not None else executable).replace("%", "%%")
        if relative is not None:
            target = "%LOCALAPPDATA%\\" + target
        batch = WINDOWS_MARKER + (f'@setlocal DisableDelayedExpansion\r\n@"{target}" %*\r\n'
                                  '@exit /b %errorlevel%\r\n').encode(encoding)
        return cls(executable, local_appdata / "Microsoft" / "WindowsApps" / "dojo.cmd", batch)

    @property
    def owned(self):
        if self.path is None:
            return False
        try:
            mode = self.path.lstat().st_mode
            if self.batch is None:
                return stat.S_ISLNK(mode) and self.path.readlink() == self.executable
            if not stat.S_ISREG(mode):
                return False
            with self.path.open("rb") as stream:
                return stream.read(len(WINDOWS_MARKER)) == WINDOWS_MARKER
        except FileNotFoundError:
            return False

    def resolves(self):
        session_path = os.environ.get("PATH", "")
        resolved = shutil.which("dojo", path=session_path)
        if resolved is None and sys.platform == "win32" and (user_path := windows_user_path()):
            resolved = shutil.which("dojo", path=os.pathsep.join((session_path, user_path)))
        return resolved is not None and (
            os.path.normcase(os.path.abspath(resolved)) == os.path.normcase(os.path.abspath(self.path))
        )

    def status(self):
        installed = self.owned
        command = ""
        if self.path is None:
            command = shlex.quote(str(self.executable))
        elif installed and self.batch is not None and not self.resolves():
            command = str(self.path)
        return {"instalable": self.path is not None, "instalado": installed, "comando": command}

    def refresh(self):
        """Point a Windows launcher written by an older Dojo at this executable.

        Updates can move the executable (0.5.2 moved it into a folder), which
        would leave the launcher running a stale copy or nothing at all.
        """
        if self.batch is None or not self.owned or self.path.read_bytes() == self.batch:
            return False
        staged = self.path.with_name(self.path.name + ".new")
        staged.write_bytes(self.batch)
        os.replace(staged, self.path)
        return True

    def install(self):
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            if self.batch is None:
                self.path.symlink_to(self.executable)
            else:
                with self.path.open("xb") as stream:
                    stream.write(self.batch)
        except FileExistsError:
            if not self.owned:
                raise CommandConflict from None
            if self.batch is not None and self.path.read_bytes() != self.batch:
                raise CommandConflict from None

    def remove(self):
        if self.path is not None:
            if self.owned:
                self.path.unlink(missing_ok=True)
            elif self.path.exists() or self.path.is_symlink():
                raise CommandConflict


def installed_command():
    if not getattr(sys, "frozen", False) or os.environ.get("DOJO_DESKTOP") != "1":
        return None
    executable = Path(sys.executable)
    if sys.platform == "win32" and (local := os.environ.get("LOCALAPPDATA")):
        return TerminalCommand.windows(executable, Path(local))
    if sys.platform == "darwin":
        folder = Path.home() / ".local" / "bin"
        path = folder / "dojo" if str(folder) in os.get_exec_path() else None
        return TerminalCommand(executable, path)
    return None
