"""
Session 3.9 manifest cleanup.

Purpose: rewrite data/raw/manifest.yaml so every entry conforms uniformly to
the canonical schema before Session 4 imputation pipelines start reading it.

Actions:
  1. Remove all 14 non-canonical entries (DUPLICATE, PENDING-DROPPED,
     PENDING-LIVE, SUPERSEDED — see Session 3.9 reply for the inventory).
  2. For the 4 canonical entries (move_index, stoxx600_daily, ecb_ces,
     brent_intraday_5m): normalise field order, drop any residual `tag` key,
     ensure consumed_by: [] is present.
  3. Recompute sha256 for each surviving entry and confirm match against disk.

Run: python3 code/scripts/session39_manifest_cleanup.py
"""
from pathlib import Path
import hashlib
import sys

import yaml

REPO = Path(__file__).resolve().parents[2]
MANIFEST = REPO / "data" / "raw" / "manifest.yaml"

# The four entries that survive Session 3.9 cleanup.
KEEP = {
    "data/raw/A/move_index.csv",
    "data/raw/B/stoxx600_daily.csv",
    "data/raw/F/ecb_ces.csv",
    "data/raw/A/brent_intraday_5m.csv",
}

# Canonical field order (writer follows this for every entry).
FIELD_ORDER = [
    "dataset_id",
    "path",
    "source_url",
    "fetch_date",
    "sha256",
    "intended_use",
    "license_note",
    "parent_repo_equivalent_id_if_any",
    "consumed_by",
]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalise(entry: dict) -> dict:
    """Drop legacy keys, enforce field order, ensure consumed_by exists."""
    e = dict(entry)
    e.pop("tag", None)  # legacy field — drop everywhere
    e.setdefault("consumed_by", [])
    e.setdefault("parent_repo_equivalent_id_if_any", None)
    out = {k: e[k] for k in FIELD_ORDER if k in e}
    extra = {k: v for k, v in e.items() if k not in FIELD_ORDER}
    out.update(extra)  # preserve unknown keys in case of forward-compat fields
    return out


def main():
    if not MANIFEST.exists():
        print(f"ERROR: {MANIFEST} not found", file=sys.stderr)
        sys.exit(1)

    data = yaml.safe_load(MANIFEST.read_text()) or {"files": []}
    before = len(data.get("files", []))

    survivors = []
    for entry in data.get("files", []):
        path = entry.get("path")
        if path not in KEEP:
            continue

        on_disk = REPO / path
        if not on_disk.exists():
            print(f"FAIL: kept entry references missing file: {path}", file=sys.stderr)
            sys.exit(2)
        recomputed = sha256_file(on_disk)
        if entry.get("sha256") != recomputed:
            print(
                f"FAIL: sha256 mismatch for {path}: "
                f"manifest={entry.get('sha256')[:16]}… disk={recomputed[:16]}…",
                file=sys.stderr,
            )
            sys.exit(3)

        survivors.append(normalise(entry))

    if len(survivors) != len(KEEP):
        kept_paths = {s["path"] for s in survivors}
        missing = KEEP - kept_paths
        print(f"FAIL: expected {len(KEEP)} surviving entries, got {len(survivors)}; "
              f"missing: {sorted(missing)}", file=sys.stderr)
        sys.exit(4)

    # Sort by dataset_id for deterministic output
    survivors.sort(key=lambda e: e["dataset_id"])

    write_manifest({"files": survivors})

    print(f"Removed {before - len(survivors)} entries; kept {len(survivors)}.")
    for s in survivors:
        print(f"  KEEP: {s['dataset_id']}  ({s['sha256'][:16]}…)")


def write_manifest(data: dict) -> None:
    """Write manifest with the canonical header block."""
    header = (
        "# data/raw/manifest.yaml — provenance registry for data this repo fetches\n"
        "#\n"
        "# Canonical schema (Session 3.9 — last updated 2026-05-05).\n"
        "# Validated by code/validators/manifest_schema.py and `make verify-manifest`.\n"
        "#\n"
        "# Required fields (every entry):\n"
        "#   dataset_id            : str    — short snake_case identifier; unique within repo\n"
        "#   path                  : str    — relative path from repo root; file MUST exist on disk\n"
        "#   source_url            : str    — direct URL or fetch endpoint used at acquisition\n"
        "#   fetch_date            : str    — ISO 8601 datetime (UTC) of fetch\n"
        "#   sha256                : str    — 64-char hex digest; MUST match file on disk\n"
        "#   intended_use          : str    — one-sentence description; cite blueprint § / PAP § where applicable\n"
        "#   license_note          : str    — terms of use / redistribution restrictions\n"
        "#   parent_repo_equivalent_id_if_any : str|null — dataset_id in ../../Data/manifest.json if equivalent inherited dataset exists; null otherwise\n"
        "#   consumed_by           : list[str] — downstream artifact_id values (CLAUDE.md §13.2); [] if none yet\n"
        "#\n"
        "# Forbidden:\n"
        "#   - `tag:` field (legacy; replaced by `dataset_id:`)\n"
        "#   - PENDING placeholders (manifest entries imply file-on-disk; planned fetches live in code/01_acquire/)\n"
        "#   - duplicates of any parent_dataset_id in ../../Data/manifest.json (CLAUDE.md §7)\n"
        "#\n"
        "# Authoritative provenance for INHERITED data is ../../Data/manifest.json.\n"
        "# Only files fetched by THIS repo appear here.\n"
        "\n"
    )
    with open(MANIFEST, "w") as f:
        f.write(header)
        yaml.dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)


if __name__ == "__main__":
    main()
