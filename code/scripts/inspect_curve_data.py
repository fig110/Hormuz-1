"""Inspect the committed futures-curve parquets: columns, coverage, contracts held.
Read-only. Fail-loud reporting of what is / is not present. No fabrication."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "papers" / "flagship" / "replication" / "data" / "raw"
FILES = {
    "brent": "brent_term_structure_daily.parquet",
    "wti": "wti_term_structure_daily.parquet",
    "ttf": "ttf_term_structure_daily.parquet",
}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    for name, fn in FILES.items():
        p = RAW / fn
        df = pd.read_parquet(p)
        dcol = [c for c in df.columns if "date" in c.lower()][0]
        d = pd.to_datetime(df[dcol])
        print(f"=== {name}: {fn} ===")
        print(f"  sha256={sha256(p)[:16]}...  rows={len(df)}")
        print(f"  columns={list(df.columns)}")
        print(f"  coverage={d.min().date()}..{d.max().date()}")
        # non-date numeric columns = the contracts/spreads held
        numcols = [c for c in df.columns if c != dcol]
        print(f"  series columns: {numcols}")
        print(df.head(2).to_string(index=False))
        print()


if __name__ == "__main__":
    main()
