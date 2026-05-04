"""
Registration: OECD Trade in Value Added (TiVA) — EXGR_DVASH indicator.

Reads data/raw/C/tiva_2025.csv or tiva_2023.csv, computes sha256, upserts manifest.
Run AFTER manual browser download from OECD Data Explorer.

See docs/acquisition_failures.md for download URL.

Run: python3 code/01_acquire/register_tiva.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

RAW_C = REPO / "data" / "raw" / "C"
candidates = ["tiva_2025.csv", "tiva_2023.csv"]
target = None
edition = None
for fname in candidates:
    p = RAW_C / fname
    if p.exists():
        target = p
        edition = fname.replace("tiva_", "").replace(".csv", "")
        break

if target is None:
    print("ERROR: No TiVA file found in data/raw/C/")
    print("  Browser download from data-explorer.oecd.org required.")
    print("  See docs/acquisition_failures.md for URL.")
    sys.exit(1)

h = sha256_file(target)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": f"tiva_{edition}",
    "path": str(target.relative_to(REPO)),
    "source_url": "https://data-explorer.oecd.org (TiVA dataset, EXGR_DVASH indicator)",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        f"OECD TiVA {edition} edition — domestic value added in gross exports by sector; "
        "Block C trade-in-value-added decomposition for exposure weights (PAP §4)"
    ),
    "license_note": "OECD open data; CC BY 4.0",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered tiva_{edition}: sha256={h[:16]}...")
