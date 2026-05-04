"""
Registration: ICE BofA MOVE Index daily (move_index.csv).

Reads data/raw/A/move_index.csv, computes sha256, upserts manifest.
Run AFTER code/01_acquire/move.py succeeds.

Run: python3 code/01_acquire/register_move.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "A" / "move_index.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found. Run move.py first.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "move_index",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "https://finance.yahoo.com (via yfinance ^MOVE ticker, interval=1d, start=2019-01-01)",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Daily MOVE Index (Treasury implied volatility); control variable W_t "
        "(PAP §3.5); risk-premium proxy in Defense 2 (PAP §7.2)"
    ),
    "license_note": (
        "Yahoo Finance data; personal and educational/research use only; not for redistribution"
    ),
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered move_index: sha256={h[:16]}...")
