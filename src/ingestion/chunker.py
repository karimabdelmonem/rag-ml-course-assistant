"""Paragraph-aware chunking with overlap. Same logic as notebooks/rag_pipeline.ipynb."""


def chunk_book(pages, book_name, chunk_words=600, overlap_words=75):
    paras = []
    for p in pages:
        import re
        for para in re.split(r"\n\s*\n", p["text"]):
            para = para.strip()
            if para:
                paras.append((para, p["page"], p["section"]))
    chunks, buf, buf_words, start_page, section = [], [], 0, None, None

    def flush(end_page):
        nonlocal buf, buf_words, start_page, section
        chunks.append({
            "id": f"{book_name}-{len(chunks) + 1}",
            "text": "\n\n".join(buf),
            "book": book_name,
            "page_start": start_page,
            "page_end": end_page,
            "section": section,
        })
        tail = " ".join(" ".join(buf).split()[-overlap_words:])
        buf, buf_words = [tail], len(tail.split())

    for para, page, sec in paras:
        w = len(para.split())
        if buf and buf_words + w > chunk_words:
            flush(page)
            start_page, section = page, sec
        elif not buf:
            start_page, section = page, sec
        buf.append(para)
        buf_words += w
    if buf:
        flush(pages[-1]["page"] if pages else None)
    return chunks