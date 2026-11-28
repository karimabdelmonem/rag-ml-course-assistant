"""Lazy singleton for the embedding model (must match the model that built the store)."""
from src.core.config import settings

_model = None


def get_embed_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(settings.embedding_model)
    return _model


def embed_texts(texts):
    return get_embed_model().encode(texts, normalize_embeddings=True).tolist()