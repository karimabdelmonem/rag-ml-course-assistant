"""RAGService: one place the API talks to. Retrieval + generation with citations."""
from src.rag.generator import generate
from src.rag.retriever import retrieve


class RAGService:
    def answer(self, question: str, top_k: int | None = None) -> dict:
        from src.core.config import settings
        k = top_k or settings.top_k
        results = retrieve(question, k)
        answer = generate(question, results)
        return {
            "answer": answer,
            "sources": [
                {
                    "book": r["book"],
                    "page_start": r["page_start"],
                    "page_end": r["page_end"],
                    "section": r["section"],
                    "similarity": r["similarity"],
                    "snippet": r["text"][:300],
                }
                for r in results
            ],
        }