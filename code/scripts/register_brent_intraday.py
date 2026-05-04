"""
Registration: Intraday Brent 5-minute bars (brent_intraday_5m.csv).

Reads data/raw/A/brent_intraday_5m.csv, computes sha256, upserts manifest.
Run AFTER code/01_acquire/brent_intraday.py succeeds.

NOTE: This file is a rolling 60-day window. Re-running the fetcher on a later
date will change the sha256. The manifest entry is overwritten on each re-fetch;
prior hash is lost. For the frozen defense3_intraday analysis, freeze the file
once the event window (Feb-May 2026) is fully within the 60-day window.
NOTE: yfinance 60-day limit is a collection constraint of this repo, not an inherited
parent-repo gap. Documented in data/raw/acquisition_summary.md and docs/acquisition_failures.md.

Run: python3 code/scripts/register_brent_intraday.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "A" / "brent_intraday_5m.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found. Run code/01_acquire/brent_intraday.py first.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "brent_intraday_5m",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "https://finance.yahoo.com (via yfinance BZ=F ticker, interval=5m, period=60d)",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Intraday Brent 5-min bars for Defense 3 (intraday window exclusion-restriction test); "
        "PAP §6 Defense 3; rolling 60-day window — re-fetch required to extend coverage"
    ),
    "license_note": "Yahoo Finance data; personal and educational/research use only; not for redistribution",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered brent_intraday_5m: sha256={h[:16]}...")
