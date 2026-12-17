"""Node functions. Each takes the state and returns only the fields it changes."""
import re
from .prompts import (ANSWER_PROMPT, MMM_ANSWER_PROMPT, NO_DOCS_MESSAGE, PREVIOUS_ATTEMPT, RAG_ANSWER_PROMPT,
                      ROUTER_PROMPT, SQL_PROMPT, UNSUPPORTED_MESSAGE)
from .state import AgentState
from ..tools.mmm_tools import RESULTS_PATH, load_results, summarize
from ..tools.rag_tools import format_context, sources_for_ui
from ..tools.sql_tools import get_schema, run_query
from ..utils.logger import get_logger
from langgraph.types import interrupt
log = get_logger(__name__)

MAX_SQL_ATTEMPTS = 3

# text function extract the AI messages as response.content
def _text(msg) -> str:
    return msg.content if isinstance(msg.content, str) else str(msg.content)  

# this function is helpful in removing the extra labels from the LLM generated SQL scripts
def _strip_fences(sql: str) -> str:
    return re.sub(r"^```(?:sql)?|```$", "", sql.strip(), flags=re.I | re.M).strip()


def make_nodes(llm, db_path: str, mmm_results_path=RESULTS_PATH, retriever=None):
    
    # this function decides the next conditional node to be executed ....
    def router(state: AgentState) -> dict:
        reply = _text(llm.invoke(ROUTER_PROMPT.format(question=state["question"]))).strip().lower()
        route = next((r for r in ("sql", "mmm", "rag") if reply.startswith(r)), "unsupported")
        log.info("router: route=%s | question=%r", route, state["question"])
        return {"route": route}

    def sql_tool(state: AgentState) -> dict:
        schema = get_schema(db_path)
        sql, error = None, None
        for attempt in range(1, MAX_SQL_ATTEMPTS + 1):
            if attempt == 1 and state.get("sql"):
                sql = state["sql"] 
            previous = PREVIOUS_ATTEMPT.format(sql=sql, error=error) if error else ""
            sql = _strip_fences(_text(llm.invoke(
                SQL_PROMPT.format(schema=schema, previous=previous, question=state["question"]))))
            try:
                rows = run_query(db_path, sql)
                log.info("sql_tool: ok | attempts=%d | rows=%d", attempt, len(rows))
                return {"sql": sql, "rows": rows, "error": None, "attempts": attempt}
            except Exception as e:  # unsafe query or SQLite error -> feed back to the LLM
                error = str(e)
                log.warning("sql_tool: attempt %d failed | error=%s | sql=%r", attempt, error, sql)
        log.error("sql_tool: gave up after %d attempts | last error=%s", MAX_SQL_ATTEMPTS, error)
        return {"sql": sql, "rows": None, "error": error, "attempts": MAX_SQL_ATTEMPTS}
    
    def sql_draft(state: AgentState) -> dict:
        """Write the query but do NOT run it yet (so a human can look at it first)."""
        draft = _strip_fences(_text(llm.invoke(
            SQL_PROMPT.format(schema=get_schema(db_path), previous="", question=state["question"]))))
        log.info("sql_draft: %r", draft)
        return {"sql": draft}

    def sql_review(state: AgentState) -> dict:
        """Pause until a person approves, edits or rejects the query.
        No LLM calls in here: on resume LangGraph re-runs this node from its first line."""
        decision = interrupt({"type": "sql_review", "question": state["question"], "sql": state["sql"]})
        action = decision.get("action")
        log.info("sql_review: %s", action)
        if action == "reject":
            return {"rejected": True}
        if action == "edit" and (decision.get("sql") or "").strip():
            return {"sql": decision["sql"].strip()}      # still has to pass the SQL guard in sql_tool
        return {}
    
    def mmm_tool(state: AgentState) -> dict:
        try:
            summary = summarize(load_results(mmm_results_path))
        except FileNotFoundError as e:
            log.error("mmm_tool: %s", e)
            return {"mmm_summary": None, "error": str(e)}
        log.info("mmm_tool: results loaded")
        return {"mmm_summary": summary, "error": None}

    def rag_tool(state: AgentState) -> dict:
        try:
            if retriever is not None:
                active = retriever
            else:                                   # real retriever is created on first use, so the app
                from ..rag.retriever import load_default_retriever    # still starts without RAG installed
                active = load_default_retriever()
            passages = active.retrieve(state["question"])
        except Exception as e:                      # missing index, missing packages, model download failure...
            log.error("rag_tool: %s: %s", type(e).__name__, e)
            return {"rag_context": None, "sources": [], "error": f"{type(e).__name__}: {e}"}
        log.info("rag_tool: %d passages kept | scores=%s", len(passages), [p.score for p in passages])
        return {"rag_context": format_context(passages), "sources": sources_for_ui(passages), "error": None}

    def answer(state: AgentState) -> dict:
        route = state.get("route")
        
        if state.get("rejected"):
            return {"answer": "Okay, I did not run that query."}
        
        if route not in ("sql", "mmm", "rag"):
            return {"answer": UNSUPPORTED_MESSAGE}
        if route == "rag":
            if state.get("error"):
                return {"answer": f"I couldn't search the documentation. {state['error']}"}
            if not state.get("sources"):            # nothing relevant found: refuse instead of guessing
                return {"answer": NO_DOCS_MESSAGE}
            prompt = RAG_ANSWER_PROMPT.format(question=state["question"], context=state["rag_context"])
            return {"answer": _text(llm.invoke(prompt)).strip()}
        if route == "mmm":
            if state.get("error"):
                return {"answer": f"I couldn't load the model results. {state['error']}"}
            prompt = MMM_ANSWER_PROMPT.format(question=state["question"], summary=state["mmm_summary"])
            return {"answer": _text(llm.invoke(prompt)).strip()}
        if state.get("error"):
            return {"answer": f"I couldn't get a valid result after {state['attempts']} attempts. "
                              f"Last error: {state['error']}"}
        prompt = ANSWER_PROMPT.format(question=state["question"], sql=state["sql"], rows=state["rows"])
        return {"answer": _text(llm.invoke(prompt)).strip()}

    return {"router": router, "sql_draft": sql_draft, "sql_review": sql_review, "sql_tool": sql_tool,
            "mmm_tool": mmm_tool, "rag_tool": rag_tool, "answer": answer}