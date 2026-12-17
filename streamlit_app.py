"""Streamlit chat UI for MMM Copilot.   Run from the project root:  streamlit run app/streamlit_app.py"""
import pandas as pd
import streamlit as st

from mmm_copilot.agents.graph import build_graph
from mmm_copilot.data.config import ROOT
from mmm_copilot.llm import get_llm
from mmm_copilot.tools.mmm_tools import load_results
import uuid
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

DB_PATH = ROOT / "data" / "processed" / "mmm.db"

EXAMPLES = [
    "Which channel had the highest total spend?",
    "What were total sales in each year?",
    "Which promotion type had the highest average sales?",
    "Which channel has the best ROI?",
    "Which channels have strong diminishing returns?",
    "How accurate is the model?",
    "What is adstock?",
]

ROUTE_LABELS = {
    "sql": "Answered from the data (SQL)",
    "mmm": "Answered from the marketing mix model results",
    "rag": "Answered from the documentation (RAG)",
    "unsupported": "Outside what I can do yet",
}

st.set_page_config(page_title="MMM Copilot", page_icon="📊")
st.title("📊 MMM Copilot")
st.caption("Ask about weekly sales and media spend, or about what the marketing mix model found.")


@st.cache_resource
def load_agent():
    """Build the LangGraph agent once and reuse it across reruns."""
    return build_graph(get_llm(), str(DB_PATH), checkpointer=InMemorySaver())

def show_details(m: dict):
    """Under an answer: which route was used, the model results used, the SQL, and the rows."""
    if m.get("route") in ROUTE_LABELS:
        st.caption(ROUTE_LABELS[m["route"]])
        
    if m.get("mmm_summary"):
        with st.expander("Model results used"):
            st.text(m["mmm_summary"])
    
    if m.get("sources"):
        with st.expander("Sources"):
            for s in m["sources"]:
                label = s["title"] + (f" > {s['heading']}" if s["heading"] else "")
                link = f"[{label}]({s['url']})" if str(s["url"]).startswith("http") else f"{label} ({s['url']})"
                relevance = f" · relevance {s['score']}" if s.get("score") is not None else ""
                st.markdown(f"**[{s['n']}]** {link}{relevance}")
            
    
    if m.get("sql"):
        with st.expander("SQL used"):
            st.code(m["sql"], language="sql")
    if m.get("rows"):
        with st.expander(f"Data returned ({len(m['rows'])} rows)"):
            st.dataframe(pd.DataFrame(m["rows"]), width="stretch")


def show_model_status():
    """Sidebar panel: how good is the saved MMM? (reads artifacts/mmm/results.json)"""
    st.subheader("Marketing mix model")
    try:
        model = load_results()["model"]
    except FileNotFoundError:
        st.warning("No MMM results yet. Run `python scripts/train_mmm.py` to enable model questions.")
        return
    trained = model["trained_on"]
    st.caption(f"Trained on {trained['weeks']} weeks ({trained['start']} to {trained['end']})")
    metrics, diag = model.get("metrics", {}), model.get("diagnostics", {})
    if "holdout_r2" in metrics:
        st.caption(f"Last {metrics['holdout_weeks']} weeks held out: R² {metrics['holdout_r2']:.2f}, "
                   f"error {metrics['holdout_mape_pct']:.1f}%")
    if diag:
        st.caption("Sampler check: " + ("clean ✅" if diag.get("ok") else "not clean ⚠️"))

def new_config() -> dict:
    """Every question gets its OWN thread, otherwise state from an earlier question leaks into the next one."""
    return {"configurable": {"thread_id": str(uuid.uuid4())}}


def to_reply(out: dict) -> dict:
    return {"role": "assistant", "content": out["answer"], "route": out.get("route"),
            "sql": None if out.get("rejected") else out.get("sql"), "rows": out.get("rows"),
            "mmm_summary": out.get("mmm_summary"), "sources": out.get("sources")}
    
    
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
    show_model_status()
    review_sql = st.toggle("Review SQL before it runs", value=False,
                           help="Pause after the SQL is drafted so you can approve, edit or cancel it.")
    
    
    st.subheader("Try an example")
    for q in EXAMPLES:
        st.button(q, key=f"ex_{q}", on_click=lambda q=q: st.session_state.update(pending=q))
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.pop("review", None)  
        st.rerun()

# ---- chat history ----
if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant":
            show_details(m)
            
# ---- a paused query waiting for a human decision ----
review = st.session_state.get("review")
if review:
    thread = review["config"]["configurable"]["thread_id"]
    with st.chat_message("assistant"):
        st.markdown("I drafted this query. Review it before it runs:")
        edited = st.text_area("SQL", review["sql"], key=f"review_text_{thread}", height=140)
        col_run, col_cancel = st.columns(2)
        do_run = col_run.button("Run query", type="primary")
        do_cancel = col_cancel.button("Cancel")
    if do_run or do_cancel:
        if do_cancel:
            decision = {"action": "reject"}
        else:
            decision = {"action": "edit" if edited.strip() != review["sql"].strip() else "approve", "sql": edited}
        try:
            reply = to_reply(agent.invoke(Command(resume=decision), review["config"]))
        except Exception as e:
            reply = {"role": "assistant", "content": f"Sorry, something went wrong: {e}"}
        st.session_state.messages.append(reply)
        del st.session_state["review"]
        st.rerun()
    st.stop()                                   # no new question while a review is pending

# ---- new question (typed, or clicked from the sidebar) ----
question = st.chat_input("Ask a question about your marketing data")
if question is None:
    question = st.session_state.pop("pending", None)

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    config, paused, reply = new_config(), None, None
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                out = agent.invoke({"question": question, "review_sql": review_sql}, config)
                if "__interrupt__" in out:        # the graph paused and is waiting for a human
                    paused = {"config": config, "sql": out["__interrupt__"][0].value["sql"]}
                else:
                    reply = to_reply(out)
            except Exception as e:  # e.g. rate limit or network error
                reply = {"role": "assistant", "content": f"Sorry, something went wrong: {e}"}
        if reply:
            st.markdown(reply["content"])
            show_details(reply)
    if paused:
        st.session_state.review = paused
        st.rerun()
    if reply:
        st.session_state.messages.append(reply)