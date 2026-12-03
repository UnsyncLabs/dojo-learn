# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Provider defaults and model identifiers."""

import re

# Verified 2026-12-03 by Claude on aistudio.google.com/docs/models and /docs/pricing: both free.
GEMINI_FREE_MODEL = "gemini-4-hydrogen"
GEMINI_FLASH_MODEL = "gemini-3.8-flash"
MODEL_PATTERN = r"[A-Za-z0-9._/-]{1,100}"

MODELS = {
    "anthropic_api": {"rapido": "claude-haiku-5-5", "listo": "claude-sonnet-5-5"},
    "openai_api": {"rapido": None, "listo": None},
    "gemini_api": {"rapido": GEMINI_FREE_MODEL, "listo": GEMINI_FREE_MODEL},
    "codex_cli": {"rapido": None, "listo": None},
    "antigravity_cli": {"rapido": None, "listo": None},
    "claude_cli": {"rapido": None, "listo": None},
}

MODEL_OPTIONS = {
    "gemini_api": (GEMINI_FREE_MODEL, GEMINI_FLASH_MODEL),
    "anthropic_api": tuple(MODELS["anthropic_api"].values()),
    "openai_api": (),
}


def valid_model(model):
    return isinstance(model, str) and re.fullmatch(MODEL_PATTERN, model) is not None
