"""
Compute the historical Brent peak in two reference windows for the
Session 7.7 introduction.tex \\flagpi resolution:

  (a) Q1-Q2 2012 — Iran sanctions episode
  (b) Q1-Q2 2022 — Russia invasion episode

Source: parent repo FRED DCOILBRENTEU daily series.

Output: stdout summary; lineage entry not required (utility script).

Run: python3 code/scripts/brent_historical_peaks.py
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
SRC = REPO.parents[1] / "Data" / "raw" / "block_a_hf" / "DCOILBRENTEU.csv"

df = pd.read_csv(SRC, parse_dates=["observation_date"])
df = df.rename(columns={"observation_date": "date", "DCOILBRENTEU": "brent"})
df["brent"] = pd.to_numeric(df["brent"], errors="coerce")
df = df.dropna(subset=["brent"]).reset_index(drop=True)

windows = {
    "2012 Iran sanctions":          ("2012-01-01", "2012-06-30"),
    "2022 Russia invasion":         ("2022-02-24", "2022-06-30"),
    "2026 Hormuz event (reference)":("2026-02-28", "2026-05-04"),
}

print(f"FRED DCOILBRENTEU — {len(df):,} obs, {df['date'].min().date()} to {df['date'].max().date()}\n")
print(f"{'Window':<32} {'Peak date':<12} {'Peak ($/bbl)':>14}")
print("-" * 60)
for label, (start, end) in windows.items():
    sub = df[(df["date"] >= start) & (df["date"] <= end)]
    if sub.empty:
        print(f"{label:<32} (no data)")
        continue
    idx = sub["brent"].idxmax()
    peak_date = sub.loc[idx, "date"].date()
    peak = sub.loc[idx, "brent"]
    print(f"{label:<32} {str(peak_date):<12} {peak:>14.2f}")

print("\nFor comparison sentence: the most recent peak below 2026 is the")
print("2022 Russia invasion peak; comparison sentence should reference that.")
