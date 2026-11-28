"""API tests: happy path with a stubbed RAG service, and 422 on an invalid request."""
from fastapi.testclient import TestClient

from src.api.main import create_app


class FakeRAG:
    def answer(self, question, top_k=None):
        return {
            "answer": f"stub answer to: {question}",
            "sources": [{
                "book": "ISLP",
                "page_start": 10,
                "page_end": 11,
                "section": "1.1 LMS algorithm",
                "similarity": 0.9,
                "snippet": "Least mean squares update rule...",
            }],
        }


def make_client():
    return TestClient(create_app(rag=FakeRAG()))


def test_query_happy_path():
    with make_client() as client:
        r = client.post("/query", json={"question": "What is ridge regression?"})
    assert r.status_code == 200
    body = r.json()
    assert body["answer"].startswith("stub answer")
    assert body["sources"][0]["book"] == "ISLP"
    assert body["sources"][0]["page_start"] == 10


def test_query_missing_question_returns_422():
    with make_client() as client:
        assert client.post("/query", json={}).status_code == 422
        assert client.post("/query", json={"question": ""}).status_code == 422