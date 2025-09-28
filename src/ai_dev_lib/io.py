from pathlib import Path
import pandas as pd

def read_csv_utf8(path: str | Path, sep: str = ",") -> pd.DataFrame:
    return pd.read_csv(path, sep=sep, encoding="utf-8", dtype=str)

def to_utf8_csv(df, path: str | Path, sep: str = ",") -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, sep=sep, index=False, encoding="utf-8")
