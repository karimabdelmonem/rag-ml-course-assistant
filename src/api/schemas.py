from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=4000)
    top_k: int | None = Field(default=None, ge=1, le=20)


class Source(BaseModel):
    book: str
    page_start: int
    page_end: int
    section: str = ""
    similarity: float
    snippet: str = ""


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]


class HealthResponse(BaseModel):
    status: str
    chunks: int
    embedding_model: str
    llm_model: str