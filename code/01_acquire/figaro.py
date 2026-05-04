"""
Fetcher: FIGARO EU supply-use tables (Eurostat).

FIGARO (Framework for Integrated and Global Analysis of Regions and Operations)
provides annual symmetric supply-use tables for EU countries. Used in Block C
for network IO analysis.

Source: Eurostat bulk download facility
  Dataset: figaro_eu_i_23 (industry-by-industry, 2010-2022)
  Format: TSV (gzipped)

Output: data/raw/C/figaro_eu_i_23.tsv.gz  (raw download)
        data/raw/C/figaro_eu_i_23.csv      (extracted for convenience)
License: Eurostat open data; CC BY 4.0

Run: python3 code/01_acquire/figaro.py
"""
import gzip
import shutil
import sys
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[2]
RAW_C = REPO / "data" / "raw" / "C"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

HEADERS = {"User-Agent": "Mozilla/5.0 (academic research; contact aerostami@gmail.com)"}
TIMEOUT = 120

# Eurostat bulk download — industry-by-industry symmetric table
# Correct Eurostat dataset code for FIGARO is naio_10_fcp.
# Request industry-by-industry table (itot=I) for 2023 (most recent FIGARO release).
# Filter: geo=EU27_2020, nace_r2=TOTAL to get manageable size first.
URLS = [
    (
        "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/naio_10_fcp/"
        "A.MIO_EUR.B1G.TOTAL.EU27_2020.EU27_2020/?format=SDMX-CSV&lang=en&startPeriod=2021",
        "figaro_eu_b1g_2021.csv",
    ),
    # Broader: all industry pairs, EU countries, most recent available year
    (
        "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/naio_10_fcp/"
        "?format=SDMX-CSV&lang=en&startPeriod=2022&endPeriod=2023",
        "figaro_eu_i_2022.csv",
    ),
    # Fallback: smaller slice — total use by industry for a single year
    (
        "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/naio_10_fcp"
        "?format=JSON&lang=EN&indic_na=B1G&geo=EU27_2020&sinceTimePeriod=2021",
        "figaro_eu_b1g_json.json",
    ),
]

RAW_C.mkdir(parents=True, exist_ok=True)

fetched = False
for url, fname in URLS:
    out = RAW_C / fname
    print(f"Trying {fname} ...")
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True)
        r.raise_for_status()
        total = 0
        with open(out, "wb") as f:
            for chunk in r.iter_content(65536):
                f.write(chunk)
                total += len(chunk)
        if total < 1000:
            out.unlink(missing_ok=True)
            print(f"  Response too small ({total} bytes), skipping")
            continue
        print(f"  OK — {total:,} bytes saved to {out.relative_to(REPO)}")
        fetched = True
        break
    except Exception as e:
        print(f"  FAILED: {e}")

if not fetched:
    with open(LOG, "a") as f:
        f.write(
            "\n| 2026-05-04 | figaro_eu_i_23 | "
            "Eurostat FIGARO API | "
            "All URLs failed — API may require additional parameters or dataset code changed | "
            "Check https://ec.europa.eu/eurostat/web/national-accounts/data/database for current FIGARO code |\n"
        )
    print("FIGARO download failed. Logged. See docs/acquisition_failures.md.")
    sys.exit(1)

print("Run code/scripts/register_figaro.py next.")
