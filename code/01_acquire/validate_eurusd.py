"""
Validation: ECB EUR/USD daily reference rate (eurusd_daily.csv).

Checks:
  - File exists and is non-empty
  - CSV has expected ECB SDW columns including KEY, TIME_PERIOD, OBS_VALUE
  - All KEY values equal 'EXR.D.USD.EUR.SP00.A' (no series-mix)
  - All OBS_VALUE values are positive floats in [0.5, 2.0] (sanity range for EUR/USD)
  - At least 1500 rows (≥6 years of daily observations expected for 2018+)

Run: python3 code/01_acquire/validate_eurusd.py
Exit 0 = pass, exit 1 = fail.
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
TARGET = REPO / "data" / "raw" / "A" / "eurusd_daily.csv"

if not TARGET.exists():
    print(f"FAIL: {TARGET.relative_to(REPO)} not found")
    sys.exit(1)

df = pd.read_csv(TARGET)

failures = []

required_cols = {"KEY", "TIME_PERIOD", "OBS_VALUE"}
missing = required_cols - set(df.columns)
if missing:
    failures.append(f"missing columns: {sorted(missing)}")

if "KEY" in df.columns:
    keys = df["KEY"].unique()
    if len(keys) != 1 or keys[0] != "EXR.D.USD.EUR.SP00.A":
        failures.append(f"unexpected KEY values: {list(keys)[:5]}")

if "OBS_VALUE" in df.columns:
    obs = pd.to_numeric(df["OBS_VALUE"], errors="coerce")
    nan_frac = obs.isna().mean()
    if nan_frac > 0.05:
        failures.append(f"OBS_VALUE NaN fraction {nan_frac:.2%} exceeds 5%")
    if not obs.dropna().between(0.5, 2.0).all():
        failures.append("OBS_VALUE outside plausible EUR/USD range [0.5, 2.0]")

if len(df) < 1500:
    failures.append(f"only {len(df)} rows — expected ≥1500 for 2018+ daily")

if failures:
    for f in failures:
        print(f"FAIL: {f}")
    sys.exit(1)

dmin = df["TIME_PERIOD"].min()
dmax = df["TIME_PERIOD"].max()
print(f"PASS: eurostat_eurusd_daily — {len(df)} rows, {dmin} to {dmax}")
