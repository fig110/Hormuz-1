"""Fetch E2's FRED real-rate series and persist them (parquet + provenance sidecar).

ONE CONCERN: fetch the five FRED series E2 needs through the documented keyed FRED
JSON API (common.fetch_fred — auditable urllib call, NOT a scrape) and write each to
gold_pivot/data/raw/fred_real_rates/ with a provenance sidecar recording the series
id, the exact API call (key redacted), fetch date, sha256, row count, and coverage.

NO value is fabricated. FRED "." missing markers are dropped by the keyed parser,
never interpolated. If FRED_API_KEY is missing or the host is unreachable the fetch
fails loud (common.DataUnavailable) and nothing is written.

This is a fetcher only. It does NOT touch _manifest.tsv (separate register script)
and does NOT run any estimation. Rerunnable: overwrites its own outputs idempotently.

Run:  FRED_API_KEY=... python3 code/scripts/fetch_e2_fred_series.py
"""
from __future__ import annotations

import hashlib
from datetime import date, timezone, datetime
from pathlib import Path

import pandas as pd

import sys
HERE = Path(__file__).resolve().parents[2]  # gold_pivot/
sys.path.insert(0, str(HERE / "code" / "experiments"))
import common  # noqa: E402

OUT_DIR = HERE / "data" / "raw" / "fred_real_rates"

# series_id -> (human title, role-in-E2)
SERIES = {
    "DFII10": ("10-Year Treasury Inflation-Indexed Security, Constant Maturity (real yield)",
               "E2 real-rate channel (primary): 10y TIPS real yield"),
    "T10YIE": ("10-Year Breakeven Inflation Rate",
               "E2 inflation-expectations channel (primary): 10y breakeven"),
    "DFII5":  ("5-Year Treasury Inflation-Indexed Security, Constant Maturity (real yield)",
               "E2 robustness: 5y TIPS real yield"),
    "T5YIE":  ("5-Year Breakeven Inflation Rate",
               "E2 robustness: 5y breakeven"),
    "DGS2":   ("2-Year Treasury Constant Maturity Rate",
               "E2 robustness: 2y Treasury (short-rate/policy proxy)"),
}

API_CALL_TEMPLATE = ("https://api.stlouisfed.org/fred/series/observations"
                     "?series_id={sid}&api_key=***&file_type=json")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def write_provenance(sid: str, parquet: Path, s: pd.Series, fetch_iso: str) -> Path:
    title, role = SERIES[sid]
    digest = sha256_of(parquet)
    side = parquet.with_suffix(parquet.suffix + ".provenance.md")
    lines = [
        f"# Provenance — {parquet.name}",
        "",
        "- **fetched_from**: FRED keyed JSON API (api.stlouisfed.org) — documented, auditable; not a scrape",
        f"- **series_id**: {sid}",
        f"- **series_title**: {title}",
        f"- **api_call**: {API_CALL_TEMPLATE.format(sid=sid)}",
        f"- **fetch_date**: {fetch_iso}",
        f"- **sha256**: `{digest}`",
        f"- **rows**: {len(s)}, range {s.index.min().date()} .. {s.index.max().date()}",
        "- **kind**: data",
        f"- **role in gold_pivot**: {role}",
        '- **missing-value handling**: FRED "." markers dropped by the keyed parser; NEVER interpolated',
        "- **note**: newly fetched this session from the FRED primary source. NOT copied from the parent repo.",
        "",
    ]
    side.write_text("\n".join(lines))
    return side


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fetch_iso = datetime.now(timezone.utc).date().isoformat()
    summary = []
    for sid in SERIES:
        s = common.fetch_fred(sid)  # keyed route (fails loud if blocked); "." dropped
        df = pd.DataFrame({"date": s.index, "value": s.values})
        parquet = OUT_DIR / f"{sid}_daily.parquet"
        df.to_parquet(parquet, index=False)
        side = write_provenance(sid, parquet, s, fetch_iso)
        digest = sha256_of(parquet)
        summary.append((sid, len(s), s.index.min().date(), s.index.max().date(), digest))
        print(f"WROTE {parquet.name:22s} rows={len(s):5d} "
              f"{s.index.min().date()}..{s.index.max().date()} sha256={digest[:12]}…  +sidecar {side.name}")
    print("\nFETCH COMPLETE — five FRED series persisted with provenance:")
    for sid, n, lo, hi, dg in summary:
        print(f"  {sid:7s} n={n:5d}  {lo}..{hi}  sha256={dg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
