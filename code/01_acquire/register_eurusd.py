"""
Registration: ECB EUR/USD daily reference rate (eurusd_daily.csv).

Reads data/raw/A/eurusd_daily.csv, computes sha256, upserts manifest.
Run AFTER code/01_acquire/eurusd.py succeeds.

Run: python3 code/01_acquire/register_eurusd.py
"""
from datetime import datetime, timezone
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import sha256_file, upsert_manifest

TARGET = REPO / "data" / "raw" / "A" / "eurusd_daily.csv"

if not TARGET.exists():
    print(f"ERROR: {TARGET.relative_to(REPO)} not found. Run eurusd.py first.")
    sys.exit(1)

h = sha256_file(TARGET)
fetch_date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

entry = {
    "dataset_id": "eurostat_eurusd_daily",
    "path": str(TARGET.relative_to(REPO)),
    "source_url": (
        "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A"
        "?format=csvdata&startPeriod=2018-01-01"
    ),
    "fetch_date": fetch_date,
    "sha256": h,
    "intended_use": (
        "Daily EUR/USD reference exchange rate; covariate in MIDAS imputation "
        "of daily HICP inflation per Amendment 2 Decision 4 (PAP §9 / "
        "blueprint §6.2.2)"
    ),
    "license_note": (
        "ECB open data; ECB Terms of Use; free for research and educational use"
    ),
    "parent_repo_equivalent_id_if_any": None,
}

upsert_manifest(entry)
print(f"Registered eurostat_eurusd_daily: sha256={h[:16]}...")
