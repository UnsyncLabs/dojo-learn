# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Run the production AppContainer launcher against a real Windows user profile."""

import base64
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Requires Windows AppContainer")


@pytest.mark.parametrize("provider", ("codex_cli", "antigravity_cli"))
def test_appcontainer_blocks_user_profile_access(provider):
    from servidor.ia import appcontainer

    try:
        assert appcontainer.isolation_probe(provider)
    except subprocess.CalledProcessError as error:
        pytest.fail(f"probe exit {error.returncode}: {error.output!r}")


@pytest.fixture(scope="module")
def rust_wasi_compiler(tmp_path_factory):
    if os.environ.get("DOJO_TEST_RUST_WASI") != "1":
        pytest.skip("Set DOJO_TEST_RUST_WASI=1 to download Rust and test the Windows compiler")
    from servidor import rust_wasm

    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("DOJO_DATOS", str(tmp_path_factory.mktemp("rust-wasi")))
        rust_wasm.download()
        yield rust_wasm.compile_code


@pytest.mark.parametrize("source, entrada, expected", [
    ('''fn main() {
        if let Some(value) = Some(42) && value > 0 {
            println!("{value}");
        }
    }''', [], "42\n"),
    ('''fn main() {
        let mut line = String::new();
        std::io::stdin().read_line(&mut line).unwrap();
        print!("{}", line);
    }''', ["Hello from stdin"], "Hello from stdin\n"),
])
def test_appcontainer_compiles_rust_wasi(rust_wasi_compiler, source, entrada, expected):
    wasm, error = rust_wasi_compiler(source)
    assert error is None, error
    worker_fixture = Path(__file__).parent / "fixtures" / "run-rust-wasi.mjs"
    result = subprocess.run(
        ["node", str(worker_fixture)],
        input=json.dumps({"wasm": base64.b64encode(wasm).decode(), "entrada": entrada}),
        capture_output=True, text=True, check=True, timeout=10,
    )
    assert json.loads(result.stdout) == {"salida": expected, "stderr": "", "error": "", "cortada": False}


def test_appcontainer_returns_rust_compiler_diagnostics(rust_wasi_compiler):
    wasm, error = rust_wasi_compiler("fn main() { let invalid: i32 = false; }")
    assert wasm is None
    assert error["returncode"] == 1
    assert "mismatched types" in error["stderr"]


def test_appcontainer_times_out_rust_compiler(rust_wasi_compiler):
    wasm, error = rust_wasi_compiler("fn main() {}", timeout=0)
    assert wasm is None
    assert error["agotado"] and error["codigo"] == "rust_timeout"
