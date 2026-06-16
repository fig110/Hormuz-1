"""Register the E2 FRED series in data/_manifest.tsv (separate concern from fetching).

ONE CONCERN: read the already-fetched parquet files under data/raw/fred_real_rates/,
compute each sha256, and append a manifest row (dest, source, kind, sha256, role) for
any not already present. Idempotent: skips a dest already in the manifest. Does NOT
fetch, does NOT estimate.

Run:  python3 code/scripts/register_e2_fred_series.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]  # gold_pivot/
MANIFEST = HERE / "data" / "_manifest.tsv"
FRED_DIR = HERE / "data" / "raw" / "fred_real_rates"

ROWS = {
    "DFII10": ("FRED keyed JSON API: series_id=DFII10 (10y TIPS real yield)",
               "E2 real-rate channel (primary): 10y TIPS real yield; fetched 2026-06-16"),
    "T10YIE": ("FRED keyed JSON API: series_id=T10YIE (10y breakeven inflation)",
               "E2 inflation-expectations channel (primary): 10y breakeven; fetched 2026-06-16"),
    "DFII5":  ("FRED keyed JSON API: series_id=DFII5 (5y TIPS real yield)",
               "E2 robustness: 5y TIPS real yield; fetched 2026-06-16"),
    "T5YIE":  ("FRED keyed JSON API: series_id=T5YIE (5y breakeven inflation)",
               "E2 robustness: 5y breakeven; fetched 2026-06-16"),
    "DGS2":   ("FRED keyed JSON API: series_id=DGS2 (2y Treasury CMT)",
               "E2 robustness: 2y Treasury (short-rate/policy proxy); fetched 2026-06-16"),
}


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    existing = set()
    text = MANIFEST.read_text()
    for line in text.splitlines():
        if line.strip():
            existing.add(line.split("\t", 1)[0])
    appended = []
    new_lines = []
    for sid, (source, role) in ROWS.items():
        parquet = FRED_DIR / f"{sid}_daily.parquet"
        dest = f"data/raw/fred_real_rates/{sid}_daily.parquet"
        if not parquet.is_file():
            raise SystemExit(f"missing {parquet} — run fetch_e2_fred_series.py first")
        if dest in existing:
            print(f"SKIP (already registered): {dest}")
            continue
        digest = sha256_of(parquet)
        new_lines.append("\t".join([dest, source, "data", digest, role]))
        appended.append((dest, digest))
    if new_lines:
        sep = "" if text.endswith("\n") else "\n"
        MANIFEST.write_text(text + sep + "\n".join(new_lines) + "\n")
    for dest, digest in appended:
        print(f"APPENDED {dest}  sha256={digest[:12]}…")
    print(f"\n{len(appended)} row(s) appended to {MANIFEST.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
