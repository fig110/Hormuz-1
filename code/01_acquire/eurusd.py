"""
Fetcher: ECB reference EUR/USD exchange rate, daily.

Series: EXR.D.USD.EUR.SP00.A (ECB SDW dataflow EXR, daily, US dollar / Euro,
                              spot, average)
Source: ECB Statistical Data Warehouse REST API (no API key)
License: ECB open data, ECB Terms of Use; free for research and educational use

Output: data/raw/A/eurusd_daily.csv

ACCEPTANCE CONTRACT:
  This script either produces data/raw/A/eurusd_daily.csv containing genuine
  ECB EXR.D.USD.EUR.SP00.A daily observations, or it fails loudly with a
  structured log entry in data/raw/acquisition_log.md and a non-zero exit
  code. There is no third outcome. No silent substitution.

Idempotency: re-running on the same calendar day reproduces the same file
(ECB does not revise published reference rates).

Run: python3 code/01_acquire/eurusd.py
"""
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "raw" / "A" / "eurusd_daily.csv"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

SERIES = "EXR.D.USD.EUR.SP00.A"
ENDPOINT = "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A"
START = "2018-01-01"
MAX_ATTEMPTS = 3
BACKOFF_SECONDS = [5, 30, 120]
HEADERS = {
    "User-Agent": "Mozilla/5.0 (academic research; contact aerostami@gmail.com)",
    "Accept": "text/csv",
}

OUT.parent.mkdir(parents=True, exist_ok=True)

last_response_info = "no response"

for attempt in range(1, MAX_ATTEMPTS + 1):
    print(f"Attempt {attempt}/{MAX_ATTEMPTS}: fetching {SERIES} from ECB SDW...")
    try:
        url = f"{ENDPOINT}?format=csvdata&startPeriod={START}"
        resp = requests.get(url, headers=HEADERS, timeout=120)
    except Exception as exc:
        last_response_info = f"exception: {type(exc).__name__}: {exc}"
        print(f"  Exception: {exc}")
    else:
        if resp.status_code == 200 and resp.text and "TIME_PERIOD" in resp.text:
            n_rows = resp.text.count("\n")
            if n_rows > 100:
                with open(OUT, "wb") as f:
                    f.write(resp.content)
                print(f"  Got HTTP 200, {len(resp.content)} bytes, ~{n_rows} rows.")
                print(f"Saved → {OUT.relative_to(REPO)}")
                print("Run code/01_acquire/register_eurusd.py next.")
                sys.exit(0)
            else:
                last_response_info = f"HTTP 200 but only {n_rows} rows (suspect)"
                print(f"  {last_response_info}")
        else:
            last_response_info = (
                f"HTTP {resp.status_code}; body[:200]={resp.text[:200]!r}"
            )
            print(f"  {last_response_info}")

    if attempt < MAX_ATTEMPTS:
        wait = BACKOFF_SECONDS[attempt - 1]
        print(f"  Waiting {wait}s before retry...")
        time.sleep(wait)

ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
failure_line = (
    f"\n| {ts} | eurostat_eurusd_daily | ECB SDW {SERIES} | "
    f"All {MAX_ATTEMPTS} attempts failed — {last_response_info} | "
    f"Decision required: alternative source (FRED DEXUSEU, BIS) or accept gap |\n"
)
with open(LOG, "a") as f:
    f.write(failure_line)

print(f"\nFAILURE: ECB SDW EXR fetch exhausted {MAX_ATTEMPTS} attempts.")
print(f"Failure logged to {LOG.relative_to(REPO)}")
sys.exit(1)
