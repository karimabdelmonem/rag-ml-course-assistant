import ollama

from src.core.config import settings
from src.rag.prompts import SYSTEM_PROMPT, build_prompt


def generate(query: str, results: list[dict]) -> str:
    client = ollama.Client(host=settings.ollama_host, timeout=600)
    resp = client.chat(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(query, results)},
        ],
        options={"num_ctx": 4096, "num_predict": 2500},
    )
    return resp["message"]["content"]