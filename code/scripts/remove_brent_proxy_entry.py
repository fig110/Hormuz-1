"""
Remove brent_intraday_5m entry from data/raw/manifest.yaml.

The file was CL=F (WTI) mislabeled as Brent intraday. PI decision: drop it.
A clean BZ=F fetch will re-add the entry if successful.

Run: python3 code/scripts/remove_brent_proxy_entry.py
"""
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from manifest_utils import load_manifest, save_manifest

data = load_manifest()
before = len(data.get("files", []))
data["files"] = [
    e for e in data.get("files", [])
    if e.get("path") != "data/raw/A/brent_intraday_5m.csv"
]
after = len(data["files"])
save_manifest(data)
print(f"Removed {before - after} entry/entries. Remaining: {after}")
