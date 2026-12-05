# Escrito con Codex (gpt-6.2-sol)

import json
import socket
import sys
from pathlib import Path

import pytest

from servidor import compiled_client, ejecutor, i18n, lenguajes, retos, runner_compiled


def test_cpp_status_uses_native_runner_when_only_clang_is_available(tmp_path, monkeypatch):
    monkeypatch.setenv("DOJO_DATOS", str(tmp_path))
    monkeypatch.setattr(runner_compiled.shutil, "which",
                        lambda name, *, path: "/usr/bin/clang++" if name == "clang++" else None)
    monkeypatch.setattr(compiled_client, "status", lambda language: {"ok": language == "cpp"})
    status = lenguajes.cpp_status()
    assert status["disponible"] and status["estado"] == "native"


CPP = """
#include <chrono>
#include <filesystem>
#include <iostream>
#include <string>
#include <thread>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>

int main() {
    std::string action, value;
    std::getline(std::cin, action);
    std::getline(std::cin, value);
    if (action == "exit") return 7;
    if (action == "sleep") std::this_thread::sleep_for(std::chrono::seconds(10));
    if (action == "output") std::cout << std::string(70000, 'a');
    if (action == "home") std::cout << (std::filesystem::exists(value) ? "visible" : "hidden");
    if (action == "network") {
        sockaddr_in address{};
        address.sin_family = AF_INET;
        address.sin_port = htons(std::stoi(value));
        address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        int fd = socket(AF_INET, SOCK_STREAM, 0);
        bool connected = fd >= 0 && connect(fd, (sockaddr*)&address, sizeof(address)) == 0;
        if (fd >= 0) close(fd);
        std::cout << (connected ? "connected" : "blocked");
    }
    if (action == "echo") std::cout << value;
}
"""


JAVA = """
import java.net.*;
import java.nio.file.*;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) throws Exception {
        Scanner input = new Scanner(System.in);
        String action = input.nextLine();
        String value = input.nextLine();
        switch (action) {
            case "exit" -> System.exit(7);
            case "sleep" -> Thread.sleep(10000);
            case "output" -> System.out.print("a".repeat(70000));
            case "home" -> System.out.print(Files.exists(Path.of(value)) ? "visible" : "hidden");
            case "network" -> {
                try (Socket socket = new Socket()) {
                    socket.connect(new InetSocketAddress("127.0.0.1", Integer.parseInt(value)), 1000);
                    System.out.print("connected");
                } catch (java.io.IOException e) {
                    System.out.print("blocked");
                }
            }
            case "echo" -> System.out.print(value);
        }
    }
}
"""

SOURCES = {"cpp": CPP, "java": JAVA}


@pytest.fixture(params=SOURCES)
def language(request):
    if not ejecutor.hay_aislamiento():
        pytest.skip("Bubblewrap cannot isolate jobs")
    compiler = runner_compiled.cpp_compiler if request.param == "cpp" else runner_compiled.jdk
    if not compiler():
        pytest.skip(f"{request.param} compiler is missing")
    return request.param


def test_compiled_cases_and_limits(language):
    with socket.socket() as host:
        host.bind(("127.0.0.1", 0))
        host.listen()
        result = compiled_client.execute(language, SOURCES[language], [
            ["echo", "first"], ["echo", "café"], ["exit", ""], ["sleep", ""], ["output", ""],
            ["network", str(host.getsockname()[1])], ["home", str(Path.home())],
        ])
    assert result["compilacion"] is None, result
    first, second, exited, slept, noisy, network, home = result["casos"]
    assert [(case["error"], case["salida"]) for case in (first, second, network, home)] == [
        ("", "first"), ("", "café"), ("", "blocked"), ("", "hidden"),
    ]
    assert exited["codigo"] == "compiled_exit" and exited["returncode"] == 7
    assert slept["codigo"] == "compiled_timeout" and slept["agotado"]
    assert noisy["codigo"] == "compiled_output" and noisy["cortada"]
    assert len(noisy["salida"]) + len(noisy["stderr"]) == ejecutor.OUTPUT_LIMIT


def test_compiled_reports_diagnostics(language):
    source = {"cpp": "int main() { return missing_symbol; }",
              "java": "public class Main { int value = missing_symbol; }"}
    result = compiled_client.execute(language, source[language], [[]])
    assert not result["casos"]
    assert result["compilacion"]["codigo"] == "compiled_compile"
    assert "missing_symbol" in result["compilacion"]["stderr"]


def test_java_wrong_public_class():
    if not ejecutor.hay_aislamiento() or not runner_compiled.jdk():
        pytest.skip("Requires JDK 17+ and Bubblewrap")
    result = compiled_client.execute("java", "public class NamedDifferently {}", [[]])
    assert result["compilacion"]["codigo"] == "java_class_name"
    assert "NamedDifferently.java" in result["compilacion"]["stderr"]


def test_compiled_validator_accepts_solution_and_rejects_undetected_trap(language):
    challenge = {
        "casos": [{"entrada": ["echo", "ok"], "salida_esperada": "ok"}],
        "solucion": SOURCES[language],
        "trampas": [SOURCES[language].replace('"echo"', '"different"')],
    }
    assert retos.validar(challenge, language) == []
    challenge["trampas"][0] = challenge["solucion"]
    assert retos.validar(challenge, language) == [
        "trampa 1: pasa todos los casos (faltan casos que la detecten)",
    ]


def test_java_public_class_diagnostic_is_localized(monkeypatch):
    monkeypatch.setattr(runner_compiled, "java_commands", lambda *_: ([], []))
    monkeypatch.setattr(ejecutor, "sandbox", lambda **_: [])
    diagnostic = "/Main.java:1: error: class Wrong is public, should be declared in a file named Wrong.java"
    monkeypatch.setattr(ejecutor, "capture", lambda *_args, **_opts:
                        ejecutor.Result("", diagnostic, 1, False, False))
    outcome = runner_compiled.run_job("java", "public class Wrong {}", [[]], False)["compilacion"]
    assert outcome["stderr"] == diagnostic
    assert outcome["error"] == "La clase pública de Java debe llamarse Main."
    assert i18n.message(outcome["codigo"], "en") == "The public Java class must be named Main."


def test_isolated_worker_protocol(monkeypatch):
    calls = []
    monkeypatch.setattr(ejecutor, "require_isolation", lambda: None)

    def capture(argv, *, data, **opts):
        calls.append((argv[1:], json.loads(data)))
        return ejecutor.Result('{"compilacion": null, "casos": []}', "", 0, False, False)

    monkeypatch.setattr(ejecutor, "capture", capture)
    for name in SOURCES:
        compiled_client.execute(name, "source", [["line"]])
    assert calls == [
        (["-m", "servidor.runner_compiled", name], {"code": "source", "cases": [["line"]]})
        for name in SOURCES
    ]


def test_sidecar_dispatches_compiled_worker(monkeypatch):
    from escritorio import sidecar

    calls = []
    monkeypatch.setattr(runner_compiled, "main", lambda: calls.append(sys.argv[1:]))
    monkeypatch.setattr(sys, "argv", ["sidecar", "-m", "servidor.runner_compiled", "--in-scope", "java"])
    assert sidecar.main() == 0
    assert calls == [["--in-scope", "java"]]
