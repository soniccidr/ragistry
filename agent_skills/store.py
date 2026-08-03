"""Thin Qdrant helpers shared by every skill."""

from qdrant_client import QdrantClient, models
from . import config


def client() -> QdrantClient:
    return QdrantClient(host=config.QDRANT_HOST, port=config.QDRANT_PORT)


def ensure_collection(c: QdrantClient, name: str):
    """Create once if missing. Never recreate — that would wipe a live index."""
    if not c.collection_exists(name):
        c.create_collection(
            collection_name=name,
            vectors_config=models.VectorParams(
                size=config.EMBED_DIM, distance=models.Distance.COSINE),
        )


def delete_by(c: QdrantClient, name: str, key: str, value: str):
    c.delete(
        collection_name=name,
        points_selector=models.FilterSelector(filter=models.Filter(must=[
            models.FieldCondition(key=key, match=models.MatchValue(value=value))
        ])),
    )
