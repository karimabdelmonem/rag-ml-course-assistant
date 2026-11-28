"""Central settings: environment variables first, then config.json written by the notebook."""
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_STORE_DIR = BASE_DIR / "data" / "vector_store"


def _load_notebook_config(store_dir: Path) -> dict:
    cfg = store_dir.parent / "config.json"
    if cfg.exists():
        try:
            return json.loads(cfg.read_text())
        except Exception:
            return {}
    return {}


@dataclass
class Settings:
    vector_store_dir: Path = field(default_factory=lambda: Path(os.getenv("VECTOR_STORE_DIR", DEFAULT_STORE_DIR)))
    ollama_host: str = field(default_factory=lambda: os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434"))
    llm_model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "qwen3:4b"))
    collection_name: str = "ml_books"
    embedding_model: str = "BAAI/bge-m3"
    top_k: int = 4

    def __post_init__(self):
        nb = _load_notebook_config(self.vector_store_dir)
        # The embedding model MUST match the one that built the store.
        self.embedding_model = os.getenv("EMBEDDING_MODEL", nb.get("embedding_model", "BAAI/bge-m3"))
        self.collection_name = nb.get("collection_name", "ml_books")
        self.top_k = int(os.getenv("TOP_K", nb.get("top_k", 4)))


settings = Settings()