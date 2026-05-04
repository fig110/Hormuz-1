"""
Fetcher: Eurocoin monthly leading indicator (Banca d'Italia / CEPR).

Eurocoin is the monthly coincident indicator for euro-area GDP growth, produced
by CEPR and Banca d'Italia. The index is published monthly with a ~4-week lag.

Primary source: Banca d'Italia bulk download
  https://www.bancaditalia.it/statistiche/tematiche/ind-affari-finanziari/
  eurocoin/index.html (data file linked directly)

Fallback: CEPR data page (may require registration)

Output: data/raw/B/eurocoin.csv
License: Banca d'Italia / CEPR; free for research and educational use

Run: python3 code/01_acquire/eurocoin.py
"""
import sys
from pathlib import Path

import requests

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "raw" / "B" / "eurocoin.csv"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

HEADERS = {"User-Agent": "Mozilla/5.0 (academic research; contact aerostami@gmail.com)"}
TIMEOUT = 30

URLS = [
    # Banca d'Italia direct CSV — published with each monthly release
    "https://www.bancaditalia.it/statistiche/tematiche/ind-affari-finanziari/eurocoin/dati/eurocoin.csv",
    # Alternative: CEPR direct link (may change per release)
    "https://eurocoin.cepr.org/upload/files/eurocoin.csv",
]

OUT.parent.mkdir(parents=True, exist_ok=True)

fetched = False
for url in URLS:
    print(f"Trying {url} ...")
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
            "\n| 2026-05-04 | eurocoin | "
            "Banca d'Italia + CEPR CSV endpoints | "
            "All URLs failed — likely registration required or URL changed | "
            "Check https://eurocoin.cepr.org for current download link |\n"
        )
    print("All Eurocoin URLs failed. Failure logged. Run register_eurocoin.py only after manual download.")
    sys.exit(1)

print("Run code/scripts/register_eurocoin.py next.")
