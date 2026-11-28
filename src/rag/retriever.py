from src.rag.embeddings import embed_texts
from src.rag.store import get_collection


def retrieve(query: str, k: int) -> list[dict]:
    qe = embed_texts([query])
    r = get_collection().query(query_embeddings=qe, n_results=k)
    out = []
    for doc, meta, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0]):
        out.append({
            "text": doc,
            "book": meta["book"],
            "page_start": meta["page_start"],
            "page_end": meta["page_end"],
            "section": meta.get("section") or "",
            "similarity": round(1 - dist, 3),
        })
    return out