"""SQL tool: shows the LLM the table, and runs its queries safely (read-only)."""
import re
import sqlite3
from contextlib import closing
from pathlib import Path

TABLE = "weekly_sales"
ROW_LIMIT = 200
BLOCKED = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|pragma|replace)\b", re.I)


def connect(db_path):
    """Open the database in read-only mode (works with spaces in Windows paths)."""
    return sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True)


def is_safe_select(sql: str) -> bool:
    """True only for one SELECT statement that reads from the allowed table."""
    sql = sql.strip().rstrip(";")
    tables = re.findall(r"(?:from|join)\s+(\w+)", sql, re.I)
    return (sql.lower().startswith("select")
            and ";" not in sql
            and not BLOCKED.search(sql)
            and all(t == TABLE for t in tables))


def get_schema(db_path, n_sample: int = 3) -> str:
    """Column names plus a few sample rows, so the LLM knows what the table looks like."""
    with closing(connect(db_path)) as con:
        cur = con.execute(f"SELECT * FROM {TABLE} LIMIT {n_sample}")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
    lines = [f"Table {TABLE} with columns: {', '.join(cols)}", "Sample rows:"]
    lines += [str(dict(zip(cols, r))) for r in rows]
    return "\n".join(lines)


def run_query(db_path, sql: str) -> list[dict]:
    """Run a safe SELECT and return the rows as a list of dicts."""
    if not is_safe_select(sql):
        raise ValueError(f"Only a single SELECT on the {TABLE} table is allowed.")
    with closing(connect(db_path)) as con:
        cur = con.execute(sql.strip().rstrip(";"))
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchmany(ROW_LIMIT)]