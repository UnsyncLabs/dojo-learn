# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Shared stdout normalization for the catalog validator and Rust runner."""


def normalize(text: str) -> list[str]:
    text = text.replace("\r\n", "\n")
    trimmed = "\n".join(line.rstrip(" \t") for line in text.split("\n")).removesuffix("\n")
    return trimmed.split("\n") if trimmed else []
