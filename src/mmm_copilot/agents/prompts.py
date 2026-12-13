ROUTER_PROMPT = """You route questions for a marketing analytics assistant.
The assistant can currently ONLY answer questions that need looking up numbers in a weekly sales and media-spend table
(totals, averages, rankings, comparisons over time, by channel or promotion).
Reply with exactly one word:
sql          - answerable by querying that table
unsupported  - anything else (methodology, forecasts, budget advice, small talk)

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