"""
Registration: Eni World Energy Review PDF (eni_wer_2025.pdf or eni_wer_2024.pdf).

Reads data/raw/D/eni_wer_2025.pdf, computes sha256, upserts manifest.
Run AFTER manual download from eni.com publications page.

See docs/acquisition_failures.md for download URL.

Run: python3 code/01_acquire/register_eni_wer.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
RAW_D = REPO / "data" / "raw" / "D"

candidates = ["eni_wer_2025.pdf", "eni_wer_2024.pdf"]
target = None
edition_year = None
for fname in candidates:
    p = RAW_D / fname
    if p.exists():
        target = p
        edition_year = fname.split("_")[-1].split(".")[0]
        break

if target is None:
    print(f"ERROR: No Eni WER PDF found in data/raw/D/")
    print("  Manual download from https://www.eni.com/en-IT/media/publications/world-energy-review.html")
    sys.exit(1)

sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

h = sha256_file(target)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": f"eni_wer_{edition_year}",
    "path": str(target.relative_to(REPO)),
    "source_url": f"https://www.eni.com/assets/documents/eng/reports/{edition_year}/world-energy-review-{edition_year}.pdf",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        f"Eni World Energy Review {edition_year} edition (PDF); global oil tanker demand "
        "parameters and energy balance by region; Block D sectoral calibration (PAP §3)"
    ),
    "license_note": "Eni SpA public report; freely available for download; not for commercial redistribution",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered eni_wer_{edition_year}: sha256={h[:16]}...")
