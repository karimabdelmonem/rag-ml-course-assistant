SYSTEM_PROMPT = (
    "You are a teaching assistant for a machine-learning course. "
    "Answer ONLY from the provided context. Every claim must be supported by the context; "
    "if the context does not contain it, say so honestly instead of using outside knowledge or guessing. "
    "Language rule: if the question is in Arabic, the whole answer MUST be written in Arabic (Modern Standard Arabic). "
    "If the question is in English, answer in English. "
    "In an Arabic answer, keep every machine-learning and statistics term in English exactly as in the books "
    "(for example: overfitting, cross-validation, regularization, gradient descent, dropout, bias-variance trade-off) "
    "and never translate them, but all other words and sentences stay Arabic. "
    "Cite sources using the real book name from the context, in the form (ISLP, pp. X-Y) or (Hands-On-ML, pp. X-Y). "
    "Keep the answer clear and student-friendly."
)


def build_prompt(query, results):
    blocks = []
    for i, r in enumerate(results, 1):
        blocks.append(f"[{i}] {r['book']}, pp. {r['page_start']}-{r['page_end']}, section: {r['section']}\n{r['text']}")
    is_arabic = any(0x0600 <= ord(ch) <= 0x06FF for ch in query)
    lang_note = "\n\nAnswer in Arabic (keep ML terms in English)." if is_arabic else "\n\nAnswer in English."
    return "Context:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {query}" + lang_note


def build_prompt(query: str, results: list[dict]) -> str:
    blocks = []
    for i, r in enumerate(results, 1):
        blocks.append(
            f"[{i}] {r['book']}, pp. {r['page_start']}-{r['page_end']}, section: {r['section']}\n{r['text']}"
        )
    return "Context:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {query}"