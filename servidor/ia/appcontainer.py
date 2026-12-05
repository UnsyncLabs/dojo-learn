# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Windows-only process launch with a per-request AppContainer and Job Object."""

from contextlib import ExitStack, contextmanager
import ctypes as c
from ctypes import wintypes as w
from functools import lru_cache
import msvcrt
import os
from pathlib import Path
import subprocess
import tempfile
from time import monotonic, sleep
from uuid import uuid4

from servidor.ia.errors import ErrorIA

kernel = c.WinDLL("kernel32", use_last_error=True)
security = c.WinDLL("advapi32", use_last_error=True)
profile = c.WinDLL("userenv", use_last_error=True)
P = c.c_void_p
D = w.DWORD
SIZE = c.c_size_t
MAX_OUTPUT = 1024 * 1024
SESSION_PATHS = {
    "codex_cli": Path("home/.codex/auth.json"),
    "antigravity_cli": Path("home/.gemini/antigravity-cli/antigravity-oauth-token"),
}


class SidAndAttributes(c.Structure):
    _fields_ = [("sid", P), ("attributes", D)]


class SecurityCapabilities(c.Structure):
    _fields_ = [("sid", P), ("capabilities", c.POINTER(SidAndAttributes)),
                ("count", D), ("reserved", D)]


class StartupInfo(c.Structure):
    _fields_ = [("size", D), ("reserved", w.LPWSTR), ("desktop", w.LPWSTR),
                ("title", w.LPWSTR), ("x", D), ("y", D), ("width", D), ("height", D),
                ("columns", D), ("rows", D), ("fill", D), ("flags", D),
                ("show", w.WORD), ("reserved_size", w.WORD), ("reserved_data", P),
                ("stdin", P), ("stdout", P), ("stderr", P)]


class StartupInfoEx(c.Structure):
    _fields_ = [("startup", StartupInfo), ("attributes", P)]


class ProcessInfo(c.Structure):
    _fields_ = [("process", P), ("thread", P), ("pid", D), ("tid", D)]


class BasicJobLimits(c.Structure):
    _fields_ = [("process_time", c.c_int64), ("job_time", c.c_int64), ("flags", D),
                ("min_working_set", SIZE), ("max_working_set", SIZE), ("active_limit", D),
                ("affinity", SIZE), ("priority", D), ("scheduling", D)]


class JobLimits(c.Structure):
    _fields_ = [("basic", BasicJobLimits), ("io", c.c_uint64 * 6),
                ("process_memory", SIZE), ("job_memory", SIZE),
                ("peak_process_memory", SIZE), ("peak_job_memory", SIZE)]


class JobAccounting(c.Structure):
    _fields_ = [("times", c.c_int64 * 4), ("faults", D), ("total", D),
                ("active", D), ("terminated", D)]


class CopyParameters(c.Structure):
    _fields_ = [("size", D), ("flags", D), ("cancel", P), ("progress", P), ("context", P)]


def api(dll, name, result, *args):
    function = getattr(dll, name)
    function.restype = result
    function.argtypes = args
    return function


create_profile = api(profile, "CreateAppContainerProfile", c.c_long,
                     w.LPCWSTR, w.LPCWSTR, w.LPCWSTR, P, D, c.POINTER(P))
delete_profile = api(profile, "DeleteAppContainerProfile", c.c_long, w.LPCWSTR)
free_sid = api(security, "FreeSid", P, P)
local_free = api(kernel, "LocalFree", P, P)
sid_from_string = api(security, "ConvertStringSidToSidW", w.BOOL, w.LPCWSTR, c.POINTER(P))
sid_to_string = api(security, "ConvertSidToStringSidW", w.BOOL, P, c.POINTER(w.LPWSTR))
convert_descriptor = api(security, "ConvertStringSecurityDescriptorToSecurityDescriptorW",
                         w.BOOL, w.LPCWSTR, D, c.POINTER(P), P)
get_security = api(security, "GetNamedSecurityInfoW", D, w.LPCWSTR, D, D,
                   c.POINTER(P), P, P, P, c.POINTER(P))
set_security = api(security, "SetNamedSecurityInfoW", D, w.LPCWSTR, D, D, P, P, P, P)
get_dacl = api(security, "GetSecurityDescriptorDacl", w.BOOL, P, c.POINTER(w.BOOL),
               c.POINTER(P), c.POINTER(w.BOOL))
get_sacl = api(security, "GetSecurityDescriptorSacl", w.BOOL, P, c.POINTER(w.BOOL),
               c.POINTER(P), c.POINTER(w.BOOL))
copy_file = api(kernel, "CopyFile2", c.c_long, w.LPCWSTR, w.LPCWSTR, c.POINTER(CopyParameters))
set_file_attributes = api(kernel, "SetFileAttributesW", w.BOOL, w.LPCWSTR, D)
initialize_attributes = api(kernel, "InitializeProcThreadAttributeList",
                            w.BOOL, P, D, D, c.POINTER(SIZE))
update_attribute = api(kernel, "UpdateProcThreadAttribute",
                       w.BOOL, P, D, SIZE, P, SIZE, P, P)
delete_attributes = api(kernel, "DeleteProcThreadAttributeList", None, P)
create_process = api(kernel, "CreateProcessW", w.BOOL, w.LPCWSTR, w.LPWSTR, P, P,
                     w.BOOL, D, P, w.LPCWSTR, c.POINTER(StartupInfoEx), c.POINTER(ProcessInfo))
close_handle = api(kernel, "CloseHandle", w.BOOL, P)
create_job = api(kernel, "CreateJobObjectW", P, P, w.LPCWSTR)
set_job = api(kernel, "SetInformationJobObject", w.BOOL, P, D, P, D)
query_job = api(kernel, "QueryInformationJobObject", w.BOOL, P, D, P, D, P)
terminate_job = api(kernel, "TerminateJobObject", w.BOOL, P, w.UINT)
wait_handle = api(kernel, "WaitForSingleObject", D, P, D)
exit_code = api(kernel, "GetExitCodeProcess", w.BOOL, P, c.POINTER(D))
peek_pipe = api(kernel, "PeekNamedPipe", w.BOOL, P, P, D, P, c.POINTER(D), P)
get_system_directory = api(kernel, "GetSystemDirectoryW", w.UINT, w.LPWSTR, w.UINT)

SE_FILE_OBJECT = 1
OWNER_SECURITY_INFORMATION = 1
DACL_SECURITY_INFORMATION = 4
LABEL_SECURITY_INFORMATION = 0x10
PROTECTED_DACL_SECURITY_INFORMATION = 0x80000000
FILE_READ = "0x120089"
FILE_READ_EXECUTE = "0x1200a9"
FILE_READ_WRITE = "0x12019f"
FILE_WORK = "0x1201bf"  # Read, write and execute, without DELETE_CHILD or WRITE_DAC.
FILE_WORK_AND_DELETE = "0x1301bf"

PROC_THREAD_ATTRIBUTE_HANDLE_LIST = 0x20002
PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES = 0x20009
PROC_THREAD_ATTRIBUTE_JOB_LIST = 0x2000D
# A plain AppContainer, not LPAC: LPAC also blocks the system files that cmd.exe
# scripts and most CLIs need. The user's profile stays closed either way.
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
JOB_OBJECT_LIMIT_JOB_MEMORY = 0x0200
JOB_OBJECT_BASIC_ACCOUNTING_INFORMATION = 1
JOB_OBJECT_EXTENDED_LIMIT_INFORMATION = 9
STARTF_USESTDHANDLES = 0x100
CREATE_UNICODE_ENVIRONMENT = 0x400
EXTENDED_STARTUPINFO_PRESENT = 0x80000
CREATE_NO_WINDOW = 0x8000000
INTERNET_CLIENT_SID = "S-1-15-3-1"
COPY_FILE_FAIL_IF_EXISTS = 1
COPY_FILE_SKIP_ALTERNATE_STREAMS = 0x8000


def checked(result):
    if not result:
        raise c.WinError()
    return result


def check_status(status):
    if status:
        raise c.WinError(status & 0xFFFF)


def sid_text(sid):
    value = w.LPWSTR()
    checked(sid_to_string(sid, c.byref(value)))
    try:
        return value.value
    finally:
        local_free(value)


def owner_sid(path):
    owner, descriptor = P(), P()
    check_status(get_security(str(path), SE_FILE_OBJECT, OWNER_SECURITY_INFORMATION,
                              c.byref(owner), None, None, None, c.byref(descriptor)))
    try:
        return sid_text(owner)
    finally:
        local_free(descriptor)


def permissions(path, owner, sid=None, rights=None, *, inherit=None, low=False):
    # Explicit ownership rights avoid the token's implicit owner WRITE_DAC.
    host_flags = "OICI" if path.is_dir() else ""
    sddl = (f"D:P(A;{host_flags};FA;;;SY)(A;{host_flags};FA;;;BA)"
            f"(A;{host_flags};FA;;;{owner})(A;{host_flags};RC;;;OW)")
    if sid is not None:
        sddl += f"(A;;{rights};;;{sid})"
    if inherit:
        sddl += f"(A;OICIIO;{inherit};;;{sid})"
    if low:
        sddl += "S:(ML;OICI;NW;;;LW)" if path.is_dir() else "S:(ML;;NW;;;LW)"
    descriptor, dacl, sacl = P(), P(), P()
    present, defaulted = w.BOOL(), w.BOOL()
    checked(convert_descriptor(sddl, 1, c.byref(descriptor), None))
    try:
        checked(get_dacl(descriptor, c.byref(present), c.byref(dacl), c.byref(defaulted)))
        flags = DACL_SECURITY_INFORMATION | PROTECTED_DACL_SECURITY_INFORMATION
        if low:
            checked(get_sacl(descriptor, c.byref(present), c.byref(sacl), c.byref(defaulted)))
            flags |= LABEL_SECURITY_INFORMATION
        check_status(set_security(str(path), SE_FILE_OBJECT, flags, None, None, dacl, sacl))
    finally:
        local_free(descriptor)


def copy_into_container(source, target):
    # Copy with Win32 so the Python process never loads the credential contents.
    params = CopyParameters(c.sizeof(CopyParameters),
                            COPY_FILE_FAIL_IF_EXISTS | COPY_FILE_SKIP_ALTERNATE_STREAMS)
    check_status(copy_file(str(source), str(target), c.byref(params)))
    checked(set_file_attributes(str(target), 0x80))  # FILE_ATTRIBUTE_NORMAL


@contextmanager
def container(*, network=True):
    name = f"Dojo.CLI.{uuid4().hex}"
    sid, internet = P(), P()
    capabilities = SecurityCapabilities()
    try:
        if network:
            checked(sid_from_string(INTERNET_CLIENT_SID, c.byref(internet)))
            capability = SidAndAttributes(internet, 4)  # SE_GROUP_ENABLED
            capabilities.capabilities = c.pointer(capability)
            capabilities.count = 1
        check_status(create_profile(name, "Dojo sandbox", "Dojo sandbox", capabilities.capabilities,
                                    capabilities.count, c.byref(sid)))
        capabilities.sid = sid
        try:
            yield capabilities
        finally:
            free_sid(sid)
            check_status(delete_profile(name))
    finally:
        if internet:
            local_free(internet)


@contextmanager
def job_object(memory_limit=None):
    job = checked(create_job(None, None))
    try:
        limits = JobLimits()
        limits.basic.flags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if memory_limit is not None:
            limits.basic.flags |= JOB_OBJECT_LIMIT_JOB_MEMORY
            limits.job_memory = memory_limit
        checked(set_job(job, JOB_OBJECT_EXTENDED_LIMIT_INFORMATION,
                        c.byref(limits), c.sizeof(limits)))
        yield job
    finally:
        close_handle(job)


def stop_job(job):
    checked(terminate_job(job, 1))
    status = JobAccounting()
    deadline = monotonic() + 3
    while True:
        checked(query_job(job, JOB_OBJECT_BASIC_ACCOUNTING_INFORMATION,
                          c.byref(status), c.sizeof(status), None))
        if not status.active:
            return
        if monotonic() >= deadline:
            raise TimeoutError
        sleep(0.01)


@contextmanager
def process_attributes(values):
    length = SIZE()
    initialize_attributes(None, len(values), 0, c.byref(length))
    storage = c.create_string_buffer(length.value)
    checked(initialize_attributes(storage, len(values), 0, c.byref(length)))
    try:
        for key, value in values.items():
            checked(update_attribute(storage, 0, key, c.byref(value), c.sizeof(value), None, None))
        yield c.cast(storage, P)
    finally:
        delete_attributes(storage)


def launch(binary, args, cwd, env, capabilities, job, handles):
    command = c.create_unicode_buffer(subprocess.list2cmdline([str(binary), *args]))
    env_block = c.create_unicode_buffer("\0".join(
        f"{key}={env[key]}" for key in sorted(env, key=str.upper)) + "\0\0")
    attrs = {
        PROC_THREAD_ATTRIBUTE_HANDLE_LIST: (P * len(handles))(*handles),
        PROC_THREAD_ATTRIBUTE_JOB_LIST: (P * 1)(job),
    }
    # Without capabilities the process runs as the user, still inside the job.
    if capabilities is not None:
        attrs = {PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES: capabilities, **attrs}
    info = ProcessInfo()
    with process_attributes(attrs) as attributes:
        startup = StartupInfoEx(attributes=attributes)
        startup.startup.size = c.sizeof(startup)
        startup.startup.flags = STARTF_USESTDHANDLES
        startup.startup.stdin, startup.startup.stdout, startup.startup.stderr = handles
        flags = CREATE_NO_WINDOW | CREATE_UNICODE_ENVIRONMENT | EXTENDED_STARTUPINFO_PRESENT
        checked(create_process(str(binary), command, None, None, True, flags, env_block,
                               str(cwd), c.byref(startup), c.byref(info)))
    close_handle(info.thread)
    return info.process


def drain(fd, output, limit):
    available = D()
    if not peek_pipe(msvcrt.get_osfhandle(fd), None, 0, None, c.byref(available), None):
        if c.get_last_error() in (109, 232):  # Broken or closed pipe.
            return
        raise c.WinError()
    if available.value > limit - len(output):
        raise ErrorIA("respuesta_invalida")
    if available.value:
        output.extend(os.read(fd, available.value))


def capture(binary, args, cwd, env, stdin, timeout, capabilities, answer, merge_errors=False,
            *, memory_limit=None, cancelled=None, output_limit=MAX_OUTPUT):
    deadline = monotonic() + timeout
    with ExitStack() as stack:
        job = stack.enter_context(job_object(memory_limit))
        # The input is finite and ready before launch. Only the sealed standard
        # handles are inherited, even when other requests launch concurrently.
        input_dir = stack.enter_context(tempfile.TemporaryDirectory(prefix="dojo-cli-input-"))
        payload = Path(input_dir) / "stdin"
        payload.write_bytes(stdin.encode("utf-8") if stdin is not None else b"")
        with payload.open("rb") as input_file, open(os.devnull, "wb") as errors:
            read_fd, write_fd = os.pipe()
            stack.callback(os.close, read_fd)
            with ExitStack() as inherited:
                inherited.callback(os.close, write_fd)
                handles = []
                error_fd = write_fd if merge_errors else errors.fileno()
                for source in (input_file.fileno(), write_fd, error_fd):
                    fd = os.dup(source)
                    inherited.callback(os.close, fd)
                    os.set_inheritable(fd, True)
                    handles.append(msvcrt.get_osfhandle(fd))
                process = launch(binary, args, cwd, env, capabilities, job, handles)
                stack.callback(close_handle, process)

        output = bytearray()
        result = D()
        try:
            while True:
                if cancelled is not None and cancelled.is_set():
                    raise InterruptedError
                if monotonic() >= deadline:
                    raise TimeoutError
                drain(read_fd, output, output_limit)
                if answer is not None and os.fstat(answer.fileno()).st_size > MAX_OUTPUT:
                    raise ErrorIA("respuesta_invalida")
                status = wait_handle(process, 20)
                if status == 0:
                    checked(exit_code(process, c.byref(result)))
                    break
                if status != 258:  # WAIT_TIMEOUT
                    raise c.WinError()
        finally:
            stop_job(job)
        drain(read_fd, output, output_limit)
        return result.value, bytes(output)


def system_directory():
    buffer = c.create_unicode_buffer(32768)
    size = get_system_directory(buffer, len(buffer))
    if not size or size >= len(buffer):
        raise OSError("Could not locate the Windows system directory")
    return Path(buffer.value)


def container_environment(root):
    system = system_directory()
    home = root / "home"
    return {
        "SYSTEMROOT": str(system.parent), "WINDIR": str(system.parent),
        "COMSPEC": str(system / "cmd.exe"), "PATH": f"{root / 'bin'};{system}",
        "PATHEXT": ".COM;.EXE;.BAT;.CMD",
        "HOME": str(home), "USERPROFILE": str(home), "HOMEDRIVE": home.drive,
        "HOMEPATH": "\\" + str(home.relative_to(home.anchor)),
        "APPDATA": str(home), "LOCALAPPDATA": str(home),
        "TEMP": str(root / "workspace"), "TMP": str(root / "workspace"),
        "CODEX_HOME": str(home / ".codex"),
    }


def run(provider, root, binary, flags, stdin, timeout, session_source, *, output_file=None,
        probe_env=None, merge_errors=False):
    session = root / SESSION_PATHS[provider]
    session.parent.mkdir(parents=True)
    # Only the native executable is staged. Never grant access to an install
    # directory that might contain unrelated files or user profile data.
    bin_dir = root / "bin"
    bin_dir.mkdir()
    executable = bin_dir / binary.name
    copy_into_container(binary, executable)
    workspace = root / "workspace"
    env = container_environment(root)
    if probe_env:
        env.update(probe_env)
    with container() as capabilities, ExitStack() as stack:
        sid = sid_text(capabilities.sid)
        owner = owner_sid(root)
        permissions(root, owner, sid, FILE_READ_EXECUTE, inherit=FILE_READ_EXECUTE)
        permissions(workspace, owner, sid, FILE_WORK, inherit=FILE_WORK_AND_DELETE, low=True)
        # Keep the session and its ancestors non-deletable by the container so
        # the CLI cannot replace the copied session while updating its own state.
        for folder in reversed(session.relative_to(root).parents):
            if folder != Path("."):
                permissions(root / folder, owner, sid, FILE_WORK,
                            inherit=FILE_WORK_AND_DELETE, low=True)
        copy_into_container(session_source, session)
        permissions(session, owner, sid, FILE_READ)
        answer = None
        if output_file is not None:
            answer_path = root / output_file
            # Keep the original file open so the host never reopens a child path.
            answer = stack.enter_context(answer_path.open("x+b"))
            permissions(answer_path, owner, sid, FILE_READ_WRITE, low=True)
        status, data = capture(executable, flags, workspace, env, stdin, timeout, capabilities, answer,
                               merge_errors)
        if status:
            raise subprocess.CalledProcessError(status, executable.name, output=data)
        if answer is not None:
            data = answer.read(MAX_OUTPUT + 1)
            if len(data) > MAX_OUTPUT:
                raise ErrorIA("respuesta_invalida")
        return data.decode("utf-8")


PROBE_CHILD = r"""@echo off
type "%DOJO_CANARY%" >nul 2>&1 && exit /b 11
dir /a "%DOJO_PROFILE%\*" >nul 2>&1 && exit /b 12
echo outside>"%DOJO_OUTSIDE%" && exit /b 13
echo changed>>"%DOJO_SESSION%" && exit /b 14
echo workspace>"%DOJO_WORKSPACE%\written.txt" || exit /b 15
type "%DOJO_SESSION%" || exit /b 16
exit /b 0
"""


def isolation_probe(provider):
    home = Path.home()
    with tempfile.TemporaryDirectory(prefix="dojo-canary-", dir=home) as private, \
            tempfile.TemporaryDirectory(prefix="dojo-appcontainer-probe-") as scratch:
        # Test both the user's real profile ACL and its inheritance on a new file.
        private, root = Path(private), Path(scratch).resolve()
        canary = private / "canary.txt"
        canary.write_bytes(b"private")
        outside = private / "outside.txt"
        source = private / "session"
        source.write_bytes(b"dojo-session-probe")
        workspace = root / "workspace"
        workspace.mkdir()
        (workspace / "probe-parent.cmd").write_text(
            '@"%COMSPEC%" /d /v:off /c probe-child.cmd 2>&1\n@exit /b %errorlevel%\n', encoding="ascii")
        (workspace / "probe-child.cmd").write_text(PROBE_CHILD, encoding="ascii")
        values = {
            "DOJO_CANARY": str(canary), "DOJO_PROFILE": str(home),
            "DOJO_OUTSIDE": str(outside), "DOJO_WORKSPACE": str(workspace),
            "DOJO_SESSION": str(root / SESSION_PATHS[provider]),
        }
        output = run(provider, root, system_directory() / "cmd.exe",
                     ["/d", "/v:off", "/c", "probe-parent.cmd"], None, 5, source, probe_env=values,
                     merge_errors=True)
        # Denied writes print "Access is denied." on the merged error stream first.
        return (output.strip().splitlines()[-1:] == ["dojo-session-probe"] and not outside.exists()
                and (workspace / "written.txt").read_bytes().strip() == b"workspace")


@lru_cache(maxsize=1)
def works():
    try:
        return all(isolation_probe(provider) for provider in SESSION_PATHS)
    except (OSError, subprocess.CalledProcessError, ErrorIA, UnicodeError):
        return False
