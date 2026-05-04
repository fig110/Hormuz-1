"""
Registration: Eurostat FIGARO supply-use tables (figaro_eu_i_23.csv).

Reads data/raw/C/figaro_eu_i_23.csv, computes sha256, upserts manifest.
Run AFTER code/01_acquire/figaro.py succeeds.

Run: python3 code/scripts/register_figaro.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

candidates = [
    "figaro_eu_i_2022.csv",
    "figaro_eu_b1g_2021.csv",
    "figaro_eu_b1g_json.json",
]
TARGET = None
for fname in candidates:
    p = REPO / "data" / "raw" / "C" / fname
    if p.exists():
        TARGET = p
        break

if TARGET is None:
    print(f"ERROR: No FIGARO file found in data/raw/C/. Run code/01_acquire/figaro.py first.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "figaro_eu_i_23",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/figaro_eu_i_23/?format=SDMX-CSV&lang=en",
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Eurostat FIGARO industry-by-industry supply-use tables (EU, 2010-2022); "
        "Block C network IO analysis, European value-chain exposure weights (PAP §4, §5)"
    ),
    "license_note": "Eurostat open data; CC BY 4.0",
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered figaro_eu_i_23: sha256={h[:16]}...")
