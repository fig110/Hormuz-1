"""
Session 3.5 manifest cleanup.

1. Remove 4 parent-repo duplicate entries (ovx_index, brent_daily, vix_index, hicp_ea_cp00).
   Per CLAUDE.md §7: inherited data referenced via parent_dataset_id, not re-listed here.
2. Remove 1 dropped entry (itraxx_crossover): DROPPED by PI — registration friction;
   risk dimensions covered by MOVE/OVX/VIX.
3. Correct brent_intraday_5m source_url: actual ticker is CL=F (WTI), not BZ=F (Brent).
   PI decision required on CL=F acceptability for §6.2.3 war-risk premium imputation.

Run: python3 code/scripts/session35_manifest_cleanup.py
"""
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import load_manifest, save_manifest

data = load_manifest()
files = data.get("files", [])

DROP_PATHS = {
    "data/raw/A/ovx_index.csv",
    "data/raw/A/brent_daily.csv",
    "data/raw/A/vix_index.csv",
    "data/raw/B/hicp_ea_cp00.csv",
    "data/raw/B/itraxx_crossover.csv",
}

removed = []
updated = []
kept = []

for entry in files:
    path = entry.get("path", "")
    if path in DROP_PATHS:
        tag = entry.get("tag") or entry.get("dataset_id") or path
        removed.append(tag)
        continue

    if path == "data/raw/A/brent_intraday_5m.csv":
        entry["source_url"] = (
            "https://finance.yahoo.com (via yfinance CL=F ticker, interval=5m, period=60d)"
            " — NOTE: BZ=F (Brent) returned empty; CL=F (WTI) used as proxy."
            " PI decision required on CL=F acceptability for §6.2.3 war-risk premium imputation."
        )
        entry["intended_use"] = (
            "Intraday WTI crude 5-min bars (CL=F proxy for Brent BZ=F); Defense 3 intraday"
            " window exclusion-restriction test (PAP §6 Defense 3)."
            " PROXY — PI must confirm WTI acceptable before frozen promotion."
        )
        updated.append(path)

    kept.append(entry)

data["files"] = kept
save_manifest(data)

print(f"Removed {len(removed)} entries: {removed}")
print(f"Updated {len(updated)} entries: {updated}")
print(f"Remaining entries: {len(kept)}")
