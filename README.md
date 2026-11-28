# RAG-Powered ML Course Assistant

ITI Level 2 Summer Training — Graduation Project (Core Track).

A retrieval-augmented assistant over two machine-learning textbooks — *An Introduction to Statistical Learning (Python edition)* and *Hands-On Machine Learning (3rd ed.)*. Ask a question in Arabic or English; the answer is generated only from the books, with page-level citations.

## Architecture

```
PDF books --> ingestion (pypdf -> section-aware chunking -> BGE-M3 embeddings -> Chroma)
                                                     |
question --> FastAPI /query --> retrieve top-k (BGE-M3, cosine) --> prompt + citations --> Ollama (qwen3) --> answer + sources
                                                     ^
Streamlit UI ----------------------------------------+ (API_BASE_URL)
```

- **Embedding model:** `BAAI/bge-m3` (multilingual, 1024-dim) — the same model embeds the books and the questions.
- **Vector store:** Chroma, persistent, cosine distance, with book/page/section metadata per chunk.
- **LLM:** Ollama `qwen3:8b` in the Colab notebook (build/eval), `qwen3:4b-instruct` on a laptop for the demo. Switch via `LLM_MODEL`.
- **Chunking:** 600 words (~800 tokens), 75-word overlap, paragraph-aware; see the notebook for the full justification and evaluation.

## Repo layout

```
src/core/        settings, logging
src/ingestion/   PDF loader, chunker, ingestion pipeline
src/rag/         embeddings, Chroma store, retriever, prompts, generator, RAGService
src/api/         FastAPI app (/health, /query), schemas
ui/              Streamlit chat (sources in an expandable element)
scripts/ingest.py  one-shot vector-store builder
notebooks/       rag_pipeline.ipynb (build + evaluation report)
evaluation/      bilingual eval questions + results CSV
tests/           API tests
```

## Setup

1. **Prereqs:** Python 3.10+, [Ollama](https://ollama.com), then `ollama pull qwen3:4b-instruct`.
2. **Install:** `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
3. **Books (not committed — copyrighted):** put `ISLP.pdf` and `HandsOnML.pdf` in `data/raw/`.
4. **Build the store:** either run `notebooks/rag_pipeline.ipynb` on Colab (recommended, uses GPU) and copy `backend/data/` from Drive into `data/`, or run locally: `python scripts/ingest.py`
5. **Backend:** `LLM_MODEL=qwen3:4b-instruct uvicorn src.api.main:app` → http://localhost:8000/docs
   (Windows PowerShell: `$env:LLM_MODEL="qwen3:4b-instruct"` then `uvicorn src.api.main:app`)
6. **UI:** `cd ui && pip install -r requirements.txt && API_BASE_URL=http://localhost:8000 streamlit run app.py`

Or with Docker (Ollama stays on the host): `docker compose up --build`

## API

- `GET /health` → status, chunk count, active models
- `POST /query` with `{"question": "...", "top_k": 4?}` → `{"answer": "...", "sources": [{book, page_start, page_end, section, similarity, snippet}]}`

## Evaluation

12 bilingual questions (6 EN / 6 AR) with retrieved source, answer, and correctness review — see `notebooks/rag_pipeline.ipynb` section 2.6 and `evaluation/eval_results.csv`.

On the laptop, one answer takes about 2 minutes (4B model, partly on CPU).

## Tests

`pytest tests/` — happy-path `/query` (stubbed RAG) and 422 validation.

## Screenshots

*(add after recording: Streamlit chat in English, same question in Arabic, /docs page, then delete this line)*