"""Save the cleaned DataFrame into a SQLite database for the SQL tool."""
from pathlib import Path
import sqlite3
import pandas as pd

TABLE = "weekly_sales"


def write_to_db(df: pd.DataFrame, db_path: str | Path, table: str = TABLE) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)   # create the folder if missing
    out = df.copy()
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")         # dates stored as ISO text
    with sqlite3.connect(db_path) as con:
        out.to_sql(table, con, if_exists="replace", index=False)