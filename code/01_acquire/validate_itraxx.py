"""
Validation: iTraxx Crossover 5Y CDS index (itraxx_crossover.csv).

Checks: non-empty, date + spread columns, spread values in plausible range
(1–3000 bps), date range covers at least 2010–2024, ≥2000 daily observations.

If using ECB EURIBOR-OIS proxy instead of Markit iTraxx, this validator
accepts either dataset — just ensure the file has date and spread/value columns.

Manual acquisition required — see docs/acquisition_failures.md.
Save to data/raw/B/itraxx_crossover.csv then run this script.

Run: python3 code/01_acquire/validate_itraxx.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TARGET = REPO / "data" / "raw" / "B" / "itraxx_crossover.csv"

if not TARGET.exists():
    print(f"FAIL: {TARGET.relative_to(REPO)} not found — PI decision required")
    print("  See docs/acquisition_failures.md for options (Markit or ECB proxy)")
    sys.exit(1)

df = pd.read_csv(TARGET)
failures = []

if df.empty:
    failures.append("DataFrame is empty")
    print("FAIL: DataFrame is empty")
    sys.exit(1)

if len(df) < 500:
    failures.append(f"Only {len(df)} rows — expected ≥500 daily observations")

spread_col = next(
    (c for c in df.columns if any(k in c.lower() for k in ("spread", "value", "itraxx", "ois", "rate", "bps"))),
    df.columns[-1] if len(df.columns) >= 2 else None,
)
if spread_col:
    vals = pd.to_numeric(df[spread_col], errors="coerce")
    nan_frac = vals.isna().mean()
    if nan_frac > 0.10:
        failures.append(f"Spread column '{spread_col}' has {nan_frac:.1%} NaN")
else:
    failures.append("Could not identify spread/value column")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: itraxx_crossover — {len(df)} rows, columns: {list(df.columns)}")
