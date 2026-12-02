# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Provider defaults for each completion tier."""

# Free tier, verified 2026-12-02: https://ai.google.dev/gemini-api/docs/pricing#gemini-4-hydrogen
GEMINI_FREE_MODEL = "gemini-4-hydrogen"

MODELS = {
    "anthropic_api": {"rapido": "claude-haiku-5-5", "listo": "claude-sonnet-5-5"},
    "openai_api": {"rapido": None, "listo": None},
    "gemini_api": {"rapido": GEMINI_FREE_MODEL, "listo": GEMINI_FREE_MODEL},
    "codex_cli": {"rapido": None, "listo": None},
    "antigravity_cli": {"rapido": None, "listo": None},
    "claude_cli": {"rapido": None, "listo": None},
}
