# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Compile C++ and Java in isolated Linux workers."""

import os
import re
import shutil
import sys
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory

from servidor import ejecutor, i18n, runner_rust, seccomp

HELLO = {
    "cpp": '#include <iostream>\nint main() { std::cout << "dojo-sandbox\\n"; }',
    "java": ('public class Main { public static void main(String[] args) { '
             'System.out.println("dojo-sandbox"); } }'),
}
NAMES = {"cpp": "C++", "java": "Java"}
SYSTEM_PATH = "/usr/bin:/bin"
# The JVM reserves virtual address space for the heap, class metadata and JIT.
# Cap those reservations explicitly and keep the Rust worker's 1 GiB cgroup.
JVM_MEMORY = 2048 * ejecutor.MIB
JVM_FLAGS = (
    "-Xmx256m", "-Xss512k", "-Xshare:auto", "-XX:+UseSerialGC",
    "-XX:ActiveProcessorCount=2", "-XX:CompressedClassSpaceSize=64m",
    "-XX:MaxMetaspaceSize=128m", "-XX:ReservedCodeCacheSize=64m",
    "-XX:MaxDirectMemorySize=64m",
    "-Dfile.encoding=UTF-8", "-Dstdout.encoding=UTF-8", "-Dstderr.encoding=UTF-8", "-Duser.language=en", "-Duser.country=US",
)


def cpp_compiler():
    # The driver and its linker must live in the mounted system toolchain.
    return shutil.which("g++", path=SYSTEM_PATH) or shutil.which("clang++", path=SYSTEM_PATH)


def jdk_candidates():
    if java_home := os.environ.get("JAVA_HOME"):
        yield Path(java_home).expanduser()
    if javac := shutil.which("javac"):
        yield Path(javac).resolve().parent.parent
    home = Path.home()
    data = Path(os.environ.get("MISE_DATA_DIR") or
                Path(os.environ.get("XDG_DATA_HOME") or home / ".local/share") / "mise")
    sdkman = Path(os.environ.get("SDKMAN_DIR") or home / ".sdkman")
    for directory, pattern in (
        (data / "installs/java", "*"),
        (sdkman / "candidates/java", "*"),
        (Path("/usr/lib/jvm"), "*"),
        (Path("/opt"), "temurin*"),
        (Path("/opt"), "jdk*"),
    ):
        yield from sorted(directory.glob(pattern), reverse=True)


def jdk():
    seen = set()
    for candidate in jdk_candidates():
        try:
            root = candidate.resolve()
        except (OSError, RuntimeError):
            continue
        if root in seen or root in (Path("/"), Path("/usr"), Path.home().resolve()):
            continue
        seen.add(root)
        if not all(os.access(root / "bin" / tool, os.X_OK) and (root / "bin" / tool).is_file()
                   for tool in ("java", "javac")) or not (root / "lib/modules").is_file():
            continue
        try:
            result = ejecutor.capture([str(root / "bin/javac"), "-version"], timeout=5)
        except OSError:
            continue
        version = (result.stdout or result.stderr).strip()
        match = re.match(r"javac (\d+)\b", version)
        if result.ok and match and int(match[1]) >= 17:
            return root, version, match[1]
    return None


def cpp_commands(source, artifact, processes):
    compiler = cpp_compiler()
    if not compiler:
        raise runner_rust.Unavailable("g++ or clang++ is required")
    artifact.touch(mode=0o700)
    compile_command = (
        ejecutor.system_mounts(runner_rust.TOOLCHAIN_DIRS)
        + ["--ro-bind", str(source), "/source.cpp",
           "--bind", str(artifact), "/exchange/program"]
        + ejecutor.limits(cpu=10, memory=1024 * ejecutor.MIB,
                          file_size=32 * ejecutor.MIB, files=128, processes=processes)
        + ["/bin/sh", "-c",
           '"$@" /source.cpp -o /tmp/program && /usr/bin/cat /tmp/program > /exchange/program',
           "compile", compiler, "-std=c++17", "-O1"]
    )
    run_command = (
        runner_rust.runtime_mounts("libstdc++.so.6", "libc++.so.1", "libc++abi.so.1", "libunwind.so.1")
        + ["--ro-bind", str(artifact), "/program"]
        + ejecutor.limits(cpu=2, memory=512 * ejecutor.MIB,
                          file_size=ejecutor.MIB, files=64, processes=processes)
        + ["/program"]
    )
    return compile_command, run_command


def java_commands(source, classes, processes):
    found = jdk()
    if not found:
        raise runner_rust.Unavailable("JDK 17 or newer is required")
    root, _, major = found
    classes.mkdir()
    libraries = runner_rust.runtime_mounts("libz.so.1", "libstdc++.so.6")
    # System JDKs can link their security configuration into /etc.
    config = [f"/etc/java-{major}-openjdk", "/etc/crypto-policies/back-ends/java.config"]
    for path in config:
        if Path(path).exists():
            libraries = libraries + ["--ro-bind", path, path]
    compile_command = (
        libraries + ["--ro-bind", str(root), "/jdk", "--ro-bind", str(source), "/Main.java",
                     "--bind", str(classes), "/classes"]
        + ejecutor.limits(cpu=10, memory=JVM_MEMORY,
                          file_size=32 * ejecutor.MIB, files=128, processes=processes)
        + ["/jdk/bin/javac", *("-J" + flag for flag in JVM_FLAGS),
           "-encoding", "UTF-8", "-proc:none", "-classpath", "/classes", "-d", "/classes", "/Main.java"]
    )
    runtime_mounts = []
    for entry in ("bin/java", "lib", "conf"):
        runtime_mounts += ["--ro-bind", str(root / entry), f"/jdk/{entry}"]
    run_command = (
        libraries + runtime_mounts + ["--ro-bind", str(classes), "/classes"]
        + ejecutor.limits(cpu=2, memory=JVM_MEMORY,
                          file_size=ejecutor.MIB, files=64, processes=processes)
        + ["/jdk/bin/java", *JVM_FLAGS, "-cp", "/classes", "Main"]
    )
    return compile_command, run_command


def run_job(language, code, cases, in_scope):
    with TemporaryDirectory(prefix=f"dojo-{language}-") as directory:
        root = Path(directory)
        source = root / ("Main.java" if language == "java" else "source.cpp")
        source.write_text(code, encoding="utf-8")
        commands = java_commands if language == "java" else cpp_commands
        compile_command, run_command = commands(source, root / "artifact", None if in_scope else 32)
        compilation = ejecutor.capture(
            ejecutor.sandbox(tmp_size=128 * ejecutor.MIB) + compile_command,
            timeout=runner_rust.COMPILE_TIME,
        )
        if not compilation.ok:
            error = runner_rust.error_code(compilation, "compiled")
            if error == "compiled_exit":
                wrong_name = language == "java" and re.search(
                    r"^/Main\.java:\d+: error: .+ is public, should be declared in a file named .+\.java$",
                    compilation.stderr, re.MULTILINE)
                error = "java_class_name" if wrong_name else "compiled_compile"
            outcome = runner_rust.case_result(compilation, "compiled")
            outcome.update(codigo=error, error=i18n.message(error, "es"))
            return {"casos": [], "compilacion": outcome}

        executed = []
        with seccomp.execution_filter() as filter_fd:
            filter_args = ["--seccomp", str(filter_fd)] if filter_fd is not None else []
            passed_fds = (filter_fd,) if filter_fd is not None else ()
            command = ejecutor.sandbox(tmp_size=16 * ejecutor.MIB) + filter_args + run_command
            for lines in cases:
                if filter_fd is not None:
                    os.lseek(filter_fd, 0, os.SEEK_SET)
                data = ("\n".join(lines) + "\n").encode() if lines else b""
                result = ejecutor.capture(command, data=data, timeout=runner_rust.CASE_TIME,
                                          pass_fds=passed_fds)
                executed.append(runner_rust.case_result(result, "compiled"))
    return {"casos": executed, "compilacion": None, "seccomp": filter_fd is not None}


def main():
    language = sys.argv[-1]
    if language not in NAMES:
        raise SystemExit("Expected cpp or java")
    runner_rust.run_worker("servidor.runner_compiled", [language], language, partial(run_job, language))


if __name__ == "__main__":
    main()
