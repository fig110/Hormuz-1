"""
Shared utilities for manifest registration scripts.
Imported by code/scripts/register_*.py — must not fetch data.
"""
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw"
MANIFEST = RAW / "manifest.yaml"
FAILURES = REPO / "docs" / "acquisition_failures.md"

_HEADER = (
    "# data/raw/manifest.yaml — provenance registry for data this repo fetches\n"
    "#\n"
    "# Schema per entry:\n"
    '#   dataset_id:                    short snake_case identifier (replaces legacy "tag" field)\n'
    "#   path:                          relative path from repo root\n"
    "#   source_url:                    direct URL used for download\n"
    "#   fetch_date:                    ISO 8601 datetime of download\n"
    "#   sha256:                        hex digest of file on disk; recompute with sha256sum\n"
    "#   intended_use:                  one-sentence description of how this file feeds the analysis\n"
    "#   license_note:                  terms of use / redistribution restrictions\n"
    "#   parent_repo_equivalent_id_if_any: dataset_id in ../../Data/manifest.json if an equivalent\n"
    "#                                     inherited dataset exists (null otherwise)\n"
    "#\n"
    "# Authoritative provenance for INHERITED data is ../../Data/manifest.json.\n"
    "# Only files fetched by THIS repo appear here.\n"
    "\n"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest() -> dict:
    if not MANIFEST.exists():
        return {"files": []}
    with open(MANIFEST) as f:
        data = yaml.safe_load(f)
    return data or {"files": []}


def save_manifest(data: dict) -> None:
    with open(MANIFEST, "w") as f:
        f.write(_HEADER)
        yaml.dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)


def upsert_manifest(entry: dict) -> None:
    """Insert or update manifest entry matched by path. Preserves header comments.

    Enforces canonical schema defaults (Session 3.9 / CLAUDE.md §7):
      - drops legacy `tag:` field if present
      - adds `consumed_by: []` if absent (CLAUDE.md §13.2)
      - adds `parent_repo_equivalent_id_if_any: null` if absent
    """
    entry = dict(entry)
    entry.pop("tag", None)
    entry.setdefault("consumed_by", [])
    entry.setdefault("parent_repo_equivalent_id_if_any", None)

    data = load_manifest()
    files = data.setdefault("files", [])
    for i, e in enumerate(files):
        if e.get("path") == entry["path"]:
            files[i].update(entry)
            save_manifest(data)
            print(f"  manifest: updated entry for {entry['path']}")
            return
    files.append(entry)
    save_manifest(data)
    print(f"  manifest: added entry for {entry['path']}")


def log_acquisition_failure(
    dataset_id: str,
    attempted_url: str,
    failure_mode: str,
    suggested_action: str,
) -> None:
    """Append a row to docs/acquisition_failures.md."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    needs_header = not FAILURES.exists()
    with open(FAILURES, "a") as f:
        if needs_header:
            f.write(
                "# docs/acquisition_failures.md\n\n"
                "Phase 4 acquisition failures. Each row: dataset_id, attempted URL, "
                "failure mode, ISO 8601 timestamp, suggested next action.\n\n"
                "| dataset_id | attempted_url | failure_mode | timestamp | suggested_action |\n"
                "|---|---|---|---|---|\n"
            )
        short_url = attempted_url[:80] + "..." if len(attempted_url) > 80 else attempted_url
        f.write(
            f"| {dataset_id} | {short_url} | {failure_mode} | {ts} | {suggested_action} |\n"
        )
    print(f"  FAILURE logged: {dataset_id} — {failure_mode}")
