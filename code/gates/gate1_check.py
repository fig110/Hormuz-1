"""
Gate 1: Data readiness check.
Runs automatically via /gate1 slash command.

Criteria (PAP §13, target Week 4):
  G1.1  All Block A series downloaded and hashed in manifest
  G1.2  All Block B series downloaded and hashed in manifest
  G1.3  Blocks C–G: either downloaded or access request submitted with PENDING entry
  G1.4  manifest.yaml has no entries with sha256 mismatch
  G1.5  code/01_acquire/event_dates.yaml exists with at least Hormuz 2026 event date
"""

import sys
import hashlib
import json
from pathlib import Path
import yaml

REPO = Path(__file__).resolve().parents[2]
MANIFEST = REPO / "data" / "raw" / "manifest.yaml"
EVENT_DATES = REPO / "code" / "01_acquire" / "event_dates.yaml"

BLOCK_A_REQUIRED = [
    "ais_hormuz",
    "jwc_circulars",
    "move_index",
    "ovx_index",
    "brent_daily",
]

BLOCK_B_REQUIRED = [
    "bundesbank_wai",
    "eurostat_ipi",
    "eurocoin",
    "hicp_flash",
    "stoxx600",
    "itraxx_crossover",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest():
    if not MANIFEST.exists():
        return []
    with open(MANIFEST) as f:
        data = yaml.safe_load(f)
    return data.get("files", []) or []


def check_g1_1_block_a(entries):
    """All Block A series downloaded and hashed."""
    tags = {e.get("tag", "") for e in entries if e.get("sha256") != "PENDING"}
    missing = [s for s in BLOCK_A_REQUIRED if s not in tags]
    return missing


def check_g1_2_block_b(entries):
    """All Block B series downloaded and hashed."""
    tags = {e.get("tag", "") for e in entries if e.get("sha256") != "PENDING"}
    missing = [s for s in BLOCK_B_REQUIRED if s not in tags]
    return missing


def check_g1_3_blocks_cfg(entries):
    """Blocks C-G: downloaded or PENDING access request."""
    tags = {e.get("tag", "") for e in entries}
    blocks_cfg = ["oecd_icio", "adb_mrio", "atalay_replication", "eia_spr",
                  "eu_silc_request", "wid_world", "suez2021_ais", "bab_el_mandeb"]
    missing = [s for s in blocks_cfg if s not in tags]
    return missing


def check_g1_4_sha256(entries):
    """Recompute sha256 for all non-PENDING files; flag mismatches."""
    mismatches = []
    for e in entries:
        if e.get("sha256") == "PENDING":
            continue
        path = REPO / e.get("path", "")
        if not path.exists():
            mismatches.append(f"{e.get('path')}: file missing from disk")
            continue
        actual = sha256_file(path)
        expected = e.get("sha256", "")
        if actual != expected:
            mismatches.append(
                f"{e.get('path')}: expected {expected[:16]}... got {actual[:16]}..."
            )
    return mismatches


def check_g1_5_event_dates():
    """event_dates.yaml must exist with Hormuz 2026 event."""
    if not EVENT_DATES.exists():
        return ["code/01_acquire/event_dates.yaml does not exist"]
    with open(EVENT_DATES) as f:
        dates = yaml.safe_load(f) or {}
    if "hormuz_2026" not in dates:
        return ["event_dates.yaml missing 'hormuz_2026' key"]
    return []


def main():
    entries = load_manifest()

    results = {}
    all_pass = True

    g1_1 = check_g1_1_block_a(entries)
    results["G1.1 Block A complete"] = ("FAIL", g1_1) if g1_1 else ("PASS", [])
    if g1_1:
        all_pass = False

    g1_2 = check_g1_2_block_b(entries)
    results["G1.2 Block B complete"] = ("FAIL", g1_2) if g1_2 else ("PASS", [])
    if g1_2:
        all_pass = False

    g1_3 = check_g1_3_blocks_cfg(entries)
    results["G1.3 Blocks C-G registered"] = ("FAIL", g1_3) if g1_3 else ("PASS", [])
    if g1_3:
        all_pass = False

    g1_4 = check_g1_4_sha256(entries)
    results["G1.4 SHA256 integrity"] = ("FAIL", g1_4) if g1_4 else ("PASS", [])
    if g1_4:
        all_pass = False

    g1_5 = check_g1_5_event_dates()
    results["G1.5 Event dates file"] = ("FAIL", g1_5) if g1_5 else ("PASS", [])
    if g1_5:
        all_pass = False

    print("\n=== GATE 1: DATA READINESS ===\n")
    for criterion, (status, details) in results.items():
        print(f"  {status}  {criterion}")
        for d in details:
            print(f"        → {d}")

    print()
    if all_pass:
        print("GATE 1: PASS — proceed to Phase 2 (imputation)")
        sys.exit(0)
    else:
        print("GATE 1: FAIL — address blockers above before proceeding")
        sys.exit(1)


if __name__ == "__main__":
    main()
