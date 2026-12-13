import pandas as pd
from mmm_copilot.data.config import ROOT
from mmm_copilot.data.database import write_to_db

df = pd.read_parquet(ROOT / "data" / "processed" / "mmm_clean.parquet")
# if you saved CSV instead:
# df = pd.read_csv(ROOT / "data" / "processed" / "mmm_clean.csv", parse_dates=["date"])

write_to_db(df, ROOT / "data" / "processed" / "mmm.db")
print(f"Wrote {len(df)} rows")