"""
Registration: ECB Consumer Expectations Survey aggregates (ecb_ces.csv).

Reads data/raw/F/ecb_ces.csv, computes sha256, upserts manifest.
Run AFTER code/01_acquire/ecb_ces.py succeeds.

Run: python3 code/scripts/register_ecb_ces.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "F" / "ecb_ces.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found. Run code/01_acquire/ecb_ces.py first.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "ecb_ces",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "https://data-api.ecb.europa.eu/service/data/CES (ECB SDW REST API)",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "ECB Consumer Expectations Survey published aggregates (monthly, euro area); "
        "1-year-ahead inflation expectations and major-purchase intentions; "
        "Block F welfare/expectation controls (PAP §5)"
    ),
    "license_note": "ECB open data; ECB Terms of Use; free for research and educational purposes",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered ecb_ces: sha256={h[:16]}...")
