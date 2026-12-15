"""Node functions. Each takes the state and returns only the fields it changes."""
import re
from mmm_copilot.agents.prompts import (ANSWER_PROMPT, PREVIOUS_ATTEMPT, ROUTER_PROMPT, SQL_PROMPT,
                      UNSUPPORTED_MESSAGE)
from mmm_copilot.agents.state import AgentState
from mmm_copilot.tools.sql_tools import get_schema, run_query
from mmm_copilot.tools.mmm_tools import load_results,summarize,RESULTS_PATH
from mmm_copilot.agents.prompts import MMM_ANSWER_PROMPT
from mmm_copilot.utils.logger import get_logger
log=get_logger(__name__)
MAX_SQL_ATTEMPTS = 3


def _text(msg) -> str:
    return msg.content if isinstance(msg.content, str) else str(msg.content)


def _strip_fences(sql: str) -> str:
    return re.sub(r"^```(?:sql)?|```$", "", sql.strip(), flags=re.I | re.M).strip()


def make_nodes(llm, db_path: str,mmm_results_path=RESULTS_PATH):
    def router(state: AgentState) -> dict:
        reply = _text(llm.invoke(ROUTER_PROMPT.format(question=state["question"]))).strip().lower()
        route = next((r for r in ("sql", "mmm") if reply.startswith(r)), "unsupported")
        return {"route":route}

    def sql_tool(state: AgentState) -> dict:
        schema = get_schema(db_path)
        sql, error = None, None
        for attempt in range(1, MAX_SQL_ATTEMPTS + 1):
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
        return {"sql": sql, "rows": None, "error": error, "attempts": MAX_SQL_ATTEMPTS}
        log.error("sql_tool: gave up after %d attempts | last error=%s", MAX_SQL_ATTEMPTS, error)
    
    def mmm_tool(state: AgentState) -> dict:
        try:
            summary = summarize(load_results(mmm_results_path))
        except FileNotFoundError as e:
            log.error("mmm_tool: %s", e)
            return {"mmm_summary": None, "error": str(e)}
        log.info("mmm_tool: results loaded")
        return {"mmm_summary": summary, "error": None}   
        
        
    def answer(state: AgentState) -> dict:
        
        route = state.get("route")
        if route not in ("sql", "mmm"):
            return {"answer": UNSUPPORTED_MESSAGE}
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

    return router, sql_tool, mmm_tool,answer