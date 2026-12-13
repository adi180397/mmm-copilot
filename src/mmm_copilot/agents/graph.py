"""Assemble the LangGraph: START -> router -> (sql_tool | answer) -> answer -> END."""
from langgraph.graph import END, START, StateGraph
from .nodes import make_nodes
from .state import AgentState


def build_graph(llm, db_path: str):
    router, sql_tool, answer = make_nodes(llm, db_path)
    g = StateGraph(AgentState)
    g.add_node("router", router)
    g.add_node("sql_tool", sql_tool)
    g.add_node("answer", answer)

    g.add_edge(START, "router")
    g.add_conditional_edges("router", lambda s: s["route"],
                            {"sql": "sql_tool", "unsupported": "answer"})
    g.add_edge("sql_tool", "answer")
    g.add_edge("answer", END)
    return g.compile()