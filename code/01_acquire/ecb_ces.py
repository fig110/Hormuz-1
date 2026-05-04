"""
Fetcher: ECB Consumer Expectations Survey (CES) — published aggregates.

The CES provides monthly euro-area household expectations for inflation,
income, and spending. This fetcher downloads the published aggregate
microdata from the ECB Statistical Data Warehouse (SDW) API.

NOTE: This downloads PUBLISHED AGGREGATES (free, no registration required),
not the microdata (which requires a formal application). The PAP/blueprint
requires only aggregate inflation expectations and purchasing intentions,
which are available as published aggregates.

Series fetched:
  - CES.M.U2.*.*.INFL_EXP.MEDIAN.*  — median 1-year-ahead inflation expectation
  - CES.M.U2.*.*.SPEND_PLAN.FRAC.*  — fraction planning major purchases

Source: ECB SDW REST API  https://sdw-wsrest.ecb.europa.eu/
Output: data/raw/F/ecb_ces.csv
License: ECB open data; ECB Terms of Use (free for research)

Run: python3 code/01_acquire/ecb_ces.py
"""
import sys
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[2]
RAW_F = REPO / "data" / "raw" / "F"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (academic research; contact aerostami@gmail.com)",
    "Accept": "text/csv",
}
TIMEOUT = 60

# ECB SDW REST API — CES published aggregates
# Format: SDMX-CSV
URLS = [
    (
        "https://data-api.ecb.europa.eu/service/data/CES/M.U2.Y.MN6EXP.POINT.X.ST?format=csvdata&startPeriod=2020-04",
        "ecb_ces_infl_exp.csv",
    ),
    # Broader query with all key CES indicators
    (
        "https://data-api.ecb.europa.eu/service/data/CES?format=csvdata&startPeriod=2020-04",
        "ecb_ces_all.csv",
    ),
    # Legacy SDW endpoint
    (
        "https://sdw-wsrest.ecb.europa.eu/service/data/CES/M.U2.Y.MN6EXP.POINT.X.ST?format=csvdata",
        "ecb_ces_sdw.csv",
    ),
]

RAW_F.mkdir(parents=True, exist_ok=True)
OUT = RAW_F / "ecb_ces.csv"

fetched = False
for url, label in URLS:
    print(f"Trying {label} ...")
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        r.raise_for_status()
        if len(r.content) < 200:
            print(f"  Response too small ({len(r.content)} bytes), skipping")
            continue
        OUT.write_bytes(r.content)
        print(f"  OK — {len(r.content):,} bytes saved to {OUT.relative_to(REPO)}")
        fetched = True
        break
    except Exception as e:
        print(f"  FAILED: {e}")

if not fetched:
    with open(LOG, "a") as f:
        f.write(
            "\n| 2026-05-04 | ecb_ces | "
            "ECB SDW / data-api.ecb.europa.eu | "
            "All endpoints failed — CES may require different series key or API changed | "
            "Check https://www.ecb.europa.eu/stats/ecb_surveys/consumer_exp_survey for "
            "current download links |\n"
        )
    print("ECB CES download failed. Logged.")
    sys.exit(1)

print("Run code/scripts/register_ecb_ces.py next.")
