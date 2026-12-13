"""Load a raw data file into a pandas DataFrame."""
from pathlib import Path
import pandas as pd


class DataLoader:
    """Reads a data file and does basic validation. It does NOT clean the data."""

    READERS = {
        ".csv": pd.read_csv,
        ".xlsx": pd.read_excel,
        ".parquet": pd.read_parquet,
    }

    def __init__(self, path: str | Path, date_col: str = "date",
                 date_format: str | None = None, required_cols: list[str] | None = None):
        self.path = Path(path)
        self.date_col = date_col
        self.date_format = date_format
        self.required_cols = required_cols or []

    def load(self) -> pd.DataFrame:
        df = self._read()
        self._check_columns(df)
        df = self._parse_dates(df)
        return df

    # --- internal steps, each does one job ---
    def _read(self) -> pd.DataFrame:
        if not self.path.exists():
            raise FileNotFoundError(f"File not found: {self.path}")
        reader = self.READERS.get(self.path.suffix.lower())
        if reader is None:
            raise ValueError(f"Unsupported file type '{self.path.suffix}'. Use: {list(self.READERS)}")
        return reader(self.path)

    def _check_columns(self, df: pd.DataFrame) -> None:
        missing = [c for c in [self.date_col, *self.required_cols] if c not in df.columns]
        if missing:
            raise ValueError(f"Missing expected columns: {missing}")

    def _parse_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()
        out[self.date_col] = pd.to_datetime(out[self.date_col], format=self.date_format)
        return out.sort_values(self.date_col).reset_index(drop=True)