"""RAG tool helpers: turn retrieved passages into prompt text and into a list the UI can show."""
from ..rag.retriever import Passage


def format_context(passages: list[Passage]) -> str:
    return "\n\n".join(f"[{i}] {p.title}" + (f" > {p.heading}" if p.heading else "") + f"\n{p.text}"
                       for i, p in enumerate(passages, start=1))


def sources_for_ui(passages: list[Passage]) -> list[dict]:
    return [{"n": i, "title": p.title, "heading": p.heading, "url": p.source,
             "score": None if p.score is None else round(p.score, 3)} for i, p in enumerate(passages, start=1)]