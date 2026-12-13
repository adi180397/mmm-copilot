"""Ask the bot a question from the terminal:  python scripts/ask.py "your question" """
import sys

from mmm_copilot.data.config import ROOT
from mmm_copilot.llm import get_llm
from mmm_copilot.agents.graph import build_graph

DB_PATH = ROOT / "data" / "processed" / "mmm.db"

question = "Which channel had the highest total spend?"
app = build_graph(get_llm(), str(DB_PATH))
out = app.invoke({"question": question})

print("Route :", out["route"])
# if out.get("sql"):
#     print("SQL   :", out["sql"])
print("Answer:", out["answer"])