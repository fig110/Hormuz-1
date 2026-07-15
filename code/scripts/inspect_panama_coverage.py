"""Read-only inspection: does the A3.2 frozen exposure set cover the Panama
event window (2023-12-07 -> 2024-03-05) and pre-anchor (<=2023-12-06)?
Standing rule: verify coverage before writing any estimation code.

Run: python3 code/scripts/inspect_panama_coverage.py
"""
from pathlib import Path

import pandas as pd
import yfinance as yf

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw" / "commodities"

COMMITTED = {
    "henry_hub": "henry_hub_daily.parquet",
    "gold": "gold_daily.parquet",
    "iron_ore": "iron_ore_daily.parquet",
}
WINDOW_START = pd.Timestamp("2023-12-07")
WINDOW_END = pd.Timestamp("2024-03-05")
PRE_ANCHOR = pd.Timestamp("2023-12-06")

print("--- Committed flagship parquets ---")
for name, f in COMMITTED.items():
    p = RAW / f
    df = pd.read_parquet(p)
    df["d"] = pd.to_datetime(df["date"])
    covers = (df["d"] <= PRE_ANCHOR).any() and (df["d"] >= WINDOW_END).any()
    print(f"{name:10s} {df['d'].min().date()} -> {df['d'].max().date()}  covers_window+anchor={covers}")

print("\n--- Brent (needs check: only 'brent_daily.parquet') ---")
df = pd.read_parquet(RAW / "brent_daily.parquet")
df["d"] = pd.to_datetime(df["date"])
covers = (df["d"] <= PRE_ANCHOR).any() and (df["d"] >= WINDOW_END).any()
print(f"brent      {df['d'].min().date()} -> {df['d'].max().date()}  covers_window+anchor={covers}")

print("\n--- TTF: MUST use ttf.f continuous (ttf_jun26 has zero coverage here, per prior finding) ---")
df = pd.read_parquet(RAW / "ttf_daily.parquet") if (RAW / "ttf_daily.parquet").exists() else None
if df is not None:
    df["d"] = pd.to_datetime(df["date"])
    covers = (df["d"] <= PRE_ANCHOR).any() and (df["d"] >= WINDOW_END).any()
    print(f"ttf (continuous) {df['d'].min().date()} -> {df['d'].max().date()}  covers={covers}")
else:
    print("ttf_daily.parquet not found locally -- will need fetch or DBnomics ICE contract check")

print("\n--- FRED propane (no-key CSV) ---")
import urllib.request, io
r = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DPROPANEMBTX", timeout=30)
pdf = pd.read_csv(io.BytesIO(r.read()))
pdf.columns = ["date", "value"]
pdf["d"] = pd.to_datetime(pdf["date"])
pdf = pdf[pdf["value"] != "."]
covers = (pdf["d"] <= PRE_ANCHOR).any() and (pdf["d"] >= WINDOW_END).any()
print(f"propane    {pdf['d'].min().date()} -> {pdf['d'].max().date()}  covers={covers}")

print("\n--- yfinance corn/soy continuous fronts (ROLL-UNVERIFIED) ---")
for t in ["ZC=F", "ZS=F"]:
    d = yf.download(t, interval="1d", start="2023-10-01", end="2024-04-01",
                    auto_adjust=False, progress=False, threads=False)
    idx = pd.to_datetime(d.index)
    covers = (idx <= PRE_ANCHOR).any() and (idx >= WINDOW_END).any()
    print(f"{t:10s} {idx.min().date()} -> {idx.max().date()}  covers={covers}  n={len(d)}")
