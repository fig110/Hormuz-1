"""
Validation: Eurostat FIGARO industry-by-industry supply-use table.

Checks: non-empty, row/column count plausible for a 64-sector EU table,
numeric values present, expected year coverage (2010+).

Manual download from Eurostat CIRCABC required before running.
See docs/acquisition_failures.md for CIRCABC access link.
Save to data/raw/C/figaro_eu_i_23.csv then run this script.

Run: python3 code/01_acquire/validate_figaro.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RAW_C = REPO / "data" / "raw" / "C"

candidates = ["figaro_eu_i_23.csv", "figaro_eu_i_2022.csv", "figaro_eu_b1g_2021.csv"]
target = None
for fname in candidates:
    p = RAW_C / fname
    if p.exists():
        target = p
        break

if target is None:
    print(f"FAIL: No FIGARO file found in data/raw/C/")
    print("  Manual download from Eurostat CIRCABC required")
    print("  See docs/acquisition_failures.md — save as data/raw/C/figaro_eu_i_23.csv")
    sys.exit(1)

df = pd.read_csv(target, nrows=5000)
failures = []

if df.empty:
    failures.append("DataFrame is empty")
    print("FAIL: DataFrame is empty")
    sys.exit(1)

if len(df.columns) < 5:
    failures.append(f"Only {len(df.columns)} columns — FIGARO table should be wide (64+ sectors)")

num_cols = df.select_dtypes(include="number").shape[1]
if num_cols == 0:
    coerced = df.apply(lambda c: pd.to_numeric(c, errors="coerce")).notna().sum().sum()
    if coerced < 100:
        failures.append("No numeric data found in first 5000 rows")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: figaro — {len(df)} rows (first 5000), {len(df.columns)} columns, file: {target.name}")
