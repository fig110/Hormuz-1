"""
Validation: ICE BofA MOVE Index daily (move_index.csv).

Checks: non-empty, ticker confirmed ^MOVE in CSV header row 2, datetime index,
Close > 0, NaN fraction < 5%, row count plausible (≥1500 daily obs since 2019).

Expected ticker: ^MOVE (ICE BofA MOVE Index via yfinance).

Run: python3 code/01_acquire/validate_move.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TARGET = REPO / "data" / "raw" / "A" / "move_index.csv"

if not TARGET.exists():
    print(f"FAIL: {TARGET.relative_to(REPO)} not found")
    sys.exit(1)

# Verify ticker identity from raw CSV header before loading data
raw_lines = TARGET.read_text().splitlines()
ticker_row = raw_lines[1] if len(raw_lines) > 1 else ""
if "^MOVE" not in ticker_row:
    actual = ticker_row.split(",")[1] if "," in ticker_row else ticker_row
    print(f"FAIL: ticker is '{actual}', expected ^MOVE (ICE BofA MOVE Index).")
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

if len(df) < 1500:
    failures.append(f"Only {len(df)} rows — expected ≥1500 for 2019+ daily")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: move_index — {len(df)} rows, {df.index[0]} to {df.index[-1]}")
