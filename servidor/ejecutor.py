# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
"""Run untrusted code and PDF utilities inside bubblewrap."""

import json
import os
import selectors
import shutil
import subprocess
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from time import monotonic

from servidor.processes import group_options, kill_group

PYTHON_COMPILE_FAILURE = 65
PYTHON_COMPILE_MARKER = "Python compilation failed: "
TIMEOUT_S = 10
MIB = 1024 * 1024
OUTPUT_LIMIT = 64 * 1024

PYTHON_WRAPPER = """
import builtins, json, sys
payload = json.load(sys.stdin)
lines = iter(payload["input"])
def _input(prompt=""):
    try:
        return next(lines)
    except StopIteration:
        raise EOFError("input() pidió más líneas de las que trae el caso") from None
builtins.input = _input
try:
    program = compile(payload["code"], "<solucion>", "exec")
except (SyntaxError, ValueError, OverflowError) as exc:
    print(payload["compile_marker"] + str(exc), file=sys.stderr)
    sys.exit(payload["compile_failure"])
exec(program, {"__name__": "__main__"})
"""


class SinAislamiento(RuntimeError):
    """The sandbox is unavailable."""


@dataclass(frozen=True)
class Result:
    stdout: str
    stderr: str
    returncode: int
    truncated: bool
    timed_out: bool

    @property
    def ok(self):
        return self.returncode == 0 and not self.truncated and not self.timed_out


def capture(argv, *, data=b"", timeout, output_limit=OUTPUT_LIMIT, cwd=None, pass_fds=()):
    """Drain all three pipes concurrently and kill the job group on limit or error."""
    # Windows selectors cannot monitor anonymous subprocess pipes. This helper
    # serves the POSIX sandbox; provider CLIs use communicate() separately.
    if sys.platform == "win32":
        raise SinAislamiento("subprocess pipe capture requires POSIX")
    deadline = monotonic() + timeout
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    total = 0
    truncated = timed_out = False
    pending = memoryview(data)
    with subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, cwd=cwd, pass_fds=pass_fds, **group_options()) as proc:
        try:
            with selectors.DefaultSelector() as selector:
                for name in buffers:
                    pipe = getattr(proc, name)
                    os.set_blocking(pipe.fileno(), False)
                    selector.register(pipe, selectors.EVENT_READ, name)
                if pending:
                    os.set_blocking(proc.stdin.fileno(), False)
                    selector.register(proc.stdin, selectors.EVENT_WRITE, "stdin")
                else:
                    proc.stdin.close()

                while selector.get_map():
                    remaining = deadline - monotonic()
                    if remaining <= 0:
                        raise subprocess.TimeoutExpired(argv, timeout)
                    for key, _ in selector.select(remaining):
                        pipe, name = key.fileobj, key.data
                        if name == "stdin":
                            try:
                                pending = pending[os.write(pipe.fileno(), pending[:4096]):]
                            except BlockingIOError:
                                continue
                            except BrokenPipeError:
                                pending = pending[len(pending):]
                            if not pending:
                                selector.unregister(pipe)
                                pipe.close()
                            continue
                        room = output_limit - total
                        try:
                            chunk = os.read(pipe.fileno(), min(8192, room + 1))
                        except BlockingIOError:
                            continue
                        if not chunk:
                            selector.unregister(pipe)
                            pipe.close()
                            continue
                        buffers[name].extend(chunk[:room])
                        total += min(len(chunk), room)
                        if len(chunk) > room:
                            truncated = True
                            break
                    if truncated:
                        break
            if not truncated:
                proc.wait(timeout=max(0, deadline - monotonic()))
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            # Even when the leader already exited, its children can retain the pipes.
            if proc.returncode is None:
                kill_group(proc)
                proc.wait()
    stdout, stderr = (b.decode("utf-8", errors="replace") for b in buffers.values())
    return Result(stdout, stderr, proc.returncode, truncated, timed_out)


@lru_cache(maxsize=8)
def _bwrap_options(bwrap):
    try:
        result = capture([bwrap, "--help"], timeout=3)
    except OSError as exc:
        raise SinAislamiento("no se pudo iniciar bubblewrap") from exc
    if not result.ok or "--size BYTES" not in result.stdout:
        raise SinAislamiento("actualiza bubblewrap: falta tmpfs con límite (--size)")
    return ["--disable-userns"] if "--disable-userns" in result.stdout else []


def sandbox(*, tmp_size=64 * MIB):
    if sys.platform != "linux":
        raise SinAislamiento("bubblewrap requiere Linux")
    bwrap = shutil.which("bwrap")
    if not bwrap:
        raise SinAislamiento("instala bubblewrap para ejecutar código aislado")
    return [
        bwrap, "--unshare-all", "--unshare-user", "--die-with-parent", "--new-session", "--clearenv",
        "--cap-drop", "ALL", *_bwrap_options(bwrap),
        "--dev", "/dev", "--proc", "/proc",
        "--size", str(tmp_size), "--tmpfs", "/tmp", "--chmod", "1777", "/tmp", "--chdir", "/tmp",
        "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "TMPDIR", "/tmp",
    ]


def system_mounts(usr=("/usr",)):
    mounts = []
    for name in usr:
        if Path(name).is_dir():
            mounts += ["--ro-bind", name, name]
    for name in ("/bin", "/lib", "/lib64", "/lib32", "/libx32"):
        path = Path(name)
        if path.is_symlink():
            mounts += ["--symlink", os.readlink(path), name]
        elif path.is_dir():
            mounts += ["--ro-bind", name, name]
    # Debian and Ubuntu point /usr/bin/cc and friends at /etc/alternatives.
    if Path("/etc/alternatives").is_dir():
        mounts += ["--ro-bind", "/etc/alternatives", "/etc/alternatives"]
    return mounts


@lru_cache(maxsize=8)
def _probe(bwrap, prlimit):
    if not bwrap or not prlimit:
        return "instala bubblewrap y prlimit (util-linux)"
    try:
        result = capture(sandbox() + system_mounts() + ["/usr/bin/true"], timeout=5)
    except (OSError, SinAislamiento) as exc:
        return str(exc)
    if not result.ok:
        return result.stderr.strip() or "bubblewrap no pudo montar un sandbox"
    return ""


def isolation_error():
    if sys.platform != "linux":
        return "bubblewrap requiere Linux"
    return _probe(shutil.which("bwrap"), shutil.which("prlimit"))


def pdf_error(*tools):
    if isolation_error():
        return "pdf_no_sandbox"
    if any(not shutil.which(tool, path="/usr/bin:/bin") for tool in tools):
        return "pdf_missing_tools"
    return None


def hay_aislamiento() -> bool:
    return not isolation_error()


def require_isolation():
    error = isolation_error()
    if error:
        raise SinAislamiento(error)


def limits(*, cpu=None, memory, file_size=None, files=None, processes=None):
    return ["/usr/bin/prlimit", *_limit_args(cpu, memory, file_size, files, processes), "--"]


def _limit_args(cpu, memory, file_size, files, processes):
    values = {"cpu": cpu, "as": memory, "fsize": file_size, "nofile": files,
              "nproc": processes, "core": 0}
    return [f"--{name}={value}:{value}" for name, value in values.items() if value is not None]


def ejecutar(codigo: str, entrada: list[str]) -> Result:
    require_isolation()
    command = (
        sandbox() + system_mounts()
        + limits(cpu=TIMEOUT_S + 1, memory=512 * MIB, file_size=10 * MIB)
        + ["/usr/bin/python3", "-I", "-c", PYTHON_WRAPPER]
    )
    data = json.dumps({
        "code": codigo, "input": entrada, "compile_failure": PYTHON_COMPILE_FAILURE,
        "compile_marker": PYTHON_COMPILE_MARKER,
    }).encode()
    return capture(command, data=data, timeout=TIMEOUT_S)


def comando_aislado(argv: list[str], lectura: list[Path] = (), timeout_s: int = 120,
                    memoria_bytes: int = 1024 * 1024 * 1024) -> str:
    """Return text extracted by a sandboxed PDF utility."""
    require_isolation()
    mounts = []
    for index, path in enumerate(lectura):
        # Avoid overlaying system directories when the user's PDF lives there.
        target = f"/tmp/input-{index}"
        mounts += ["--ro-bind", str(path), target]
        argv = [target if arg == str(path) else arg for arg in argv]
    command = sandbox() + system_mounts() + mounts + limits(memory=memoria_bytes) + argv
    # Book excerpts and outlines can legitimately exceed the code output budget.
    result = capture(command, timeout=timeout_s, output_limit=16 * MIB)
    if result.timed_out:
        raise subprocess.TimeoutExpired(argv, timeout_s)
    if not result.ok:
        detail = "salida demasiado larga" if result.truncated else result.stderr[:300]
        raise RuntimeError(f"{argv[0]} falló: {detail}")
    return result.stdout
