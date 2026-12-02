# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Execute a logged-in CLI with a separate workspace and a small environment."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from servidor.ejecutor import system_mounts
from servidor.ia.errors import ErrorIA
from servidor.processes import group_options, kill_group

BINARIES = {"codex_cli": "codex", "antigravity_cli": "agy", "claude_cli": "claude"}

# Authentication stays with the CLI. Keep runtime paths for installed shims
# and the desktop keyring, without passing API keys or arbitrary CLI settings.
ENVIRONMENT = {"HOME", "PATH", "USER", "LOGNAME", "LANG", "LC_ALL",
               "CODEX_HOME", "CLAUDE_CONFIG_DIR"}
DESKTOP_ENVIRONMENT = {"DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "XDG_RUNTIME_DIR",
                       "XDG_CURRENT_DESKTOP", "DBUS_SESSION_BUS_ADDRESS", "SHELL"}
WINDOWS_ENVIRONMENT = {"SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP",
                       "USERPROFILE", "APPDATA", "LOCALAPPDATA", "HOMEDRIVE", "HOMEPATH",
                       "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMDATA", "USERNAME"}
AUTH_PATHS = {
    "codex_cli": (".codex",),
    "claude_cli": (".claude", ".claude.json"),
    "antigravity_cli": (".gemini",),
}


def executable(provider):
    name = BINARIES[provider]
    windows = sys.platform == "win32"
    name += ".exe" if windows else ""
    home = Path.home()
    paths = [home / ".local/bin"]
    if windows:
        local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData/Local")
        paths += [local / "Programs/OpenAI/Codex/bin", local / "agy/bin",
                  local / "Microsoft/WinGet/Links"]
    elif sys.platform == "darwin":
        paths += [Path("/opt/homebrew/bin"), Path("/usr/local/bin")]
    for directory in (None, *paths):
        found = shutil.which(name, path=str(directory) if directory else None)
        if found and Path(found).resolve().name != "mise":
            return str(Path(found).absolute())
    if not windows:
        # A shim by itself may try to download a missing tool. Use an installed binary.
        mise = Path(os.environ.get("MISE_DATA_DIR") or home / ".local/share/mise")
        for version in ("global", "latest"):
            root = mise / "installs" / BINARIES[provider] / version
            for directory in (root / "bin", root):
                if found := shutil.which(name, path=str(directory)):
                    return str(Path(found).absolute())
    return None


def environment(*, desktop=False):
    allowed = ENVIRONMENT | WINDOWS_ENVIRONMENT if sys.platform == "win32" else ENVIRONMENT
    if desktop:
        allowed = allowed | DESKTOP_ENVIRONMENT
    return {name: value for name, value in os.environ.items() if name.upper() in allowed}


def process_options():
    options = group_options()
    if sys.platform == "win32":
        options["creationflags"] |= subprocess.CREATE_NO_WINDOW
    return options


def sandbox_command(provider, binary, flags, env, root, *, offline=False):
    bwrap = shutil.which("bwrap") if sys.platform == "linux" else None
    if not bwrap:
        return [binary, *flags]

    home = Path.home().resolve()
    binary = str(Path(binary).resolve())
    workspace = root / "workspace"
    command = [
        bwrap, "--unshare-user", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
        "--die-with-parent", "--cap-drop", "ALL", "--dev", "/dev", "--proc", "/proc",
        *system_mounts(), "--tmpfs", "/tmp", "--dir", str(home),
        "--bind", str(root), str(root),
        "--chdir", str(workspace),
    ]
    for filename in ("/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/passwd",
                     "/etc/group", "/etc/ld.so.cache",
                     # Whole CA trees: on Arch /etc/ssl/certs links into /etc/ca-certificates.
                     "/etc/ssl", "/etc/ca-certificates", "/etc/pki"):
        command += ["--ro-bind-try", filename, filename]

    # The provider manages its sign-in files. Dojo never parses or copies them.
    if not offline:
        for name in AUTH_PATHS[provider]:
            path = home / name
            if path.exists() and not path.is_symlink():
                command += ["--bind", str(path), str(path)]
    env.update(HOME=str(home), PATH="/usr/bin:/bin", TMPDIR="/tmp")
    env.pop("CLAUDE_CONFIG_DIR", None)
    if not offline:
        env.pop("CODEX_HOME", None)
    return [*command, "--ro-bind", binary, binary, "--", binary, *flags]


def run(provider, build, prompt, timeout_s, *, output_file=None, offline_codex_config=False):
    binary = executable(provider)
    if binary is None:
        raise ErrorIA("sin_proveedor")
    env = environment()
    try:
        with tempfile.TemporaryDirectory(prefix=f"dojo-{BINARIES[provider]}-") as temp:
            root = Path(temp).resolve()
            workspace = root / "workspace"
            workspace.mkdir()
            if offline_codex_config:
                config_dir = root / "codex"
                config_dir.mkdir()
                env["CODEX_HOME"] = str(config_dir)
            flags, stdin = build(root, prompt)
            command = sandbox_command(provider, binary, flags, env, root, offline=offline_codex_config)
            with subprocess.Popen(command, cwd=workspace, env=env,
                                  stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  text=True, encoding="utf-8", **process_options()) as process:
                try:
                    stdout, _ = process.communicate(stdin, timeout=timeout_s)
                except subprocess.TimeoutExpired:
                    kill_group(process)
                    process.wait()
                    raise ErrorIA("tiempo") from None
                if process.returncode:
                    raise ErrorIA("proveedor")
                if output_file is None:
                    return stdout
                try:
                    return (root / output_file).read_text(encoding="utf-8")
                except FileNotFoundError:
                    raise ErrorIA("respuesta_invalida") from None
    except FileNotFoundError:
        raise ErrorIA("sin_proveedor") from None
    except OSError:
        raise ErrorIA("proveedor") from None
    except UnicodeError:
        raise ErrorIA("respuesta_invalida") from None


def envelope(stdout):
    result = json.loads(stdout)
    if not isinstance(result, dict):
        raise ErrorIA("respuesta_invalida")
    return result
