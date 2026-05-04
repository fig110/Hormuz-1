"""
Fetcher: Intraday Brent crude 5-minute bars via yfinance.

Ticker: BZ=F (Brent crude futures, ICE) — ONLY. No WTI fallback.
Interval: 5m
Period: 60d (yfinance hard limit for intraday history)
Source: Yahoo Finance via yfinance library
License: Yahoo Finance data; personal/research use only

Output: data/raw/A/brent_intraday_5m.csv

ACCEPTANCE CONTRACT:
  This script either produces data/raw/A/brent_intraday_5m.csv containing
  genuine BZ=F (Brent) bars, or it fails loudly with a structured log entry
  in data/raw/acquisition_log.md and a non-zero exit code.
  There is no third outcome. No silent fallback to any other ticker.

Idempotency: re-running on the same calendar day reproduces the same file.
Rolling window: 60-day window anchored to today. Re-fetch required to extend
coverage for the event window; freeze the file once the event window has passed.

Run: python3 code/01_acquire/fetch_brent_intraday.py
"""
import time
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "raw" / "A" / "brent_intraday_5m.csv"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

TICKER = "BZ=F"
INTERVAL = "5m"
PERIOD = "60d"
MAX_ATTEMPTS = 3
BACKOFF_SECONDS = [5, 30, 120]

try:
    import yfinance as yf
except ImportError:
    print("ERROR: yfinance not installed. Run: pip install yfinance")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)

last_exc = None
last_response_info = "no response"

for attempt in range(1, MAX_ATTEMPTS + 1):
    print(f"Attempt {attempt}/{MAX_ATTEMPTS}: fetching {TICKER} {INTERVAL} bars ({PERIOD})...")
    try:
        df = yf.download(TICKER, interval=INTERVAL, period=PERIOD,
                         auto_adjust=True, progress=False)
    except Exception as exc:
        last_exc = exc
        last_response_info = f"exception: {type(exc).__name__}: {exc}"
        print(f"  Exception: {exc}")
    else:
        if df is not None and len(df) > 0:
            row2 = df.columns.get_level_values(1)[0] if hasattr(df.columns, "get_level_values") else ""
            ticker_in_data = str(row2) if row2 else "unknown"
            print(f"  Got {len(df)} rows. Ticker in data: {ticker_in_data}")
            df.to_csv(OUT)
            print(f"Saved {len(df)} rows ({df.index[0]} to {df.index[-1]}) → {OUT.relative_to(REPO)}")
            print("Run code/01_acquire/register_brent_intraday.py next.")
            sys.exit(0)
        else:
            last_exc = None
            last_response_info = f"empty DataFrame (None={df is None}, len={len(df) if df is not None else 'N/A'})"
            print(f"  {TICKER} returned empty DataFrame: {last_response_info}")

    if attempt < MAX_ATTEMPTS:
        wait = BACKOFF_SECONDS[attempt - 1]
        print(f"  Waiting {wait}s before retry...")
        time.sleep(wait)

# All attempts exhausted — write structured failure to acquisition_log.md and raise.
ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
failure_line = (
    f"\n| {ts} | {TICKER} | yfinance {INTERVAL} {PERIOD} | "
    f"All {MAX_ATTEMPTS} attempts failed — {last_response_info} | "
    f"Apply fallback (c): use parent-repo fred_brent_dcoilbrenteu for war-risk imputation; "
    f"mark intraday as deferred per Session 3.6 PI decision |\n"
)
with open(LOG, "a") as f:
    f.write(failure_line)

print(f"\nFAILURE: {TICKER} fetch exhausted {MAX_ATTEMPTS} attempts.")
print(f"Failure logged to {LOG.relative_to(REPO)}")
print("Apply fallback (c) per Session 3.6 PI decision — see acquisition_log.md.")
sys.exit(1)
