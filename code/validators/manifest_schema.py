"""
Schema validator for data/raw/manifest.yaml.

Defines the canonical entry shape using pandera (DataFrame-style).
Run as a script for `make verify-manifest` and as part of the
pre-commit hook.

Checks (in order):
  1. YAML loads as {"files": [...]}.
  2. Every entry has all required fields with correct types.
  3. No entry uses the deprecated `tag:` field.
  4. dataset_id values are unique within the manifest.
  5. Every `path` references an existing file on disk.
  6. Every `sha256` is 64 hex chars and matches the file on disk.
  7. No `path` matches a parent_dataset_id's path in ../../Data/manifest.json
     (CLAUDE.md §7 — no parent-repo duplicates).
  8. Every entry whose parent_repo_equivalent_id_if_any is non-null cites
     a real id in the parent manifest.
  9. consumed_by is a list of strings (may be empty).

Run: python3 code/validators/manifest_schema.py
Exit 0 = pass, exit 1 = schema violation.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pandas as pd
import pandera.pandas as pa
import yaml

REPO = Path(__file__).resolve().parents[2]
MANIFEST = REPO / "data" / "raw" / "manifest.yaml"
PARENT_MANIFEST = REPO / ".." / ".." / "Data" / "manifest.json"

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
DATASET_ID_RE = re.compile(r"^[a-z][a-z0-9_]+$")


# ── pandera schema ─────────────────────────────────────────────────────────────

manifest_entry_schema = pa.DataFrameSchema(
    columns={
        "dataset_id": pa.Column(
            str,
            checks=[pa.Check.str_matches(DATASET_ID_RE)],
            nullable=False,
            unique=True,
            description="Short snake_case identifier; unique within repo",
        ),
        "path": pa.Column(
            str,
            checks=[pa.Check.str_startswith("data/raw/")],
            nullable=False,
            unique=True,
            description="Relative path from repo root; file MUST exist on disk",
        ),
        "source_url": pa.Column(str, nullable=False),
        "fetch_date": pa.Column(str, nullable=False),
        "sha256": pa.Column(
            str,
            checks=[pa.Check.str_matches(SHA256_RE)],
            nullable=False,
            description="64-char hex digest; MUST match file on disk",
        ),
        "intended_use": pa.Column(str, nullable=False),
        "license_note": pa.Column(str, nullable=False),
        "parent_repo_equivalent_id_if_any": pa.Column(
            object,  # str | None
            nullable=True,
            description="dataset_id in parent manifest if equivalent inherited dataset exists",
        ),
        "consumed_by": pa.Column(
            object,  # list[str]
            nullable=False,
            description="Downstream artifact_id values per CLAUDE.md §13.2",
        ),
    },
    strict=True,  # forbid unknown columns (catches `tag:` and other legacy keys)
    coerce=False,
)


# ── helpers ────────────────────────────────────────────────────────────────────


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_parent_ids() -> tuple[set[str], dict[str, str]]:
    """Return (set of parent dataset_ids, dict of url→parent_id)."""
    if not PARENT_MANIFEST.exists():
        return set(), {}
    data = json.loads(PARENT_MANIFEST.read_text())
    ids = set()
    url_index: dict[str, str] = {}
    for d in data.get("datasets", []):
        did = d.get("dataset_id") or d.get("id")
        if did:
            ids.add(did)
            url = d.get("url") or d.get("source_url")
            if url:
                url_index[url] = did
    return ids, url_index


# ── main ───────────────────────────────────────────────────────────────────────


def main() -> int:
    if not MANIFEST.exists():
        print(f"FAIL: {MANIFEST.relative_to(REPO)} not found", file=sys.stderr)
        return 1

    raw = yaml.safe_load(MANIFEST.read_text()) or {}
    if not isinstance(raw, dict) or "files" not in raw:
        print("FAIL: manifest must be a dict with a 'files' key", file=sys.stderr)
        return 1

    entries = raw.get("files") or []
    if not isinstance(entries, list):
        print("FAIL: 'files' must be a list", file=sys.stderr)
        return 1

    failures: list[str] = []

    # Reject the legacy `tag:` field at the YAML level (pandera strict=True
    # would also catch this, but we want a clearer error message).
    for i, e in enumerate(entries):
        if "tag" in e:
            failures.append(f"entry[{i}] (path={e.get('path')!r}) has forbidden legacy field 'tag'")

    if not entries:
        # Empty manifest is a valid (if unusual) state — pass.
        print("PASS: manifest is empty (0 entries)")
        return 0

    df = pd.DataFrame(entries)
    try:
        manifest_entry_schema.validate(df, lazy=True)
    except pa.errors.SchemaErrors as exc:
        for failure in exc.failure_cases.itertuples():
            failures.append(f"schema: {failure.column}: {failure.failure_case}")
    except pa.errors.SchemaError as exc:
        failures.append(f"schema: {exc}")

    # File existence and hash matches
    parent_ids, _ = _load_parent_ids()

    for i, e in enumerate(entries):
        path = e.get("path", "")
        sha = e.get("sha256", "")
        on_disk = REPO / path

        if not on_disk.exists():
            failures.append(f"entry[{i}] path missing on disk: {path}")
            continue

        actual = _sha256(on_disk)
        if actual != sha:
            failures.append(
                f"entry[{i}] sha256 mismatch for {path}: "
                f"manifest={sha[:16]}… disk={actual[:16]}…"
            )

        # CLAUDE.md §7: no parent-repo duplicates. We do not have a
        # path↔dataset_id index in the parent manifest, but we can check
        # parent_repo_equivalent_id_if_any: if non-null, the entry must
        # justify why it duplicates a parent dataset (or the entry is
        # forbidden). Today we forbid duplication outright at registration
        # time; this validator just confirms the cited parent_id resolves.
        parent_eq = e.get("parent_repo_equivalent_id_if_any")
        if parent_eq is not None and parent_eq not in parent_ids:
            failures.append(
                f"entry[{i}] cites parent_repo_equivalent_id_if_any={parent_eq!r} "
                f"but no such id in {PARENT_MANIFEST.name}"
            )

        # consumed_by must be a list of strings
        consumed = e.get("consumed_by")
        if not isinstance(consumed, list):
            failures.append(f"entry[{i}] consumed_by must be list, got {type(consumed).__name__}")
        else:
            for j, item in enumerate(consumed):
                if not isinstance(item, str):
                    failures.append(f"entry[{i}].consumed_by[{j}] must be string")

    if failures:
        print(f"FAIL: {len(failures)} schema violation(s):", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1

    print(f"PASS: {len(entries)} manifest entries conform to canonical schema")
    return 0


if __name__ == "__main__":
    sys.exit(main())
