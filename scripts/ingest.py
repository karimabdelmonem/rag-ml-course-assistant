"""Build (or rebuild) the vector store from the PDFs in data/raw/.

Usage:
    python scripts/ingest.py
    python scripts/ingest.py --book ISLP=data/raw/ISLP.pdf --book Hands-On-ML=data/raw/HandsOnML.pdf
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.core.config import settings
from src.core.logging import setup_logging
from src.ingestion.pipeline import run_ingestion

DEFAULT_BOOKS = {
    "ISLP": "data/raw/ISLP.pdf",
    "Hands-On-ML": "data/raw/HandsOnML.pdf",
}


def main():
    setup_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument("--book", action="append", default=[],
                        help="NAME=PATH, repeatable. Defaults to the two course books.")
    parser.add_argument("--store-dir", default=str(settings.vector_store_dir))
    parser.add_argument("--llm-model", default="qwen3:8b", help="Recorded in config.json (informational).")
    args = parser.parse_args()

    books = dict(b.split("=", 1) for b in args.book) if args.book else DEFAULT_BOOKS
    for name, path in books.items():
        if not Path(path).exists():
            sys.exit(f"MISSING {name}: {path}")
    result = run_ingestion(books, args.store_dir, llm_model=args.llm_model)
    print(f"Done: {result['num_chunks']} chunks -> {args.store_dir}")


if __name__ == "__main__":
    main()