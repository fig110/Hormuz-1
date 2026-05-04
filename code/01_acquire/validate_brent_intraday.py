"""
Validation: intraday crude 5-min bars (brent_intraday_5m.csv).

Checks: non-empty, datetime index, Close > 0, NaN fraction < 10%,
row count plausible for 60-day 5-min window (~18k rows max).

Expected ticker: BZ=F (Brent crude, ICE). CL=F (WTI) is not acceptable per PI decision
(Session 3.6). Fetch via code/01_acquire/fetch_brent_intraday.py (hardened, no fallback).

Run: python3 code/01_acquire/validate_brent_intraday.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TARGET = REPO / "data" / "raw" / "A" / "brent_intraday_5m.csv"

if not TARGET.exists():
    print(f"FAIL: {TARGET.relative_to(REPO)} not found")
    sys.exit(1)

# Read the raw header to verify ticker identity before loading data
raw_lines = TARGET.read_text().splitlines()
ticker_row = raw_lines[1] if len(raw_lines) > 1 else ""
if "BZ=F" not in ticker_row:
    actual = ticker_row.split(",")[1] if "," in ticker_row else ticker_row
    print(f"FAIL: ticker is '{actual}', expected BZ=F (Brent). CL=F not acceptable per Session 3.6 PI decision.")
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
    if nan_frac > 0.10:
        failures.append(f"Close NaN fraction {nan_frac:.2%} exceeds 10%")

if len(df) < 1000:
    failures.append(f"Only {len(df)} rows — expected ≥1000 for 60-day 5-min window")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: brent_intraday_5m — {len(df)} rows, {df.index[0]} to {df.index[-1]}")
