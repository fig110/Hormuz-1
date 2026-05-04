"""
Registration: Eurocoin monthly coincident indicator (eurocoin.csv).

Reads data/raw/B/eurocoin.csv, computes sha256, upserts manifest.
Run AFTER manual download from https://eurocoin.cepr.org

Run: python3 code/01_acquire/register_eurocoin.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "B" / "eurocoin.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found.")
    print("  Manual download from https://eurocoin.cepr.org required.")
    print("  See docs/acquisition_failures.md for details.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "eurocoin",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "https://eurocoin.cepr.org (CEPR/Banca d'Italia Eurocoin index)",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Eurocoin monthly coincident indicator for euro area activity; "
        "appendix robustness cross-check for Block B monthly outcome (PAP §4)"
    ),
    "license_note": "CEPR/Banca d'Italia; freely available for research; cite Eurocoin team",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered eurocoin: sha256={h[:16]}...")
