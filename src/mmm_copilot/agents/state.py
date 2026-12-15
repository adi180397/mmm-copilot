"""Shared state passed between nodes. Add fields here as new nodes are added."""
from typing import Literal, Optional, TypedDict


class AgentState(TypedDict, total=False):
    question: str
    route: Literal["sql","mmm" "unsupported"]
    sql: Optional[str]
    rows: Optional[list]
    error: Optional[str]
    attempts: int
    answer: str
    mmm_summary: Optional[str]
    

