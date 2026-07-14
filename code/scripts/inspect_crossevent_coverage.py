"""Read-only inspection: coverage of committed cross-chokepoint transit series.

Purpose (scoping, no analysis): determine whether the four candidate follow-on
events (Suez 2021, Bab-el-Mandeb 2023-24, Panama 2023-24, Hormuz 2026) are
covered by committed PortWatch-based daily series already in this repo / parent.

Run: python3 code/scripts/inspect_crossevent_coverage.py
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]

paths = [
    REPO / "results/exploratory/transit_intensity/transit_collapse_intensity_daily_other_chokepoints.parquet",
    REPO / "results/exploratory/transit_intensity/transit_collapse_intensity_daily.parquet",
    REPO / "data/processed/transit_collapse_intensity_daily.parquet",
]
for p in paths:
    if not p.exists():
        print(f"MISSING: {p}")
        continue
    df = pd.read_parquet(p)
    df["d"] = pd.to_datetime(df["date"])
    print(f"\n== {p.relative_to(REPO)} ==")
    print("cols:", list(df.columns))
    if "chokepoint" in df.columns:
        for c, g in df.groupby("chokepoint"):
            print(f"  {c:24s} {g['d'].min().date()} -> {g['d'].max().date()}  n={len(g)}")
    else:
        print(f"  {df['d'].min().date()} -> {df['d'].max().date()}  n={len(df)}")

csv = REPO / "results/exploratory/transit_intensity/eight_chokepoints_X_tanker.csv"
df = pd.read_csv(csv, parse_dates=["date"])
print(f"\n== {csv.relative_to(REPO)} ==")
for c, g in df.groupby("chokepoint"):
    print(f"  {c:24s} {g['date'].min().date()} -> {g['date'].max().date()}  n={len(g)}")
