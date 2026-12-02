# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5), Codex (gpt-6.2-sol)
"""Opt-in Claude Code adapter using the user's own login."""

import json

from servidor.ia import cli
from servidor.ia.errors import ErrorIA


def complete(prompt, system, schema, model, timeout_s, _key):
    def build(_root, prompt):
        flags = ["-p", "--output-format", "json", "--system-prompt", system,
                 "--safe-mode", "--tools", "", "--strict-mcp-config",
                 "--setting-sources", "", "--no-session-persistence",
                 "--settings", '{"disableAllHooks":true,"disableClaudeAiConnectors":true}']
        if model:
            flags += ["--model", model]
        if schema is not None:
            flags += ["--json-schema", json.dumps(schema)]
        return flags, prompt

    result = cli.envelope(cli.run("claude_cli", build, prompt, timeout_s))
    if result.get("is_error"):
        raise ErrorIA("proveedor")
    return result.get("structured_output", result.get("result")) if schema is not None else result.get("result")
