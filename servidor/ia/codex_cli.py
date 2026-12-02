# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Codex CLI adapter with integrations and shell features disabled."""

import json
import sys
from time import monotonic

from servidor.ia import cli
from servidor.ia.errors import ErrorIA

DISABLED_FEATURES = (
    "shell_tool", "unified_exec", "shell_snapshot", "view_image", "image_generation",
    "browser_use", "in_app_browser", "computer_use", "code_mode", "code_mode_host", "apps", "plugins",
    "remote_plugin", "hooks", "multi_agent", "multi_agent_v2", "skill_search",
    "skill_mcp_dependency_install", "tool_suggest", "auth_elicitation", "sleep_tool", "goals",
)


def complete(prompt, system, schema, model, timeout_s, _key):
    deadline = monotonic() + timeout_s
    config = ["-c", 'approval_policy="never"', "-c", 'web_search="disabled"',
              "-c", "project_doc_max_bytes=0", "-c", "mcp_servers={}",
              "-c", "allow_login_shell=false", "-c", "agents.enabled=false"]
    for feature in DISABLED_FEATURES:
        config += ["-c", f"features.{feature}=false"]
    if sys.platform == "win32":
        config += ["-c", "features.prefer_mxc=true"]

    # Codex always declares its shell tool, so an empty tool catalog cannot be
    # required (y0sh, DOJO-005h: accept Codex with layered limits). The limits
    # are: read-only sandbox, an empty working folder, no user config, rules,
    # MCP or web search, and on Linux bwrap with the home hidden except ~/.codex.

    def build(root, prompt):
        flags = ["exec", "--sandbox", "read-only", "--skip-git-repo-check",
                 "-C", str(root / "workspace"),
                 "--ephemeral", "--ignore-user-config", "--ignore-rules", *config,
                 "-c", "developer_instructions=" + json.dumps(system, ensure_ascii=False)]
        if model:
            flags += ["-m", model]
        if schema is not None:
            schema_file = root / "output.json"
            schema_file.write_text(json.dumps(schema), encoding="utf-8")
            flags += ["--output-schema", str(schema_file)]
        flags += ["--output-last-message", str(root / "answer.txt"), "-"]
        return flags, prompt

    remaining = deadline - monotonic()
    if remaining <= 0:
        raise ErrorIA("tiempo")
    return cli.run("codex_cli", build, prompt, remaining, output_file="answer.txt")
