# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Safe errors shared by provider adapters."""

from servidor.i18n import ERRORS

GEMINI_BUSY = "gemini_saturado"
ERRORS[GEMINI_BUSY] = {
    "es": "El modelo está saturado. Prueba en unos minutos.",
    "en": "The model is busy. Try again in a few minutes.",
}

GEMINI_DAILY_QUOTA = "gemini_cupo_diario"
DAILY_QUOTA = "cupo_diario"
PROVIDER_BUSY = "proveedor_saturado"
ERRORS[PROVIDER_BUSY] = ERRORS[GEMINI_BUSY]
ERRORS[DAILY_QUOTA] = ERRORS[GEMINI_DAILY_QUOTA] = {
    "es": "Se acabó el cupo gratis de hoy; vuelve mañana o conecta otra IA.",
    "en": "Today's free quota is used up. Try again tomorrow or connect another AI.",
}


ERRORS["gemini_hydrogen_fallback"] = {
    "es": "Hydrogen estaba saturado; respondió Flash",
    "en": "Hydrogen was busy; Flash answered",
}
ERRORS["gemini_model_fallback"] = {
    "es": "El modelo estaba saturado; respondió Flash",
    "en": "The model was busy; Flash answered",
}
ERRORS["free_provider_busy_fallback"] = {
    "es": "{source} estaba saturado; respondió {target}",
    "en": "{source} was busy; {target} answered",
}
ERRORS["free_provider_quota_fallback"] = {
    "es": "Se agotó el cupo diario de {source}; respondió {target}",
    "en": "{source}'s daily quota was used up; {target} answered",
}

ERRORS["provider_fallback"] = {
    "es": "{source} no pudo responder. Respondió {target}.",
    "en": "{source} could not answer. {target} answered.",
}
ERRORS["provider_answered"] = {
    "es": "Respondió {target}.",
    "en": "{target} answered.",
}


class ErrorIA(Exception):
    def __init__(self, codigo: str, *, status: int | None = None):
        super().__init__(codigo)
        self.codigo = codigo
        self.status = status
