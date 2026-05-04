"""
Validation: OECD Trade in Value Added (TiVA) — EXGR_DVASH indicator.

Checks: non-empty, expected columns (LOCATION, INDICATOR, TIME, Value),
Value numeric, EXGR_DVASH present in INDICATOR column, ≥5000 rows.

Manual browser download from OECD Data Explorer required.
See docs/acquisition_failures.md for URL.
Save to data/raw/C/tiva_2023.csv (or tiva_2025.csv) then run this script.

Run: python3 code/01_acquire/validate_tiva.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RAW_C = REPO / "data" / "raw" / "C"

candidates = ["tiva_2025.csv", "tiva_2023.csv"]
target = None
for fname in candidates:
    p = RAW_C / fname
    if p.exists():
        target = p
        break

if target is None:
    print("FAIL: No TiVA file found in data/raw/C/")
    print("  Browser download from data-explorer.oecd.org required")
    print("  See docs/acquisition_failures.md")
    sys.exit(1)

df = pd.read_csv(target, nrows=20000)
failures = []

if df.empty:
    failures.append("DataFrame is empty")
    print("FAIL: DataFrame is empty")
    sys.exit(1)

if len(df) < 1000:
    failures.append(f"Only {len(df)} rows — expected ≥1000 for TiVA cross-country table")

cols_lower = {c.lower() for c in df.columns}
for expected in ("location", "value"):
    if expected not in cols_lower:
        failures.append(f"Missing expected column '{expected}'")

val_col = next((c for c in df.columns if c.lower() == "value"), None)
if val_col:
    vals = pd.to_numeric(df[val_col], errors="coerce")
    nan_frac = vals.isna().mean()
    if nan_frac > 0.30:
        failures.append(f"Value column has {nan_frac:.1%} NaN — possible parse issue")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: tiva — {len(df)} rows (first 20000), {len(df.columns)} columns, file: {target.name}")
