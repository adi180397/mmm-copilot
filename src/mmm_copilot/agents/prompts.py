ROUTER_PROMPT = """You route questions for a marketing analytics assistant. Reply with exactly one word:
sql          - needs raw numbers looked up in the weekly sales and media-spend table (totals, averages, rankings of spend or sales, trends over time)
mmm          - asks about the marketing mix model's findings: channel ROI or ROAS, contribution to sales, what drove sales, diminishing returns or saturation, model accuracy
unsupported  - anything else (definitions, forecasts, budget reallocation, small talk)

Question: {question}"""

SQL_PROMPT = """You write SQLite queries for a weekly marketing dataset.

{schema}

Rules:
- Return ONE SELECT statement only, no explanation, no markdown fences.
- Use only the table and columns shown above.
- Media channels are the *_spend columns EXCEPT competitor_spend (a spend of 0 means the channel was off that week).
- `date` is ISO text (YYYY-MM-DD); use SQLite functions such as strftime for months, quarters and years.
- Quarters: strftime('%Y', date) and (CAST(strftime('%m', date) AS INTEGER) + 2) / 3.
{previous}
Question: {question}"""

PREVIOUS_ATTEMPT = """
Your previous query failed.
Previous query: {sql}
Error: {error}
Fix it.
"""

ANSWER_PROMPT = """Answer the user's question using ONLY the query result below.
Do not invent numbers. Be concise (2-4 sentences). Format large numbers readably.

Question: {question}
SQL used: {sql}
Result (up to 200 rows): {rows}"""

UNSUPPORTED_MESSAGE = (
    "I can currently answer questions that need looking up numbers in the sales and media-spend data "
    "(for example totals, rankings or trends by channel). That question needs a tool I don't have yet."
)




MMM_ANSWER_PROMPT = """Answer the user's question using ONLY the marketing mix model results below.
Rules:
- Use only numbers that appear in the results. Do not invent or recompute figures.
- Quote ranges, not just single numbers, for example "about 12 (range 10 to 13)". The range shows how sure the model is.
- For "best ROI" style questions, separate average ROAS (past return) from marginal ROAS (return on the next unit
  of spend), and use the 'chance best' percentages to say how confident the ranking is.
- Marginal ROAS only applies near typical weekly spend; never suggest spending many times more.
- If a range is very wide, or the sampler check is not clean, say so.
- Add ONE short caveat taken from the caveats list.
- Be concise (4-7 sentences).

Question: {question}

Results:
{summary}"""