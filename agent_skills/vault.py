"""Obsidian-aware vault skill: frontmatter, wikilinks, tags, incremental sync."""

import os
import re
import glob
import json
import uuid
import hashlib
import pathlib

import yaml
from qdrant_client import models

from . import config
from .embed import embed, chunk
from .store import client, ensure_collection, delete_by
from .skill import ID_NS

COLLECTION = "obsidian_vault"
STATE_FILE = pathlib.Path.home() / ".agent-skills" / "vault_state.json"

FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
WIKILINK    = re.compile(r"\[\[([^\]]+)\]\]")
EMBED_IMG   = re.compile(r"!\[\[[^\]]+\]\]")
INLINE_TAG  = re.compile(r"(?:^|\s)#([A-Za-z0-9_/\-]+)")


def parse_note(raw: str):
    """(clean_body, tags, links, frontmatter) — markup lifted to metadata."""
    fm, body = {}, raw
    m = FRONTMATTER.match(raw)
    if m:
        try:
            fm = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError:
            fm = {}
        body = raw[m.end():]

    links = [w.split("|")[0].strip() for w in WIKILINK.findall(body)]
    inline_tags = INLINE_TAG.findall(body)

    body = EMBED_IMG.sub("", body)
    body = WIKILINK.sub(lambda x: x.group(1).split("|")[-1].strip(), body)
    body = INLINE_TAG.sub(lambda x: " " + x.group(1), body)

    fm_tags = fm.get("tags", []) or []
    if isinstance(fm_tags, str):
        fm_tags = [fm_tags]
    return body.strip(), sorted(set(list(fm_tags) + inline_tags)), links, fm


def _state():
    return json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}


def _save(s):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(s, indent=2))


def sync(vault_path: str = None):
    vault_path = vault_path or config.VAULT_PATH
    c = client()
    ensure_collection(c, COLLECTION)
    state, seen, changed = _state(), set(), 0

    for path in glob.glob(os.path.join(vault_path, "**", "*.md"), recursive=True):
        rel = os.path.relpath(path, vault_path)
        raw = pathlib.Path(path).read_text(encoding="utf-8")
        h = hashlib.sha256(raw.encode()).hexdigest()
        seen.add(rel)
        if state.get(rel) == h:
            continue

        delete_by(c, COLLECTION, "rel_path", rel)
        body, tags, links, fm = parse_note(raw)
        points = [
            models.PointStruct(
                id=str(uuid.uuid5(ID_NS, f"{rel}:{i}")),
                vector=embed(ch),
                payload={"rel_path": rel,
                         "title": fm.get("title", pathlib.Path(rel).stem),
                         "chunk_index": i, "text": ch, "tags": tags, "links": links},
            )
            for i, ch in enumerate(chunk(body))
        ]
        if points:
            c.upsert(collection_name=COLLECTION, points=points)
        state[rel] = h
        changed += 1

    for rel in [r for r in state if r not in seen]:   # purge deleted notes
        delete_by(c, COLLECTION, "rel_path", rel)
        del state[rel]

    _save(state)
    print(f"sync complete: {changed} re-indexed, {len(seen)} notes in vault")
