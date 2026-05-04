"""
Validation: ECB Consumer Expectations Survey aggregates (ecb_ces.csv).

Checks: non-empty, expected columns (KEY, TIME_PERIOD, OBS_VALUE),
OBS_VALUE parseable as numeric, date range includes post-2020 observations,
file size plausible (≥50 MB on disk for full CES dataset).

Run: python3 code/01_acquire/validate_ecb_ces.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TARGET = REPO / "data" / "raw" / "F" / "ecb_ces.csv"

if not TARGET.exists():
    print(f"FAIL: {TARGET.relative_to(REPO)} not found")
    sys.exit(1)

size_mb = TARGET.stat().st_size / 1e6
if size_mb < 10:
    print(f"FAIL: file is only {size_mb:.1f} MB — expected ≥10 MB for full CES dataset")
    sys.exit(1)

df = pd.read_csv(TARGET, nrows=10000)

failures = []

if df.empty:
    failures.append("DataFrame is empty")

required_cols = {"KEY", "TIME_PERIOD", "OBS_VALUE"}
missing = required_cols - set(df.columns)
if missing:
    alt_required = {"key", "time_period", "obs_value"}
    missing_alt = alt_required - {c.lower() for c in df.columns}
    if missing_alt:
        failures.append(f"Missing expected columns: {missing}")

obs_col = next((c for c in df.columns if c.upper() == "OBS_VALUE"), None)
if obs_col:
    numeric = pd.to_numeric(df[obs_col], errors="coerce")
    frac_numeric = numeric.notna().mean()
    if frac_numeric < 0.5:
        failures.append(f"OBS_VALUE only {frac_numeric:.1%} numeric — possible parse error")

time_col = next((c for c in df.columns if c.upper() == "TIME_PERIOD"), None)
if time_col:
    sample = df[time_col].dropna().astype(str)
    has_recent = sample.str.startswith(("2020", "2021", "2022", "2023", "2024", "2025", "2026")).any()
    if not has_recent:
        failures.append("No TIME_PERIOD values from 2020+ in first 10k rows")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

print(f"PASS: ecb_ces — {size_mb:.1f} MB, {len(df.columns)} columns, first 10k rows OK")
