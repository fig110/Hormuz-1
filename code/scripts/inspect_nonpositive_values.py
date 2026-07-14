"""Read-only check: which commodity parquets contain non-positive values, and
whether any fall inside the Gate-B window (2026-02-02 -> 2026-03-20).

Run: python3 code/scripts/inspect_nonpositive_values.py
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw" / "commodities"
PANEL8 = ["brent", "wti", "diesel", "ttf_jun26", "henry_hub",
          "cbot_wheat", "iron_ore", "gold"]

for c in PANEL8:
    df = pd.read_parquet(RAW / f"{c}_daily.parquet")
    df["d"] = pd.to_datetime(df["date"])
    bad = df[df["value"] <= 0]
    in_win = bad[(bad["d"] >= "2026-02-02") & (bad["d"] <= "2026-03-20")]
    print(f"{c:12s} rows={len(df):5d}  nonpositive={len(bad):3d}  "
          f"in_gateB_window={len(in_win)}")
    if len(bad):
        print(bad[["d", "value"]].head(10).to_string(index=False))
