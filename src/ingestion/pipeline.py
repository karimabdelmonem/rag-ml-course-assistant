"""End-to-end ingestion: PDFs -> chunks -> BGE-M3 embeddings -> persistent Chroma store + config.json."""
import datetime
import json
import logging
from pathlib import Path

from src.ingestion.chunker import chunk_book
from src.ingestion.loader import load_book

logger = logging.getLogger(__name__)


def run_ingestion(books: dict, store_dir: str, embedding_model: str = "BAAI/bge-m3",
                  llm_model: str = "qwen3:8b", chunk_words: int = 600,
                  overlap_words: int = 75, top_k: int = 4, batch_size: int = 64) -> dict:
    import chromadb
    from sentence_transformers import SentenceTransformer

    all_chunks, stats = [], []
    for name, path in books.items():
        pages, s = load_book(path, name)
        stats.append(s)
        book_chunks = chunk_book(pages, name, chunk_words, overlap_words)
        all_chunks.extend(book_chunks)
        logger.info("%s: %d pages -> %d chunks (%d flagged pages)", name, s["pages"], len(book_chunks), len(s["empty_pages"]))

    model = SentenceTransformer(embedding_model)
    Path(store_dir).mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=store_dir)
    collection = client.get_or_create_collection("ml_books", metadata={"hnsw:space": "cosine"})

    for start in range(0, len(all_chunks), batch_size):
        batch = all_chunks[start:start + batch_size]
        emb = model.encode([c["text"] for c in batch], normalize_embeddings=True, batch_size=32, show_progress_bar=False).tolist()
        collection.upsert(
            ids=[c["id"] for c in batch],
            embeddings=emb,
            documents=[c["text"] for c in batch],
            metadatas=[{"book": c["book"], "page_start": c["page_start"],
                        "page_end": c["page_end"], "section": c["section"] or ""} for c in batch],
        )
        logger.info("stored %d/%d", min(start + batch_size, len(all_chunks)), len(all_chunks))

    config = {
        "embedding_model": embedding_model,
        "llm_model": llm_model,
        "collection_name": "ml_books",
        "chunk_words": chunk_words,
        "chunk_overlap_words": overlap_words,
        "top_k": top_k,
        "books": list(books.keys()),
        "num_chunks": collection.count(),
        "created": datetime.date.today().isoformat(),
    }
    (Path(store_dir).parent / "config.json").write_text(json.dumps(config, indent=2, ensure_ascii=False))
    return {"stats": stats, "num_chunks": collection.count(), "config": config}