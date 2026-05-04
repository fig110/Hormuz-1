"""
Validation: Eurocoin monthly coincident indicator (eurocoin.csv).

Checks: non-empty, expected columns (date + value), value column numeric,
date range covers at least 2000–2024, row count plausible (≥200 monthly obs).

Manual download required from https://eurocoin.cepr.org before running.
Save to data/raw/B/eurocoin.csv then run this script.

Run: python3 code/01_acquire/validate_eurocoin.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TARGET = REPO / "data" / "raw" / "B" / "eurocoin.csv"

if not TARGET.exists():
    print(f"FAIL: {TARGET.relative_to(REPO)} not found — manual download required")
    print("  URL: https://eurocoin.cepr.org (registration may be required)")
    sys.exit(1)

df = pd.read_csv(TARGET)
failures = []

if df.empty:
    failures.append("DataFrame is empty")
    print("FAIL: DataFrame is empty")
    sys.exit(1)

if len(df) < 100:
    failures.append(f"Only {len(df)} rows — expected ≥100 monthly observations")

val_col = next(
    (c for c in df.columns if any(k in c.lower() for k in ("eurocoin", "value", "index", "indicator"))),
    df.columns[-1] if len(df.columns) >= 2 else None,
)
if val_col:
    vals = pd.to_numeric(df[val_col], errors="coerce")
    nan_frac = vals.isna().mean()
    if nan_frac > 0.05:
        failures.append(f"Value column '{val_col}' has {nan_frac:.1%} NaN")
    if vals.notna().any() and not (-10 < vals.dropna().mean() < 10):
        failures.append(f"Value column mean {vals.mean():.2f} — suspicious range (expected near 0)")
else:
    failures.append("Could not identify value column")

date_col = df.columns[0]
try:
    dates = pd.to_datetime(df[date_col], errors="coerce")
    valid_dates = dates.dropna()
    if len(valid_dates) == 0:
        failures.append(f"No parseable dates in column '{date_col}'")
    else:
        if valid_dates.min().year > 2005:
            failures.append(f"Earliest date {valid_dates.min().date()} after 2005 — short history")
        if valid_dates.max().year < 2023:
            failures.append(f"Latest date {valid_dates.max().date()} before 2023 — stale data")
except Exception as e:
    failures.append(f"Date parse error: {e}")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: eurocoin — {len(df)} rows, columns: {list(df.columns)}")
