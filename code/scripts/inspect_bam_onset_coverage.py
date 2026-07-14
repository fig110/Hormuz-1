"""Read-only inspection: does the committed A1.4 exposure-set price data cover
the BAM onset window (2024-02-21 + 5 trading days)?

Run: python3 code/scripts/inspect_bam_onset_coverage.py
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw" / "commodities"
SET = {
    "diesel": "diesel_daily.parquet",       # exposed
    "ttf_jun26": "ttf_jun26_daily.parquet", # exposed (NOTE: contract is Jun-2026 -
                                             # check whether it even existed/traded in Feb 2024)
    "henry_hub": "henry_hub_daily.parquet", # unexposed
    "gold": "gold_daily.parquet",           # unexposed
    "wti": "wti_daily.parquet",             # unexposed
    "iron_ore": "iron_ore_daily.parquet",   # unexposed
}
ONSET = pd.Timestamp("2024-02-21")

for name, f in SET.items():
    p = RAW / f
    if not p.exists():
        print(f"{name:10s} MISSING FILE: {p}")
        continue
    df = pd.read_parquet(p)
    df["d"] = pd.to_datetime(df["date"])
    cov_min, cov_max = df["d"].min(), df["d"].max()
    covers = cov_min <= ONSET <= cov_max
    window = df[(df["d"] >= ONSET - pd.Timedelta(days=10)) & (df["d"] <= ONSET + pd.Timedelta(days=10))]
    print(f"{name:10s} coverage {cov_min.date()} -> {cov_max.date()}  "
          f"covers_onset={covers}  rows_near_onset={len(window)}")
