"""
Registration: STOXX 600 daily price data (stoxx600_daily.csv).

Reads data/raw/B/stoxx600_daily.csv, computes sha256, upserts manifest.
Run AFTER fetch_stoxx600.py (or code/01_acquire/stoxx600.py) succeeds.

Run: python3 code/01_acquire/register_stoxx600.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "B" / "stoxx600_daily.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found. Run stoxx600.py first.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "stoxx600_daily",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "https://finance.yahoo.com (via yfinance ^STOXX ticker)",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Daily outcome y_t (STOXX Europe 600 broad equity index); "
        "LP-IV specification S3 (PAP §3.3, horizon grid h=0..40 days)"
    ),
    "license_note": (
        "Yahoo Finance data; personal and educational/research use only; not for redistribution"
    ),
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered stoxx600_daily: sha256={h[:16]}...")
