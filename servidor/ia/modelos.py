# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Copyright (C) 2026 Yadiel Abner Rodríguez Jorge
# Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
"""Provider defaults and model identifiers."""

import re

# Free models as of 2026-12-03 (aistudio.google.com/docs/models and /docs/pricing).
GEMINI_FREE_MODEL = "gemini-4-hydrogen"
GEMINI_FLASH_MODEL = "gemini-3.8-flash"
GROQ_MODELS = ("openai/gpt-oss-120b", "openai/gpt-oss-20b")  # console.groq.com/docs/rate-limits, 2026-12-03
OPENROUTER_FREE_MODEL = "openrouter/free"  # openrouter.ai/openrouter/free, 2026-12-03
MODEL_PATTERN = r"[A-Za-z0-9._/-]{1,100}"
OPENROUTER_MODEL_PATTERN = r"[A-Za-z0-9._/-]+(?::[A-Za-z0-9_-]+)?"
# Ollama tags (qwen2.5-coder:7b) and LM Studio IDs (vendor/model@q4_k_m).
LOCAL_MODEL_PATTERN = r"[A-Za-z0-9._/-]+(?::[A-Za-z0-9._-]+)?(?:@[A-Za-z0-9._-]+)?"

FREE_MODELS = {
    "groq_api": GROQ_MODELS,
    "gemini_api": (GEMINI_FREE_MODEL, GEMINI_FLASH_MODEL),
    "openrouter_api": (OPENROUTER_FREE_MODEL,),
}

MODELS = {
    "anthropic_api": {"rapido": "claude-haiku-5-5", "listo": "claude-sonnet-5-5"},
    "openai_api": {"rapido": None, "listo": None},
    "gemini_api": {"rapido": GEMINI_FREE_MODEL, "listo": GEMINI_FREE_MODEL},
    "groq_api": dict.fromkeys(("rapido", "listo"), GROQ_MODELS[0]),
    "openrouter_api": dict.fromkeys(("rapido", "listo"), OPENROUTER_FREE_MODEL),
    "codex_cli": {"rapido": None, "listo": None},
    "antigravity_cli": {"rapido": None, "listo": None},
    "claude_cli": {"rapido": None, "listo": None},
    "local_api": {"rapido": None, "listo": None},
}

MODEL_OPTIONS = {
    **FREE_MODELS,
    "anthropic_api": tuple(MODELS["anthropic_api"].values()),
    "openai_api": (),
    "local_api": (),
}


def valid_model(model, provider):
    pattern = {"openrouter_api": OPENROUTER_MODEL_PATTERN, "local_api": LOCAL_MODEL_PATTERN}.get(provider, MODEL_PATTERN)
    return isinstance(model, str) and len(model) <= 100 and re.fullmatch(pattern, model) is not None
