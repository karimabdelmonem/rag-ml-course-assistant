"""PDF loading + inspection. Same logic as notebooks/rag_pipeline.ipynb."""
import re

from pypdf import PdfReader

MIN_PAGE_CHARS = 50
HEADING_RE = re.compile(r"^\d+(?:\.\d+){0,2}\s+[A-Z\u00C0-\u00DE][^\n]{2,80}$")
CHAPTER_RE = re.compile(r"^(chapter|part)\s+[ivx0-9]+$", re.IGNORECASE)


def load_book(path: str, book_name: str):
    """Read one PDF. Returns (pages, stats); each page carries its detected section heading."""
    reader = PdfReader(path)
    pages, stats = [], {"book": book_name, "pages": len(reader.pages), "empty_pages": []}
    last_section = None
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        text = re.sub(r"[ \t]+", " ", text).strip()
        if len(text) < MIN_PAGE_CHARS:
            stats["empty_pages"].append(i)
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        for j, line in enumerate(lines):
            is_toc = bool(re.search(r"\.\s?\.", line) or re.search(r"\s\d{1,4}$", line))
            if not is_toc and HEADING_RE.match(line) and len(line.split()) <= 12:
                last_section = line
                break
            if CHAPTER_RE.match(line) and j + 1 < len(lines):
                last_section = f"{line}: {lines[j + 1]}"
                break
        pages.append({"page": i, "text": text, "section": last_section})
    return pages, stats