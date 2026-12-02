# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Antigravity headless tutoring with an explicit tool-free agent."""

import json
from pathlib import Path

from servidor.ia import cli
from servidor.ia.errors import ErrorIA

AGENT = """---
name: {name}
description: Dojo programming tutor
tools: []
mcpServers: []
skills: []
plugins: []
agents: []
mainAgent: true
subagent: false
commandExecutionPolicy: "off"
---
"""


def ready():
    # Personal hooks and plugins can run independently of a selected agent.
    home = Path.home() / ".gemini"
    return not any(path.exists() for path in (
        home / "config/hooks.json", home / "config/plugins",
        home / "antigravity-cli/plugins", home / "antigravity-cli/hooks.json",
    ))


def complete(prompt, system, schema, model, timeout_s, _key):
    def build(root, prompt):
        agents = root / "agent" / ".agents" / "agents"
        agents.mkdir(parents=True)
        name = f"dojo-tutor-{root.name.removeprefix('dojo-agy-')}"
        (agents / f"{name}.md").write_text(AGENT.format(name=name) + system, encoding="utf-8")
        flags = ["--input-format", "stream-json", "--output-format", "stream-json", "--agent", name,
                 "--add-dir", str(root / "agent"), "--disable-slash-commands", "--sandbox",
                 "--mode", "plan"]
        if model:
            flags += ["--model", model]
        if schema is not None:
            flags += ["--json-schema", json.dumps(schema)]
        return flags, json.dumps({"event": "user", "message": {"content": f"Student context:\n{prompt}"}}) + "\n"

    if not ready():
        raise ErrorIA("proveedor")
    output = cli.run("antigravity_cli", build, prompt, timeout_s)
    results = [event["result"] for event in map(cli.envelope, output.splitlines()) if event.get("event") == "result"]
    if len(results) != 1:
        raise ErrorIA("respuesta_invalida")
    result = results[0]
    if result.get("status") != "SUCCESS":
        raise ErrorIA("proveedor")
    return result.get("structured_output", result.get("response")) if schema is not None else result.get("response")
