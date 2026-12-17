"""Assemble the LangGraph.
router -> sql_tool | mmm_tool | rag_tool | answer;   with review on: router -> sql_draft -> sql_review -> sql_tool"""
from langgraph.graph import END, START, StateGraph
from .nodes import make_nodes
from .state import AgentState
from ..tools.mmm_tools import RESULTS_PATH


def after_router(state: AgentState) -> str:
    """With 'review SQL' switched on, an SQL question goes through the draft + human review steps first."""
    if state["route"] == "sql" and state.get("review_sql"):
        return "sql_draft"
    return state["route"]


def after_review(state: AgentState) -> str:
    return "answer" if state.get("rejected") else "sql_tool"


def build_graph(llm, db_path: str, mmm_results_path=RESULTS_PATH, retriever=None, checkpointer=None):
    n = make_nodes(llm, db_path, mmm_results_path, retriever)
    g = StateGraph(AgentState)
    for name, fn in n.items():
        g.add_node(name, fn)

    g.add_edge(START, "router")
    g.add_conditional_edges("router", after_router, {
        "sql": "sql_tool", "sql_draft": "sql_draft", "mmm": "mmm_tool", "rag": "rag_tool", "unsupported": "answer"})
    g.add_edge("sql_draft", "sql_review")
    g.add_conditional_edges("sql_review", after_review, {"sql_tool": "sql_tool", "answer": "answer"})
    for name in ("sql_tool", "mmm_tool", "rag_tool"):
        g.add_edge(name, "answer")
    g.add_edge("answer", END)
    return g.compile(checkpointer=checkpointer)     # a checkpointer is what lets the graph pause and resume