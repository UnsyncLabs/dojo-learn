# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex
"""Provider defaults for each completion tier."""

MODELS = {
    "anthropic_api": {"rapido": "claude-haiku-5-5", "listo": "claude-sonnet-5-5"},
    "openai_api": {"rapido": None, "listo": None},
    "gemini_api": {"rapido": "gemini-3.8-flash", "listo": "gemini-3.8-flash"},
    "codex_cli": {"rapido": None, "listo": None},
    "antigravity_cli": {"rapido": None, "listo": None},
    "claude_cli": {"rapido": None, "listo": None},
}
