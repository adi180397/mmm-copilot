"""Node functions. Each takes the state and returns only the fields it changes."""
import re
from mmm_copilot.agents.prompts import (ANSWER_PROMPT, PREVIOUS_ATTEMPT, ROUTER_PROMPT, SQL_PROMPT,
                      UNSUPPORTED_MESSAGE)
from mmm_copilot.agents.state import AgentState
from mmm_copilot.tools.sql_tools import get_schema, run_query

MAX_SQL_ATTEMPTS = 3


def _text(msg) -> str:
    return msg.content if isinstance(msg.content, str) else str(msg.content)


def _strip_fences(sql: str) -> str:
    return re.sub(r"^```(?:sql)?|```$", "", sql.strip(), flags=re.I | re.M).strip()


def make_nodes(llm, db_path: str):
    def router(state: AgentState) -> dict:
        reply = _text(llm.invoke(ROUTER_PROMPT.format(question=state["question"]))).strip().lower()
        return {"route": "sql" if reply.startswith("sql") else "unsupported"}

    def sql_tool(state: AgentState) -> dict:
        schema = get_schema(db_path)
        sql, error = None, None
        for attempt in range(1, MAX_SQL_ATTEMPTS + 1):
            previous = PREVIOUS_ATTEMPT.format(sql=sql, error=error) if error else ""
            sql = _strip_fences(_text(llm.invoke(
                SQL_PROMPT.format(schema=schema, previous=previous, question=state["question"]))))
            try:
                rows = run_query(db_path, sql)
                return {"sql": sql, "rows": rows, "error": None, "attempts": attempt}
            except Exception as e:  # unsafe query or SQLite error -> feed back to the LLM
                error = str(e)
        return {"sql": sql, "rows": None, "error": error, "attempts": MAX_SQL_ATTEMPTS}

    def answer(state: AgentState) -> dict:
        if state.get("route") != "sql":
            return {"answer": UNSUPPORTED_MESSAGE}
        if state.get("error"):
            return {"answer": f"I couldn't get a valid result after {state['attempts']} attempts. "
                              f"Last error: {state['error']}"}
        prompt = ANSWER_PROMPT.format(question=state["question"], sql=state["sql"], rows=state["rows"])
        return {"answer": _text(llm.invoke(prompt)).strip()}

    return router, sql_tool, answer