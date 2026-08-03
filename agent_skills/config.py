"""Central config. Edit these to match your setup."""

# Embedding backend (Ollama). Keep EMBED_DIM in sync with the model.
OLLAMA_URL  = "http://localhost:11434"   # or your Ollama host
EMBED_MODEL = "nomic-embed-text"         # 768-dim; mxbai-embed-large is 1024
EMBED_DIM   = 768

# Qdrant
QDRANT_HOST = "localhost"
QDRANT_PORT = 6333

# Chunking defaults (tunable per skill via SkillManifest)
CHUNK_CHARS = 1200
OVERLAP     = 200

# Obsidian vault root (used by the vault example)
VAULT_PATH  = "/path/to/your/vault"
