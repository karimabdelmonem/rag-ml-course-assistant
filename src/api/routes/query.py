from fastapi import APIRouter, Request

from src.api.schemas import QueryRequest, QueryResponse

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
def query(body: QueryRequest, request: Request) -> QueryResponse:
    rag = request.app.state.rag
    result = rag.answer(body.question, body.top_k)
    return QueryResponse(**result)