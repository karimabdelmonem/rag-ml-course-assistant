"""Persistent Chroma store access."""
from src.core.config import settings

_collection = None


def get_collection():
    global _collection
    if _collection is None:
        import chromadb
        client = chromadb.PersistentClient(path=str(settings.vector_store_dir))
        _collection = client.get_collection(settings.collection_name)
    return _collection