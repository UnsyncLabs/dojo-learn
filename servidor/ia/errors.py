# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Safe errors shared by provider adapters."""

from servidor.i18n import ERRORS

GEMINI_DAILY_QUOTA = "gemini_cupo_diario"
ERRORS[GEMINI_DAILY_QUOTA] = {
    "es": "Se acabó el cupo gratis de hoy; vuelve mañana o conecta otra IA.",
    "en": "Today's free quota is used up. Try again tomorrow or connect another AI.",
}


class ErrorIA(Exception):
    def __init__(self, codigo: str):
        super().__init__(codigo)
        self.codigo = codigo
