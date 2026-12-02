# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)

import shutil
import sys
import time

import pytest

from servidor import ejecutor, retos, rust_client
from servidor.paths import EXAMPLES

requires_rust = pytest.mark.skipif(
    not ejecutor.hay_aislamiento() or not shutil.which("rustc"),
    reason="requiere rustc y un sandbox real de bubblewrap",
)


def run_python(source, **kwargs):
    return ejecutor.capture([sys.executable, "-c", source], **kwargs)


@pytest.mark.skipif(sys.platform == "win32", reason="requires POSIX sandbox pipe capture")
def test_capture_drains_stdin_and_both_output_streams():
    result = run_python(
        "import os, sys\n"
        "os.write(1, b'a' * 1000)\nos.write(2, b'b' * 1000)\n"
        "print(len(sys.stdin.buffer.read()))\nsys.exit(7)",
        data=b"x" * 200_000, timeout=5,
    )
    assert result.returncode == 7 and not result.truncated and not result.timed_out
    assert result.stdout == "a" * 1000 + "200000\n"
    assert result.stderr == "b" * 1000


@pytest.mark.skipif(sys.platform == "win32", reason="requires POSIX sandbox pipe capture")
def test_capture_accepts_exactly_the_limit_and_caps_combined_output():
    exact = run_python("import os\nos.write(1, b'a' * 32768)\nos.write(2, b'b' * 32768)", timeout=5)
    assert exact.ok
    result = run_python("import os\nwhile True:\n os.write(1, b'a'*1024)\n os.write(2, b'b'*1024)",
                        timeout=5)
    assert result.truncated and not result.timed_out and result.returncode != 0
    assert len(result.stdout) + len(result.stderr) == ejecutor.OUTPUT_LIMIT
    assert result.stdout and result.stderr


@pytest.mark.skipif(sys.platform == "win32", reason="requires POSIX sandbox pipe capture")
def test_capture_kills_descendants_even_after_leader_exits(tmp_path):
    marker = tmp_path / "escaped"
    result = run_python(
        "import os, time\n"
        "if os.fork() == 0:\n"
        "    time.sleep(1)\n"
        f"    open({str(marker)!r}, 'w').close()\n",
        timeout=0.3,
    )
    assert result.timed_out
    time.sleep(1)
    assert not marker.exists()


def test_rust_traps_have_to_compile_and_miss_a_case(monkeypatch):
    def execute(code, _cases):
        if code == "syntax":
            return {"compilacion": {"stderr": "expected identifier", "error": ""}}
        output = "2\n" if code == "wrong" else "1\n"
        return {"compilacion": None, "casos": [{"salida": output, "error": ""}]}

    monkeypatch.setattr(rust_client, "execute", execute)
    challenge = {
        "casos": [{"entrada": [], "salida_esperada": "1"}],
        "solucion": "correct", "trampas": ["wrong", "syntax", "correct"],
    }
    assert retos.validar(challenge, "rust") == [
        "trampa 2 no compiló:\nexpected identifier",
        "trampa 3: pasa todos los casos (faltan casos que la detecten)",
    ]


@requires_rust
def test_rust_challenge_runs_a_fresh_process_per_case():
    challenge = retos.cargar_retos(EXAMPLES / "retos")["rs-02-card-allocation"]
    assert retos.validar(challenge, "rust") == []
    result = rust_client.execute(
        'fn main() { use std::path::Path; use std::fs; '
        'println!("{}", Path::new("/tmp/marker").exists()); '
        'fs::write("/tmp/marker", b"x").unwrap(); }', [[], []],
    )
    assert result["compilacion"] is None, result
    assert [case["salida"] for case in result["casos"]] == ["false\n", "false\n"]


@requires_rust
def test_rust_reports_compiler_diagnostics():
    result = rust_client.execute("fn main() { let x: i32 = false; }", [[]])
    assert result["casos"] == []
    assert "mismatched types" in result["compilacion"]["stderr"]


PROBES = {
    "network": (
        'fn main() { std::net::TcpStream::connect_timeout(&"1.1.1.1:80".parse().unwrap(), '
        'std::time::Duration::from_secs(1)).unwrap(); }'
    ),
    "home": 'fn main() { std::fs::read_dir("/home").unwrap(); }',
    "file-size": (
        'fn main() { use std::io::Write; let mut f = std::fs::File::create("/tmp/file").unwrap(); '
        'let buffer = [0_u8; 65536]; for _ in 0..1600 { f.write_all(&buffer).unwrap(); } }'
    ),
    "processes": (
        # Bounded fan-out exercises the process limit without leaving a recursive fork bomb.
        'fn main() { if std::env::args().len() > 1 {'
        'std::thread::sleep(std::time::Duration::from_secs(10)); return; } '
        'let mut children = Vec::new(); let mut denied = false; for _ in 0..40 { '
        'match std::process::Command::new("/program").arg("child").spawn() { '
        'Ok(child) => children.push(child), Err(_) => { denied = true; break; } } } '
        'for mut child in children { let _ = child.kill(); let _ = child.wait(); } '
        'if denied { std::process::exit(8); } }'
    ),
    "cpu": "fn main() { loop { std::hint::spin_loop(); } }",
    "output": 'fn main() { loop { println!("long output"); } }',
}


@requires_rust
@pytest.mark.parametrize("probe", PROBES)
def test_rust_resource_and_isolation_limits(probe):
    result = rust_client.execute(PROBES[probe], [[]])
    assert result["compilacion"] is None, result
    [case] = result["casos"]
    assert case["error"], case
    if probe == "output":
        assert case["cortada"]
        assert len(case["salida"].encode()) + len(case["stderr"].encode()) <= 64 * 1024
