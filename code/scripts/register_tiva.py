"""
Registration: OECD TiVA 2023 (tiva_2023_exgr_dvash.csv or tiva_2023_eucore.csv).

Reads the first available TiVA file in data/raw/C/, computes sha256, upserts manifest.
Run AFTER code/01_acquire/tiva.py succeeds.

Run: python3 code/scripts/register_tiva.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

RAW_C = REPO / "data" / "raw" / "C"

# Prefer the full dataset; fall back to EU-core subset
candidates = ["tiva_2023_exgr_dvash.csv", "tiva_2023_eucore.csv"]
target = None
for fname in candidates:
    p = RAW_C / fname
    if p.exists():
        target = p
        break

if target is None:
    print(f"ERROR: No TiVA file found in {RAW_C.relative_to(REPO)}. Run code/01_acquire/tiva.py first.")
    sys.exit(1)

h = sha256_file(target)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "tiva_2023",
    "path": str(target.relative_to(REPO)),
    "source_url": "https://sdmx.oecd.org/public/rest/data/OECD.SDD.NAD,DSD_TiVA@DF_TiVA,1.0/",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "OECD Trade in Value Added (TiVA 2023 edition); bilateral domestic value-added shares "
        "by industry; Bartik exposure weight H_c construction (PAP §5)"
    ),
    "license_note": "OECD open data; CC BY 4.0",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered tiva_2023 ({target.name}): sha256={h[:16]}...")
