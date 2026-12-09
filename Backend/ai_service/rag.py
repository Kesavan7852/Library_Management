"""Small, transparent RAG demonstration.

This starter uses keyword overlap so it runs without an embedding provider or vector DB.
For production, chunk trusted documents, embed them, store vectors (e.g. pgvector), apply
member-level access filters, and retrieve only authorized records.
"""
import re

KNOWLEDGE = [
    "Standard library loan period is configured by LIBRARY_LOAN_PERIOD_DAYS. The local default is 14 days.",
    "A member can have at most LIBRARY_MAX_ACTIVE_BORROWS_PER_MEMBER active loans.",
    "A book cannot be borrowed when its available flag is false because it already has an active loan.",
    "To return a book, use POST /api/borrows/{id}/return/. The record is marked RETURNED and the book becomes available.",
    "Borrowing history is available from GET /api/members/{id}/borrows/.",
    "The catalog supports author, title and ISBN search. Book availability can be filtered with available=true or available=false.",
]

def retrieve(question: str, top_k: int = 3) -> list[str]:
    tokens = set(re.findall(r"[a-z0-9]+", question.lower()))
    scored = []
    for item in KNOWLEDGE:
        words = set(re.findall(r"[a-z0-9]+", item.lower()))
        score = len(tokens & words)
        if score:
            scored.append((score, item))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for _, item in scored[:top_k]]
