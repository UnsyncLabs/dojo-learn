# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Compile and run single-file Rust jobs in a separate Linux process."""

import json
import os
import shutil
import stat
import sys
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from servidor import i18n
from servidor import ejecutor, seccomp

COMPILE_TIME = 20
CASE_TIME = 3
MAX_CASES = 16
MAX_CODE = 40_000
MAX_CASE_INPUT = 8_192

# GNU ld avoids the default LLD thread pool exceeding the compiler limits.
EDITION = "2024"
COMPILE_FLAGS = ("--edition", EDITION, "-O", "--crate-name", "dojo", "--crate-type", "bin",
                 "-C", "linker=/usr/bin/cc", "-C", "link-arg=-fuse-ld=bfd")
HELLO = 'fn main() { println!("dojo-sandbox"); }'
# /usr/libexec holds the GCC linker plugins on Debian and Ubuntu.
TOOLCHAIN_DIRS = ("/usr/bin", "/usr/lib", "/usr/lib64", "/usr/lib32", "/usr/libx32", "/usr/include",
                  "/usr/libexec")
RUNTIME_LIBS = ("ld-linux*.so.*", "libc.so.6", "libgcc_s.so.1", "libm.so.6",
                "libpthread.so.0", "libdl.so.2", "librt.so.1", "libsmartcols.so.1")


class Unavailable(RuntimeError):
    """Rust or a prerequisite is missing."""


class Busy(RuntimeError):
    """Another Rust job holds the lock."""


def toolchain():
    rustc = shutil.which("rustc")
    if not rustc:
        raise Unavailable("falta rustc. Instala Rust y reinicia Dojo.")
    sysroot = Path(toolchain_output([rustc, "--print", "sysroot"]))
    if not sysroot.is_absolute():
        raise Unavailable("rustc devolvió un sysroot inválido")
    sysroot = sysroot.resolve()
    compiler = sysroot / "bin" / "rustc"
    if (sysroot in (Path("/"), Path.home().resolve()) or not compiler.is_file()
            or not (sysroot / "lib" / "rustlib").is_dir()):
        raise Unavailable("no se encontró rustc en el sysroot de Rust")
    # Keep custom toolchains at a fixed sandbox path. Never mount their parent or home.
    if sysroot == Path("/usr") or any(sysroot.is_relative_to(path) for path in TOOLCHAIN_DIRS):
        return [], str(compiler)
    return ["--ro-bind", str(sysroot), "/toolchain"], "/toolchain/bin/rustc"


def toolchain_output(argv):
    result = ejecutor.capture(argv, timeout=5)
    if not result.ok or not result.stdout.strip():
        raise Unavailable("rustc no respondió: " + result.stderr.strip()[:300])
    return result.stdout.strip()


def scope_prefix():
    systemd = shutil.which("systemd-run")
    if systemd:
        prefix = [systemd, "--user", "--scope", "--quiet", "-p", "MemoryMax=1G",
                  "-p", "TasksMax=32", "--"]
        if ejecutor.capture(prefix + ["/usr/bin/true"], timeout=4).ok:
            return prefix
    return []


@lru_cache(maxsize=4)
def runtime_mounts(*extra_libraries):
    mounts = ["--ro-bind", "/usr/bin/prlimit", "/usr/bin/prlimit"]
    directories = [Path(path) for path in ("/lib", "/lib64", "/usr/lib", "/usr/lib64")]
    for directory in directories[:]:
        directories.extend(p for p in directory.glob("*-linux-gnu") if p.is_dir())
    for directory in directories:
        for pattern in (*RUNTIME_LIBS, *extra_libraries):
            for library in sorted(directory.glob(pattern)):
                if library.is_file():
                    mounts += ["--ro-bind", str(library.resolve()), str(library)]
    return mounts


def error_code(result, language="rust"):
    if result.timed_out:
        return f"{language}_timeout"
    if result.truncated:
        return f"{language}_output"
    if result.returncode:
        return f"{language}_exit"
    return None


def case_result(result, language="rust"):
    code = error_code(result, language)
    return {
        "salida": result.stdout, "stderr": result.stderr,
        "error": i18n.message(code, "es", exit_code=result.returncode) if code else "",
        "cortada": result.truncated, "agotado": result.timed_out,
        **({"codigo": code, "returncode": result.returncode} if code else {}),
    }


def run_job(code, cases, in_scope):
    mounts, compiler = toolchain()
    executed = []
    processes = None if in_scope else 32
    with TemporaryDirectory(prefix="dojo-rust-") as directory:
        source = Path(directory) / "source.rs"
        binary = Path(directory) / "program"
        source.write_text(code, encoding="utf-8")
        binary.touch(mode=0o700)
        compilation = ejecutor.capture(
            ejecutor.sandbox(tmp_size=128 * ejecutor.MIB)
            + ejecutor.system_mounts(TOOLCHAIN_DIRS) + mounts
            + ["--ro-bind", str(source), "/source.rs",
               "--bind", str(binary), "/exchange/program"]
            + ejecutor.limits(cpu=10, memory=1024 * ejecutor.MIB,
                              file_size=32 * ejecutor.MIB, files=128, processes=processes)
            + ["/bin/sh", "-c",
               '"$@" /source.rs -o /tmp/program && /usr/bin/cat /tmp/program > /exchange/program',
               "compile", compiler, *COMPILE_FLAGS],
            timeout=COMPILE_TIME,
        )
        if not compilation.ok or not binary.stat().st_size:
            code = error_code(compilation) or "rust_compile"
            detail = i18n.message(code, "es", exit_code=compilation.returncode)
            return {"casos": [], "compilacion": {
                "error": detail, "stderr": compilation.stderr,
                "codigo": code, "returncode": compilation.returncode,
                "cortada": compilation.truncated, "agotado": compilation.timed_out,
            }}
        with seccomp.execution_filter() as filter_fd:
            filter_args = ["--seccomp", str(filter_fd)] if filter_fd is not None else []
            passed_fds = (filter_fd,) if filter_fd is not None else ()
            # systemd-run may close descriptors it did not open. Enter the scope
            # before spawning bwrap with the seccomp descriptor.
            command = (
                ejecutor.sandbox(tmp_size=16 * ejecutor.MIB) + filter_args
                + runtime_mounts() + ["--ro-bind", str(binary), "/program"]
                + ejecutor.limits(cpu=2, memory=512 * ejecutor.MIB,
                                  file_size=ejecutor.MIB, files=64, processes=processes)
                + ["/program"]
            )
            for lines in cases:
                if filter_fd is not None:
                    os.lseek(filter_fd, 0, os.SEEK_SET)
                data = ("\n".join(lines) + "\n").encode() if lines else b""
                executed.append(case_result(ejecutor.capture(command, data=data, timeout=CASE_TIME,
                                                              pass_fds=passed_fds)))
    return {"casos": executed, "compilacion": None, "seccomp": filter_fd is not None}



def run_worker(module, args, lock_name, run):
    """The worker owns the lock and every sandbox for the lifetime of a job."""
    try:
        # Enter the scope before opening the lock or creating the job directory.
        in_scope = sys.argv[1:2] == ["--in-scope"]
        ejecutor.require_isolation()
        import fcntl
        if not in_scope and (scope := scope_prefix()):
            os.execv(scope[0], scope + [sys.executable, "-m", module, "--in-scope", *args])
        request = json.load(sys.stdin)
        lock = Path("/tmp") / f"dojo-{lock_name}-{os.getuid()}.lock"
        fd = os.open(lock, os.O_NOFOLLOW | os.O_CREAT | os.O_RDWR | os.O_NONBLOCK, 0o600)
        with os.fdopen(fd, "rb+") as handle:
            metadata = os.fstat(handle.fileno())
            if not stat.S_ISREG(metadata.st_mode) or metadata.st_uid != os.getuid():
                raise Unavailable("archivo de bloqueo del runner inválido")
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise Busy("El runner está ocupado. Inténtalo de nuevo.") from exc
            result = run(request["code"], request["cases"], in_scope)
            result["cgroup"] = in_scope
    except Busy as exc:
        result = {"busy": str(exc)}
    except (Unavailable, ejecutor.SinAislamiento, OSError) as exc:
        result = {"unavailable": str(exc)}
    json.dump(result, sys.stdout)


def main():
    run_worker("servidor.runner_rust", [], "rust", run_job)


if __name__ == "__main__":
    main()
