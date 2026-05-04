"""
Fetcher: STOXX Europe 600 daily price index via yfinance.

Ticker: ^STOXX (STOXX Europe 600)
Source: Yahoo Finance via yfinance library
License: Yahoo Finance data; personal/research use only; not for redistribution
Coverage: 2019-01-01 to today

Output: data/raw/B/stoxx600_daily.csv

Idempotent: overwrites existing file on each run (historical data is stable;
only new trailing rows are added on re-fetch).

Run: python3 code/01_acquire/stoxx600.py
"""
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "raw" / "B" / "stoxx600_daily.csv"

try:
    import yfinance as yf
except ImportError:
    print("ERROR: yfinance not installed. Run: pip install yfinance")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)

print("Fetching ^STOXX from Yahoo Finance via yfinance...")
df = yf.download("^STOXX", start="2019-01-01", auto_adjust=True, progress=False)
if df is None or len(df) == 0:
    print("ERROR: yfinance returned empty DataFrame for ^STOXX")
    sys.exit(2)

df.to_csv(OUT)
print(f"Saved {len(df)} rows to {OUT.relative_to(REPO)}")
print("Run code/scripts/register_stoxx600_daily.py next.")
