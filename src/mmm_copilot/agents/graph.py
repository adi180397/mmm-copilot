"""Assemble the LangGraph: START -> router -> (sql_tool | mmm_tool | rag_tool | answer) -> answer -> END."""
from langgraph.graph import END, START, StateGraph
from .nodes import make_nodes
from .state import AgentState
from ..tools.mmm_tools import RESULTS_PATH


def build_graph(llm, db_path: str, mmm_results_path=RESULTS_PATH, retriever=None):
    router, sql_tool, mmm_tool, rag_tool, answer = make_nodes(llm, db_path, mmm_results_path, retriever)
    g = StateGraph(AgentState)
    g.add_node("router", router)
    g.add_node("sql_tool", sql_tool)
    g.add_node("mmm_tool", mmm_tool)
    g.add_node("rag_tool", rag_tool)
    g.add_node("answer", answer)

    g.add_edge(START, "router")
    g.add_conditional_edges("router", lambda s: s["route"],
                            {"sql": "sql_tool", "mmm": "mmm_tool", "rag": "rag_tool", "unsupported": "answer"})
    g.add_edge("sql_tool", "answer")
    g.add_edge("mmm_tool", "answer")
    g.add_edge("rag_tool", "answer")
    g.add_edge("answer", END)
    return g.compile()