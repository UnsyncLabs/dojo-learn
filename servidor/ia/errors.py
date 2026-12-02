# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex
"""Safe errors shared by provider adapters."""

class ErrorIA(Exception):
    def __init__(self, codigo: str):
        super().__init__(codigo)
        self.codigo = codigo
