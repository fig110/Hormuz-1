"""Read-only inspection: daily X_t coverage + values around the closure window.

Run: python3 code/scripts/inspect_xt_daily.py
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
p = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"
df = pd.read_parquet(p)
df["d"] = pd.to_datetime(df["date"])
print("columns:", list(df.columns))
print("coverage:", df["d"].min(), "->", df["d"].max(), f"({len(df)} rows)")
w = df[(df["d"] >= "2026-01-15") & (df["d"] <= "2026-03-20")]
print(w[["d", "X_PortWatch_tanker"]].to_string(index=False))
