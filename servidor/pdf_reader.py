# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Pinned PDF.js assets and the validated extraction stored alongside each PDF."""

import threading
from pathlib import Path
from tempfile import NamedTemporaryFile

from pydantic import BaseModel, ConfigDict, Field, model_validator

from servidor import wasm_assets
from servidor.paths import data_dir

VERSION = "6.5.438"
BASE_URL = f"https://cdn.jsdelivr.net/npm/pdfjs-dist@{VERSION}/legacy/build/"
RUNNER_PREFIX = "/runner/pdf-reader/"
ASSETS = {
    "pdf.min.mjs": (537769, "522ad2c83bc8a0010e7f0cc60d0892b77c8d2bf2c9702dc12288311d94270f42"),
    "pdf.worker.min.mjs": (1327591, "b4c8353ded0d88d2e2009574a29eb4e0c3ff7e942ecdf51ef5f71566a9667f31"),
}
DOWNLOAD_LOCK = threading.Lock()
MAX_PAGES = 2000
MAX_OUTLINE = 2048
MAX_TITLE = 1000
MIN_USEFUL_TEXT = 200
MAX_TEXT = 8_000_000
MAX_JSON = 32 * 1024**2
LENGTH_BYTES = 4


class Bookmark(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    title: str = Field(min_length=1, max_length=MAX_TITLE)
    page: int = Field(ge=1, le=MAX_PAGES)
    depth: int = Field(ge=0, lt=MAX_OUTLINE)


class Extraction(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    pages: int = Field(ge=1, le=MAX_PAGES)
    outline: list[Bookmark] = Field(max_length=MAX_OUTLINE)
    text: str = Field(max_length=MAX_TEXT)

    def has_useful_text(self):
        count = 0
        for character in self.text:
            if not character.isspace() and character not in "\u200b\ufeff":
                count += 1
                if count == MIN_USEFUL_TEXT:
                    return True
        return False

    @model_validator(mode="after")
    def check_page_ranges(self):
        if self.text.count("\f") != self.pages - 1:
            raise ValueError("Text must include one entry per page")
        if any(item.page > self.pages for item in self.outline):
            raise ValueError("Bookmark points outside the PDF")
        return self


def cache_dir():
    return data_dir() / "pdf-reader" / VERSION


def status(language):
    root = cache_dir()
    available = all(wasm_assets.verified(root / name, receipt) for name, receipt in ASSETS.items())
    return {
        "id": "pdf",
        "nombre": "PDF reader" if language == "en" else "Lector de PDF",
        "disponible": available,
        "estado": "available" if available else "downloadable",
        "download_bytes": sum(size for size, _ in ASSETS.values()),
        "cached_bytes": wasm_assets.cache_size(root.parent),
    }


def download():
    wasm_assets.download(cache_dir(), BASE_URL, ASSETS, DOWNLOAD_LOCK)


def remove():
    with DOWNLOAD_LOCK:
        wasm_assets.remove_cache(cache_dir().parent)


def parse(raw):
    if not 0 < len(raw) <= MAX_JSON:
        raise ValueError("Extraction exceeds its size limit")
    return Extraction.model_validate_json(raw)


def index_path(pdf: Path):
    return pdf.with_suffix(".pdf.json")


def read(pdf: Path):
    try:
        with index_path(pdf).open("rb") as index:
            return parse(index.read(MAX_JSON + 1))
    except (OSError, ValueError):
        return None


def write_atomic(path: Path, data: bytes | bytearray):
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, delete=False) as output:
            temporary = Path(output.name)
            output.write(data)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def save(pdf: Path, raw: bytes):
    write_atomic(index_path(pdf), raw)
