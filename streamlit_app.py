"""Streamlit chat UI for MMM Copilot.   Run from the project root:  streamlit run app/streamlit_app.py"""
import pandas as pd
import streamlit as st

from mmm_copilot.agents.graph import build_graph
from mmm_copilot.data.config import ROOT
from mmm_copilot.llm import get_llm

DB_PATH = ROOT / "data" / "processed" / "mmm.db"
RESULTS_PATH = ROOT / "artifacts" / "mmm" / "results.json"

EXAMPLES = [
    "Which channel had the highest total spend?",
    "What were total sales in each year?",
    "Which promotion type had the highest average sales?",
    "What is adstock?",
]

st.set_page_config(page_title="MMM Copilot", page_icon="📊")
st.title("📊 MMM Copilot")
st.caption("Ask questions about weekly sales and media spend.")


@st.cache_resource
def load_agent():
    """Build the LangGraph agent once and reuse it across reruns."""
    return build_graph(get_llm(), str(DB_PATH),RESULTS_PATH)


def show_details(sql, rows):
    """Show the SQL used and the returned rows under an answer."""
    if sql:
        with st.expander("SQL used"):
            st.code(sql, language="sql")
    if rows:
        with st.expander(f"Data returned ({len(rows)} rows)"):
            st.dataframe(pd.DataFrame(rows), width="stretch")


# ---- startup checks: show a clear message instead of a crash ----
if not DB_PATH.exists():
    st.error(f"Database not found at {DB_PATH}. Run: python scripts/build_db.py")
    st.stop()
try:
    agent = load_agent()
except Exception as e:
    st.error(f"Could not start the agent: {e}")
    st.stop()

# ---- sidebar ----
with st.sidebar:
    st.subheader("Try an example")
    for q in EXAMPLES:
        st.button(q, key=f"ex_{q}", on_click=lambda q=q: st.session_state.update(pending=q))
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

# ---- chat history ----
if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant":
            show_details(m.get("sql"), m.get("rows"))

# ---- new question (typed, or clicked from the sidebar) ----
question = st.chat_input("Ask a question about your marketing data")
if question is None:
    question = st.session_state.pop("pending", None)

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                out = agent.invoke({"question": question})
                reply = {"role": "assistant", "content": out["answer"],
                         "sql": out.get("sql"), "rows": out.get("rows")}
            except Exception as e:  # e.g. rate limit or network error
                reply = {"role": "assistant", "content": f"Sorry, something went wrong: {e}"}
        st.markdown(reply["content"])
        show_details(reply.get("sql"), reply.get("rows"))
    st.session_state.messages.append(reply)