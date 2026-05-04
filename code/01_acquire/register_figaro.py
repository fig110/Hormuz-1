"""
Registration: Eurostat FIGARO industry-by-industry supply-use tables.

Reads data/raw/C/figaro_eu_i_23.csv (or equivalent), computes sha256, upserts manifest.
Run AFTER manual download from Eurostat CIRCABC.

See docs/acquisition_failures.md for CIRCABC access URL.

Run: python3 code/01_acquire/register_figaro.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

RAW_C = REPO / "data" / "raw" / "C"
candidates = ["figaro_eu_i_23.csv", "figaro_eu_i_2022.csv", "figaro_eu_b1g_2021.csv"]
target = None
for fname in candidates:
    p = RAW_C / fname
    if p.exists():
        target = p
        break

if target is None:
    print("ERROR: No FIGARO file found in data/raw/C/")
    print("  Manual download from Eurostat CIRCABC required.")
    print("  See docs/acquisition_failures.md for URL.")
    sys.exit(1)

h = sha256_file(target)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "figaro_eu_i_23",
    "path": str(target.relative_to(REPO)),
    "source_url": (
        "https://circabc.europa.eu/ui/group/ae8b978b-e7f0-4bb5-bbd1-e7d428af3207 "
        "(Eurostat CIRCABC FIGARO industry-by-industry table)"
    ),
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Eurostat FIGARO industry-by-industry supply-use tables (EU, 2010-2022+); "
        "Block C network IO analysis, European value-chain exposure weights (PAP §4, §5)"
    ),
    "license_note": "Eurostat open data; CC BY 4.0",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered figaro_eu_i_23: sha256={h[:16]}...")
