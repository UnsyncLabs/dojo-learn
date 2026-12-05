# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Execute a logged-in CLI with a separate workspace and a small environment."""

from contextlib import ExitStack
from functools import lru_cache
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
import tempfile

from servidor.ejecutor import capture, system_mounts
from servidor.ia.errors import ErrorIA
from servidor.ia.llavero_windows import read_agy_session
from servidor.processes import group_options, kill_group

BINARIES = {"codex_cli": "codex", "antigravity_cli": "agy", "claude_cli": "claude"}

# Authentication stays with the CLI. Keep runtime paths for installed shims
# and the desktop keyring, without passing API keys or arbitrary CLI settings.
ENVIRONMENT = {"HOME", "PATH", "USER", "LOGNAME", "LANG", "LC_ALL",
               "CODEX_HOME", "CLAUDE_CONFIG_DIR"}
DESKTOP_ENVIRONMENT = {"DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "XDG_RUNTIME_DIR",
                       "XDG_CURRENT_DESKTOP", "DBUS_SESSION_BUS_ADDRESS", "SHELL"}
WINDOWS_ENVIRONMENT = {"OS", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP",
                       "USERPROFILE", "APPDATA", "LOCALAPPDATA", "HOMEDRIVE", "HOMEPATH",
                       "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMDATA", "USERNAME",
                       # Installers pick the x64 or ARM64 build from this.
                       "PROCESSOR_ARCHITECTURE"}
ISOLATED_CLIS = {"codex_cli", "antigravity_cli"}
CODEX_FILE_AUTH = 'cli_auth_credentials_store="file"'


def sandbox_base(bwrap):
    return [
        bwrap, "--unshare-user", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
        "--die-with-parent", "--cap-drop", "ALL", "--dev", "/dev", "--proc", "/proc",
        *system_mounts(), "--tmpfs", "/tmp",
    ]


@lru_cache(maxsize=8)
def bwrap_works(bwrap):
    try:
        return capture([*sandbox_base(bwrap), "--new-session", "--", "/usr/bin/true"], timeout=3).ok
    except OSError:
        return False


def appcontainer_works():
    try:
        from servidor.ia import appcontainer
    except (ImportError, AttributeError, OSError):
        return False
    return appcontainer.works()


def unavailable_reason(provider):
    if provider not in ISOLATED_CLIS:
        return None
    if sys.platform == "win32":
        return None if appcontainer_works() else "ai_cli_needs_appcontainer"
    if sys.platform != "linux":
        return "ai_cli_macos_pending"
    bwrap = shutil.which("bwrap")
    if not bwrap or not bwrap_works(bwrap):
        return "ai_cli_needs_bwrap"
    return None


def agy_token_file():
    # The sandbox mounts only this file when Antigravity uses file storage.
    if sys.platform == "win32":
        return windows_session_file(".gemini", "antigravity-cli", "antigravity-oauth-token")
    folder = Path.home().resolve() / ".gemini" / "antigravity-cli"
    token = folder / "antigravity-oauth-token"
    if not folder.is_symlink() and not token.is_symlink() and token.is_file():
        return token
    return None


def agy_signed_in():
    return agy_token_file() is not None or (
        sys.platform == "win32" and read_agy_session() is not None
    )


def codex_auth_file():
    if sys.platform == "win32":
        return windows_session_file(".codex", "auth.json")
    config = Path.home().resolve() / ".codex"
    auth = config / "auth.json"
    if not config.is_symlink() and not auth.is_symlink() and auth.is_file():
        return auth
    return None


def windows_session_file(*parts):
    path = Path.home()
    try:
        for part in parts:
            path /= part
            metadata = path.lstat()
            if metadata.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                return None
        if stat.S_ISREG(metadata.st_mode):
            return path
    except OSError:
        pass
    return None


def native(path):
    # The Linux sandbox mounts only this one file, so a wrapper script (an npm
    # launcher or a mise/asdf wrapper) cannot reach the tool it starts.
    try:
        with open(path, "rb") as file:
            return file.read(4) == b"\x7fELF"
    except OSError:
        return False


def npm_codex_binary(launcher):
    package = launcher.parent.parent
    if (launcher.name != "codex.js" or launcher.parent.name != "bin"
            or package.parts[-3:] != ("node_modules", "@openai", "codex")):
        return None
    platform_paths = {
        "x86_64": ("x64", "x86_64-unknown-linux-musl"),
        "aarch64": ("arm64", "aarch64-unknown-linux-musl"),
    }
    machine = platform.machine()
    if machine not in platform_paths:
        return None
    arch, target = platform_paths[machine]
    dependency = "@openai/codex-linux-" + arch
    # npm can install the platform dependency inside the package or hoist it.
    for root in (package / "node_modules" / dependency,
                 package.parent.parent / dependency, package):
        vendor = root / "vendor" / target
        for binary in (vendor / "bin/codex", vendor / "codex/codex"):
            if binary.is_file() and os.access(binary, os.X_OK) and native(binary):
                return str(binary)
    return None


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
        if not found:
            continue
        resolved = Path(found).resolve()
        if resolved.name == "mise":
            continue
        if provider not in ISOLATED_CLIS or sys.platform != "linux" or native(found):
            return str(Path(found).absolute())
        if provider == "codex_cli" and (binary := npm_codex_binary(resolved)):
            return binary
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


def sandbox_command(provider, binary, flags, env, root):
    if reason := unavailable_reason(provider):
        raise ErrorIA(reason)
    bwrap = shutil.which("bwrap") if sys.platform == "linux" else None
    if not bwrap:
        if provider in ISOLATED_CLIS:
            raise ErrorIA("ai_cli_needs_bwrap")
        return [binary, *flags]

    binary = str(Path(binary).resolve())
    workspace = root / "workspace"
    command = [
        *sandbox_base(bwrap),
        "--bind", str(root), str(root),
        "--chdir", str(workspace),
    ]
    for filename in ("/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/passwd",
                     "/etc/group", "/etc/ld.so.cache",
                     # Whole CA trees: on Arch /etc/ssl/certs links into /etc/ca-certificates.
                     "/etc/ssl", "/etc/ca-certificates", "/etc/pki"):
        command += ["--ro-bind-try", filename, filename]

    if provider == "codex_cli":
        auth = codex_auth_file()
        if auth is None:
            raise ErrorIA("ai_codex_sign_in")
        home = root / "home"
        config = workspace / ".codex"
        home.mkdir()
        config.mkdir()
        env["CODEX_HOME"] = str(config)
        command += ["--new-session", "--ro-bind", str(auth), str(config / "auth.json")]
    elif provider == "antigravity_cli":
        token = agy_token_file()
        if token is None:
            raise ErrorIA("ai_antigravity_sign_in")
        home = root / "home"
        session = home / ".gemini" / "antigravity-cli"
        session.mkdir(parents=True)
        command += ["--new-session", "--ro-bind", str(token), str(session / token.name)]
    else:
        home = Path.home().resolve()
        command += ["--dir", str(home)]
        for name in (".claude", ".claude.json"):
            path = home / name
            if path.exists() and not path.is_symlink():
                command += ["--bind", str(path), str(path)]
        env.pop("CODEX_HOME", None)
    env.update(HOME=str(home), PATH="/usr/bin:/bin", TMPDIR="/tmp")
    env.pop("CLAUDE_CONFIG_DIR", None)
    return [*command, "--ro-bind", binary, binary, "--", binary, *flags]


def codex_answer(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ErrorIA("respuesta_invalida")
        with os.fdopen(fd, encoding="utf-8", closefd=False) as answer:
            return answer.read()
    finally:
        os.close(fd)


def run_windows(provider, binary, build, prompt, timeout_s, output_file):
    from servidor.ia import appcontainer

    with ExitStack() as stack:
        if provider == "codex_cli":
            source = codex_auth_file()
            if source is None:
                raise ErrorIA("ai_codex_sign_in")
        else:
            source = agy_token_file()
            if source is None:
                blob = read_agy_session()
                if blob is None:
                    raise ErrorIA("ai_antigravity_sign_in")
                session_dir = Path(stack.enter_context(
                    tempfile.TemporaryDirectory(prefix="dojo-cli-session-")
                )).resolve()
                appcontainer.permissions(session_dir, appcontainer.owner_sid(session_dir))
                source = session_dir / "antigravity-oauth-token"
                source.write_bytes(blob)
        root = Path(stack.enter_context(
            tempfile.TemporaryDirectory(prefix=f"dojo-{BINARIES[provider]}-")
        )).resolve()
        (root / "workspace").mkdir()
        flags, stdin = build(root, prompt)
        return appcontainer.run(provider, root, Path(binary), flags, stdin, timeout_s, source,
                                output_file=output_file)


def run(provider, build, prompt, timeout_s, *, output_file=None):
    if reason := unavailable_reason(provider):
        raise ErrorIA(reason)
    binary = executable(provider)
    if binary is None:
        raise ErrorIA("sin_proveedor")
    try:
        if sys.platform == "win32" and provider in ISOLATED_CLIS:
            return run_windows(provider, binary, build, prompt, timeout_s, output_file)
        env = environment()
        directory = "/tmp" if provider == "codex_cli" and sys.platform == "linux" else None
        with tempfile.TemporaryDirectory(prefix=f"dojo-{BINARIES[provider]}-", dir=directory) as temp:
            root = Path(temp).resolve()
            workspace = root / "workspace"
            workspace.mkdir()
            flags, stdin = build(root, prompt)
            command = sandbox_command(provider, binary, flags, env, root)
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
                    return codex_answer(root / output_file)
                except OSError:
                    raise ErrorIA("respuesta_invalida") from None
    except TimeoutError:
        raise ErrorIA("tiempo") from None
    except FileNotFoundError:
        raise ErrorIA("sin_proveedor") from None
    except (OSError, subprocess.CalledProcessError):
        raise ErrorIA("proveedor") from None
    except UnicodeError:
        raise ErrorIA("respuesta_invalida") from None


def envelope(stdout):
    result = json.loads(stdout)
    if not isinstance(result, dict):
        raise ErrorIA("respuesta_invalida")
    return result
