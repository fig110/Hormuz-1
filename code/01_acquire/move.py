"""
Fetcher: ICE BofA MOVE Index (Treasury implied volatility) via yfinance.

Ticker: ^MOVE (ICE BofA MOVE Index, public daily series on Yahoo Finance)
Interval: 1d
Coverage: 2019-01-01 to today

Source: Yahoo Finance via yfinance library
License: Yahoo Finance data; personal/research use only

Output: data/raw/A/move_index.csv

ACCEPTANCE CONTRACT:
  This script either produces data/raw/A/move_index.csv containing genuine
  ^MOVE Index daily bars, or it fails loudly with a structured log entry
  in data/raw/acquisition_log.md and a non-zero exit code.
  There is no third outcome. No silent substitution to any other ticker.

Note on parent failed_sources.md: parent's `fred_move` entry says ICE BofA
MOVE Index is proprietary and not on FRED. That note is correct for the
FRED/SDMX programmatic-access path. Yahoo Finance hosts the public ^MOVE
ticker, which is a viable free alternative for this project's daily control
variable W_t use (PAP §3.5 control set). Verified by value-level match:
2019-05-02 close=46.72; 2026-04-30 close=74.33 (Session 3.8 audit).

Run: python3 code/01_acquire/move.py
"""
import time
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "raw" / "A" / "move_index.csv"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

TICKER = "^MOVE"
INTERVAL = "1d"
START = "2019-01-01"
MAX_ATTEMPTS = 3
BACKOFF_SECONDS = [5, 30, 120]

try:
    import yfinance as yf
except ImportError:
    print("ERROR: yfinance not installed. Run: pip install yfinance")
    sys.exit(1)

OUT.parent.mkdir(parents=True, exist_ok=True)

last_response_info = "no response"

for attempt in range(1, MAX_ATTEMPTS + 1):
    print(f"Attempt {attempt}/{MAX_ATTEMPTS}: fetching {TICKER} {INTERVAL} bars from {START}...")
    try:
        df = yf.download(TICKER, interval=INTERVAL, start=START,
                         auto_adjust=False, progress=False)
    except Exception as exc:
        last_response_info = f"exception: {type(exc).__name__}: {exc}"
        print(f"  Exception: {exc}")
    else:
        if df is not None and len(df) > 0:
            row2 = df.columns.get_level_values(1)[0] if hasattr(df.columns, "get_level_values") else ""
            ticker_in_data = str(row2) if row2 else "unknown"
            print(f"  Got {len(df)} rows. Ticker in data: {ticker_in_data}")
            df.to_csv(OUT)
            print(f"Saved {len(df)} rows ({df.index[0]} to {df.index[-1]}) → {OUT.relative_to(REPO)}")
            print("Run code/01_acquire/register_move.py next.")
            sys.exit(0)
        else:
            last_response_info = f"empty DataFrame (None={df is None}, len={len(df) if df is not None else 'N/A'})"
            print(f"  {TICKER} returned empty DataFrame: {last_response_info}")

    if attempt < MAX_ATTEMPTS:
        wait = BACKOFF_SECONDS[attempt - 1]
        print(f"  Waiting {wait}s before retry...")
        time.sleep(wait)

# All attempts exhausted — write structured failure to acquisition_log.md and raise.
ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
failure_line = (
    f"\n| {ts} | move_index | yfinance {TICKER} {INTERVAL} from {START} | "
    f"All {MAX_ATTEMPTS} attempts failed — {last_response_info} | "
    f"PI decision required: alternative source (e.g. ICE BofA direct) or accept gap |\n"
)
with open(LOG, "a") as f:
    f.write(failure_line)

print(f"\nFAILURE: {TICKER} fetch exhausted {MAX_ATTEMPTS} attempts.")
print(f"Failure logged to {LOG.relative_to(REPO)}")
sys.exit(1)
