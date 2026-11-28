"""FastAPI backend for the RAG ML course assistant.

Run:  uvicorn src.api.main:app --reload
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.api.routes.query import router as query_router
from src.api.schemas import HealthResponse
from src.core.config import settings
from src.core.logging import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def create_app(rag=None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if rag is not None:
            app.state.rag = rag
        else:
            from src.rag.service import RAGService
            app.state.rag = RAGService()
        logger.info("backend up: store=%s llm=%s", settings.vector_store_dir, settings.llm_model)
        yield

    app = FastAPI(title="RAG ML Course Assistant", version="1.0.0", lifespan=lifespan)

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        chunks = 0
        try:
            from src.rag.store import get_collection
            chunks = get_collection().count()
        except Exception:
            logger.warning("vector store not reachable yet")
        return HealthResponse(
            status="ok",
            chunks=chunks,
            embedding_model=settings.embedding_model,
            llm_model=settings.llm_model,
        )

    app.include_router(query_router)
    return app


app = create_app()