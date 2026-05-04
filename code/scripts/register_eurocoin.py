"""
Registration: Eurocoin monthly indicator (eurocoin.csv).

Reads data/raw/B/eurocoin.csv, computes sha256, upserts manifest.
Run AFTER code/01_acquire/eurocoin.py succeeds (or after manual download).

Run: python3 code/scripts/register_eurocoin.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "B" / "eurocoin.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found. Run code/01_acquire/eurocoin.py first.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "eurocoin",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "https://www.bancaditalia.it/statistiche/tematiche/ind-affari-finanziari/eurocoin/dati/eurocoin.csv",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Monthly euro-area coincident indicator for GDP growth (Banca d'Italia / CEPR Eurocoin); "
        "appendix robustness control variable (PAP §7, Family B)"
    ),
    "license_note": "Banca d'Italia / CEPR; free for academic research and educational use",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered eurocoin: sha256={h[:16]}...")
