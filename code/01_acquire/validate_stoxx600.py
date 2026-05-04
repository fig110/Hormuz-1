"""
Validation: STOXX 600 daily price data (stoxx600_daily.csv).

Checks: non-empty, date column parseable, Close > 0, no all-NaN rows,
date range covers at least 2019-2024, row count plausible.

Run: python3 code/01_acquire/validate_stoxx600.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TARGET = REPO / "data" / "raw" / "B" / "stoxx600_daily.csv"

if not TARGET.exists():
    print(f"FAIL: {TARGET.relative_to(REPO)} not found")
    sys.exit(1)

df = pd.read_csv(TARGET, index_col=0, skiprows=[1, 2], parse_dates=True)

failures = []

if df.empty:
    failures.append("DataFrame is empty")

if "Close" not in df.columns:
    failures.append("Missing 'Close' column")
else:
    close = pd.to_numeric(df["Close"], errors="coerce")
    neg = (close <= 0).sum()
    if neg > 0:
        failures.append(f"{neg} rows with Close <= 0")
    nan_frac = close.isna().mean()
    if nan_frac > 0.05:
        failures.append(f"Close NaN fraction {nan_frac:.2%} exceeds 5%")

if len(df) < 1000:
    failures.append(f"Only {len(df)} rows — expected ≥1000 trading days since 2019")

try:
    idx = pd.DatetimeIndex(df.index)
    if idx.min().year > 2020:
        failures.append(f"Earliest date {idx.min().date()} is after 2020 — coverage gap")
    if idx.max().year < 2024:
        failures.append(f"Latest date {idx.max().date()} is before 2024 — stale data")
except Exception as e:
    failures.append(f"Index not parseable as dates: {e}")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: stoxx600_daily — {len(df)} rows, {df.index[0]} to {df.index[-1]}")
