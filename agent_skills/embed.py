"""Embedding (via Ollama) and dependency-free chunking."""

import requests
from . import config


def embed(text: str) -> list[float]:
    r = requests.post(
        f"{config.OLLAMA_URL}/api/embeddings",
        json={"model": config.EMBED_MODEL, "prompt": text},
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["embedding"]


def chunk(text: str, size: int = None, overlap: int = None) -> list[str]:
    size = size or config.CHUNK_CHARS
    overlap = overlap or config.OVERLAP
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []
    out, start = [], 0
    while start < len(text):
        end = start + size
        window = text[start:end]
        cut = max(window.rfind("\n\n"), window.rfind(". "))
        if cut > size * 0.5:            # honor a natural boundary if it's not too early
            end = start + cut + 1
        out.append(text[start:end].strip())
        start = end - overlap
    return [c for c in out if c]
