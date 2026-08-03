"""The generic skill abstraction: manifest + register + retrieve.

A skill is a Qdrant collection fed from a glob of docs. This handles the plain
case (any markdown/text). The Obsidian vault (vault.py) is a specialized loader
that produces the same kind of collection with richer metadata.
"""

import os
import glob
import uuid
from dataclasses import dataclass, field

from qdrant_client import models
from .embed import embed, chunk
from .store import client, ensure_collection

ID_NS = uuid.UUID("6f1e7c00-0000-4000-8000-0000000ab5da")


@dataclass
class SkillManifest:
    name: str                  # -> collection name + how the agent routes to it
    source_glob: str           # where the knowledge lives
    chunk_chars: int = 1200
    overlap: int = 200
    tags: list = field(default_factory=list)


def register(skill: SkillManifest) -> int:
    c = client()
    ensure_collection(c, skill.name)
    points = []
    for path in glob.glob(os.path.expanduser(skill.source_glob), recursive=True):
        rel = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        for i, ch in enumerate(chunk(raw, skill.chunk_chars, skill.overlap)):
            points.append(models.PointStruct(
                id=str(uuid.uuid5(ID_NS, f"{skill.name}:{rel}:{i}")),
                vector=embed(ch),
                payload={"skill": skill.name, "source_file": rel,
                         "chunk_index": i, "text": ch, "tags": skill.tags},
            ))
    if points:
        c.upsert(collection_name=skill.name, points=points)
    print(f"[{skill.name}] registered {len(points)} chunks")
    return len(points)


def retrieve(skill_name: str, query: str, k: int = 4) -> str:
    hits = client().search(collection_name=skill_name,
                           query_vector=embed(query), limit=k)
    return "\n\n---\n\n".join(
        f"[{h.payload.get('source_file', h.payload.get('title'))}"
        f"#{h.payload['chunk_index']} score={h.score:.2f}]\n{h.payload['text']}"
        for h in hits
    )
