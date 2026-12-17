"""Shared state passed between nodes. Add fields here as new nodes are added."""
from typing import Literal, Optional, TypedDict


class AgentState(TypedDict, total=False):
    question: str
    route: Literal["sql", "mmm", "rag", "unsupported"]
    sql: Optional[str]
    rows: Optional[list]
    mmm_summary: Optional[str]
    rag_context: Optional[str]
    sources: Optional[list]
    error: Optional[str]
    attempts: int
    answer: str
    review_sql: bool
    rejected: bool