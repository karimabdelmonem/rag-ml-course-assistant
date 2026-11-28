import os

import httpx

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def health() -> dict:
    r = httpx.get(f"{API_BASE_URL}/health", timeout=10)
    r.raise_for_status()
    return r.json()


def query(question: str, top_k: int | None = None) -> dict:
    payload = {"question": question}
    if top_k:
        payload["top_k"] = top_k
    r = httpx.post(f"{API_BASE_URL}/query", json=payload, timeout=300)
    r.raise_for_status()
    return r.json()