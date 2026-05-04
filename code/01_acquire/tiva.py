"""
Fetcher: OECD TiVA 2025 — Trade in Value Added.

TiVA provides bilateral trade-in-value-added shares by industry and country.
Used in Block C for Bartik exposure weights.

Source: OECD Data Explorer (successor to OECD.Stat)
  Dataset: TIVA (Trade in Value Added)
  Vintage: 2023 edition (most recent publicly available as of 2026-05)
  Indicator: EXGR_DVASH (domestic value added share of gross exports)

Output: data/raw/C/tiva_2023.csv
License: OECD open data; CC BY 4.0

Run: python3 code/01_acquire/tiva.py
"""
import sys
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[2]
RAW_C = REPO / "data" / "raw" / "C"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

HEADERS = {"User-Agent": "Mozilla/5.0 (academic research; contact aerostami@gmail.com)"}
TIMEOUT = 120

# OECD Data Explorer SDMX API (replaces OECD.Stat)
# TiVA 2023 edition — domestic value-added shares, all countries, all industries
URLS = [
    (
        "https://sdmx.oecd.org/public/rest/data/OECD.SDD.NAD,DSD_TiVA@DF_TiVA,1.0/"
        "all/EXGR_DVASH?startPeriod=2019&endPeriod=2020&format=csvfilewithlabels",
        "tiva_2023_exgr_dvash.csv",
    ),
    # Fallback: narrower query for key countries
    (
        "https://sdmx.oecd.org/public/rest/data/OECD.SDD.NAD,DSD_TiVA@DF_TiVA,1.0/"
        "DEU+FRA+ITA+ESP+NLD+BEL+AUT.all.EXGR_DVASH?startPeriod=2018&endPeriod=2020"
        "&format=csvfilewithlabels",
        "tiva_2023_eucore.csv",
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
        if total < 500:
            out.unlink(missing_ok=True)
            print(f"  Response too small ({total} bytes), skipping")
            continue
        print(f"  OK — {total:,} bytes → {out.relative_to(REPO)}")
        fetched = True
        break
    except Exception as e:
        print(f"  FAILED: {e}")

if not fetched:
    with open(LOG, "a") as f:
        f.write(
            "\n| 2026-05-04 | tiva_2023 | "
            "OECD Data Explorer SDMX API | "
            "All URLs failed — OECD API may require different dataset code or headers | "
            "Try https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ"
            "&df[id]=DSD_TiVA%40DF_TiVA&df[ag]=OECD.SDD.NAD for browser download |\n"
        )
    print("TiVA download failed. Logged.")
    sys.exit(1)

print("Run code/scripts/register_tiva.py next.")
