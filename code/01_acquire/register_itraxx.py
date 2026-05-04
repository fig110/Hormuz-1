"""
Registration: iTraxx Crossover 5Y CDS index (itraxx_crossover.csv).

Reads data/raw/B/itraxx_crossover.csv, computes sha256, upserts manifest.
Run AFTER PI acquires file (Markit subscription or ECB EURIBOR-OIS proxy).

See docs/acquisition_failures.md for PI decision options.

Run: python3 code/01_acquire/register_itraxx.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "B" / "itraxx_crossover.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found.")
    print("  PI decision required — see docs/acquisition_failures.md")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "itraxx_crossover",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "IHS Markit iTraxx Europe Crossover 5Y (or ECB SDW EURIBOR-OIS proxy if substituted)",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Control variable W_t (credit risk proxy, replaces sovereign CDS in LP-IV); "
        "PAP §3 control vector specification"
    ),
    "license_note": (
        "Markit/S&P Global: institutional license required. "
        "If ECB EURIBOR-OIS proxy used: ECB open data, free for research."
    ),
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered itraxx_crossover: sha256={h[:16]}...")
