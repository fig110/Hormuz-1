"""
DEPRECATED — DO NOT USE.

This script contains a silent CL=F (WTI) fallback that produced a mislabeled file
in Session 3. Replaced by code/01_acquire/fetch_brent_intraday.py (hardened, no fallback).
Running this script will exit 1 immediately.

Original docstring preserved below for history:
Fetcher: Intraday Brent crude 5-minute bars via yfinance.

Ticker: BZ=F (Brent crude futures, ICE)
Interval: 5m
Period: 60d (yfinance hard limit for intraday history)
Source: Yahoo Finance via yfinance library
License: Yahoo Finance data; personal/research use only

Output: data/raw/A/brent_intraday_5m.csv

Idempotency: running on the same calendar day produces the same file (60-day
window is anchored to today's date; re-running intra-day may add a few rows).
Re-fetch required periodically to extend coverage for the event window.

NOTE: yfinance limits intraday history to approximately 60 days. The Hormuz
event window (Feb–May 2026) requires forward-looking re-fetches as that period
is within the 60-day window, then freezing the file once the period has passed.
NOTE: yfinance 60-day limit is a collection constraint of this repo, not an inherited
parent-repo gap. Documented in data/raw/acquisition_summary.md and docs/acquisition_failures.md.

Run: python3 code/01_acquire/fetch_brent_intraday.py  (NOT this file)
"""
import sys
print("ERROR: brent_intraday.py is deprecated. Use fetch_brent_intraday.py instead.")
print("       This script had a silent CL=F fallback that produced mislabeled data.")
sys.exit(1)

# --- original code preserved below, never reached ---
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "raw" / "A" / "brent_intraday_5m.csv"

try:
    import yfinance as yf
except ImportError:
    print("ERROR: yfinance not installed. Run: pip install yfinance")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)

print("Fetching BZ=F (Brent) 5-minute bars from Yahoo Finance via yfinance...")
df = yf.download("BZ=F", interval="5m", period="60d", auto_adjust=True, progress=False)
if df is None or len(df) == 0:
    print("WARNING: BZ=F returned empty; trying CL=F (WTI proxy)...")
    df = yf.download("CL=F", interval="5m", period="60d", auto_adjust=True, progress=False)
    if df is None or len(df) == 0:
        print("ERROR: both BZ=F and CL=F returned empty DataFrame")
        sys.exit(2)
    print("  Using CL=F (WTI) as proxy for Brent intraday")

df.to_csv(OUT)
print(f"Saved {len(df)} rows ({df.index[0]} to {df.index[-1]}) to {OUT.relative_to(REPO)}")
print("Run code/scripts/register_brent_intraday.py next.")
