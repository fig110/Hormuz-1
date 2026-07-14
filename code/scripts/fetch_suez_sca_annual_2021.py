"""Fetch the Suez Canal Authority Annual Navigation Report 2021 PDF (primary source
for the Ever Given interruption dates and 2021 cargo statistics by commodity).

Source located 2026-07-15 via the SCA downloads archive
(/English/Downloads/Pages/default.aspx?folder=Navigation%20Reports/Annual%20Reports...).
Fetch is a plain documented HTTPS GET via stdlib urllib (no scraping tool).
FAILS LOUD on any HTTP error. One concern only: fetch + hash + save; the manifest
row and provenance file are written separately.

Output: data/raw/followon/sca_annual_navigation_report_2021.pdf (+ sha256 printed)
Run: python3 code/scripts/fetch_suez_sca_annual_2021.py
"""
from __future__ import annotations

import hashlib
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "data" / "raw" / "followon"
OUT.mkdir(parents=True, exist_ok=True)
DEST = OUT / "sca_annual_navigation_report_2021.pdf"

URL = ("https://www.suezcanal.gov.eg/English/Downloads/DownloadsDocLibrary/"
       "Navigation%20Reports/Annual%20Reports%E2%80%8B%E2%80%8B%E2%80%8B/2021.pdf")


def main() -> None:
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (research; provenance fetch)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    if not data.startswith(b"%PDF"):
        raise SystemExit(f"FAIL LOUD: response is not a PDF ({len(data)} bytes, "
                         f"head={data[:40]!r}) — not saving")
    DEST.write_bytes(data)
    print(f"saved {DEST} ({len(data)} bytes)")
    print("sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
