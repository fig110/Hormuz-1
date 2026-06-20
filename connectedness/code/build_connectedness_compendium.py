"""
Assemble the connectedness compendium: copy + hash-verify the reusable series
from gold_pivot/ (read-only reference) into connectedness/, per PROJECT_SPEC §3/§7.

One concern: COPY each reusable input byte-for-byte, verify sha256(copy)==
sha256(source) (and, where a recorded sidecar hash exists, ==recorded), extract
each parquet's coverage range, write a provenance sidecar, and emit
_manifest.tsv plus the DATA_PROVENANCE.md REUSED table. Originals in gold_pivot/
are never edited. NO value is fabricated, interpolated, or substituted.

Run: python3 connectedness/code/build_connectedness_compendium.py
"""
from __future__ import annotations

import hashlib
import shutil
from datetime import date
from pathlib import Path

import pandas as pd

CONN = Path(__file__).resolve().parents[1]          # connectedness/
ROOT = CONN.parent                                   # Route 0 - scratch/
GP = ROOT / "gold_pivot"

ASSEMBLY_DATE = date.today().isoformat()

# (src_rel_to_GP, dest_rel_to_CONN, series_id, human_name, primary_source, method)
PLAN: list[tuple[str, str, str, str, str, str]] = [
    # Xt transit-collapse intensity
    ("data/processed/transit_collapse_intensity_daily.parquet",
     "data/processed/transit_collapse_intensity_daily.parquet",
     "Xt_transit_collapse", "Transit-collapse intensity Xt = -log(n_t/n_bar)",
     "PortWatch AIS tanker-transit counts across the Hormuz cordon",
     "constructed (construct_X.py); see gold_pivot provenance"),
    # gold
    ("data/raw/commodities/gold_daily.parquet", "data/raw/gold_daily.parquet",
     "gold_daily", "COMEX gold front-month daily", "Yahoo Finance ticker GC=F", "yfinance"),
    # FX (6, FRED H.10)
    ("data/raw/fx/fx_jpy_usd_fred.parquet", "data/raw/fx/fx_jpy_usd_fred.parquet",
     "USDJPY", "USD/JPY (yen per USD)", "FRED DEXJPUS", "FRED H.10"),
    ("data/raw/fx/fx_usd_eur_fred.parquet", "data/raw/fx/fx_usd_eur_fred.parquet",
     "USDEUR", "USD per EUR", "FRED DEXUSEU", "FRED H.10"),
    ("data/raw/fx/fx_cad_usd_fred.parquet", "data/raw/fx/fx_cad_usd_fred.parquet",
     "USDCAD", "CAD per USD", "FRED DEXCAUS", "FRED H.10"),
    ("data/raw/fx/fx_usd_gbp_fred.parquet", "data/raw/fx/fx_usd_gbp_fred.parquet",
     "USDGBP", "USD per GBP", "FRED DEXUSUK", "FRED H.10"),
    ("data/raw/fx/fx_chf_usd_fred.parquet", "data/raw/fx/fx_chf_usd_fred.parquet",
     "USDCHF", "CHF per USD", "FRED DEXSZUS", "FRED H.10"),
    ("data/raw/fx/fx_usd_aud_fred.parquet", "data/raw/fx/fx_usd_aud_fred.parquet",
     "USDAUD", "USD per AUD", "FRED DEXUSAL", "FRED H.10"),
    # FRED real-rate block (5) — newly fetched into gold_pivot on 2026-06-16
    ("data/raw/fred_real_rates/DFII10_daily.parquet", "data/raw/fred_real_rates/DFII10_daily.parquet",
     "DFII10", "10y TIPS real yield", "FRED DFII10", "FRED keyed JSON API (2026-06-16)"),
    ("data/raw/fred_real_rates/T10YIE_daily.parquet", "data/raw/fred_real_rates/T10YIE_daily.parquet",
     "T10YIE", "10y breakeven inflation", "FRED T10YIE", "FRED keyed JSON API (2026-06-16)"),
    ("data/raw/fred_real_rates/DFII5_daily.parquet", "data/raw/fred_real_rates/DFII5_daily.parquet",
     "DFII5", "5y TIPS real yield", "FRED DFII5", "FRED keyed JSON API (2026-06-16)"),
    ("data/raw/fred_real_rates/T5YIE_daily.parquet", "data/raw/fred_real_rates/T5YIE_daily.parquet",
     "T5YIE", "5y breakeven inflation", "FRED T5YIE", "FRED keyed JSON API (2026-06-16)"),
    ("data/raw/fred_real_rates/DGS2_daily.parquet", "data/raw/fred_real_rates/DGS2_daily.parquet",
     "DGS2", "2y Treasury CMT", "FRED DGS2", "FRED keyed JSON API (2026-06-16)"),
    # commodity panel the network reuses (7, per session task)
    ("data/raw/commodities/brent_daily.parquet", "data/raw/commodities/brent_daily.parquet",
     "brent", "Brent crude daily", "FRED DCOILBRENTEU", "FRED"),
    ("data/raw/commodities/wti_daily.parquet", "data/raw/commodities/wti_daily.parquet",
     "wti", "WTI crude daily", "FRED DCOILWTICO", "FRED"),
    ("data/raw/commodities/diesel_daily.parquet", "data/raw/commodities/diesel_daily.parquet",
     "diesel", "NY Harbor ULSD diesel daily", "FRED DDFUELNYH", "FRED"),
    ("data/raw/commodities/henry_hub_daily.parquet", "data/raw/commodities/henry_hub_daily.parquet",
     "henry_hub", "Henry Hub natural gas daily", "FRED DHHNGSP", "FRED"),
    ("data/raw/commodities/ttf_jun26_daily.parquet", "data/raw/commodities/ttf_jun26_daily.parquet",
     "ttf_jun26", "TTF roll-clean Jun-2026 (European LNG)", "Yahoo TTFM26.NYM", "yfinance"),
    ("data/raw/commodities/jkm_daily.parquet", "data/raw/commodities/jkm_daily.parquet",
     "jkm", "JKM naive front-month (Asian LNG, ROLL-UNVERIFIED)", "Yahoo JKM=F", "yfinance"),
    ("data/raw/commodities/cbot_wheat_daily.parquet", "data/raw/commodities/cbot_wheat_daily.parquet",
     "cbot_wheat", "CBOT wheat daily", "Yahoo ZW=F", "yfinance"),
]


def sha256_of(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def recorded_sha(side: Path) -> str | None:
    if not side.is_file():
        return None
    for line in side.read_text().splitlines():
        low = line.lower()
        if "sha256" in low and "`" in line:
            return line.split("`")[1].strip()
    return None


def coverage(parquet: Path) -> str:
    df = pd.read_parquet(parquet)
    cand = [c for c in df.columns if str(c).lower() in ("date", "index", "datetime")]
    if cand:
        s = pd.to_datetime(df[cand[0]])
    elif isinstance(df.index, pd.DatetimeIndex):
        s = df.index.to_series()
    else:
        # first column parseable as datetime
        s = pd.to_datetime(df[df.columns[0]], errors="coerce")
    s = s.dropna()
    return f"{s.min().date()}..{s.max().date()}" if len(s) else "unknown"


def main() -> int:
    rows = []
    problems = []
    for src_rel, dest_rel, sid, name, primary, method in PLAN:
        src = GP / src_rel
        dest = CONN / dest_rel
        if not src.is_file():
            problems.append((sid, f"SOURCE MISSING {src_rel}"))
            continue
        src_hash = sha256_of(src)
        rec = recorded_sha(src.with_suffix(src.suffix + ".provenance.md"))
        if rec and rec != src_hash:
            problems.append((sid, f"recorded-sha mismatch {rec[:12]} != live {src_hash[:12]}"))
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        if sha256_of(dest) != src_hash:
            problems.append((sid, "copy hash mismatch"))
            continue
        cov = coverage(dest)
        # provenance sidecar (records BOTH gold_pivot source path AND primary source, per spec 3.1)
        side = dest.with_suffix(dest.suffix + ".provenance.md")
        side.write_text(
            f"# Provenance — {dest.name}\n\n"
            f"- **series_id**: {sid}\n"
            f"- **human_name**: {name}\n"
            f"- **primary_source**: {primary}\n"
            f"- **acquisition_method**: {method}\n"
            f"- **reused_from (gold_pivot path)**: `gold_pivot/{src_rel}`\n"
            f"- **coverage**: {cov}\n"
            f"- **sha256**: `{src_hash}`\n"
            f"- **copy_verified**: sha256(copy)==sha256(source)"
            f"{' ==recorded' if rec else ''} at assembly ({ASSEMBLY_DATE})\n"
            f"- **status**: REUSED (copied verbatim; gold_pivot original untouched)\n"
        )
        rows.append((sid, name, primary, method, cov, src_hash, dest_rel))

    # _manifest.tsv
    (CONN / "data").mkdir(parents=True, exist_ok=True)
    man = ["series_id\thuman_name\tprimary_source\tmethod\tcoverage\tsha256\tdest"]
    man += ["\t".join([r[0], r[1], r[2], r[3], r[4], r[5], r[6]]) for r in rows]
    (CONN / "data" / "_manifest.tsv").write_text("\n".join(man) + "\n")

    # DATA_PROVENANCE.md REUSED table fragment (the doc wrapper is written separately)
    tbl = ["| series_id | primary_source | method | coverage | sha256 (prefix) | reused/new |",
           "|---|---|---|---|---|---|"]
    for sid, name, primary, method, cov, h, _ in rows:
        tbl.append(f"| `{sid}` ({name}) | {primary} | {method} | {cov} | `{h[:12]}…` | REUSED |")
    (CONN / "data" / "_provenance_reused_table.md").write_text("\n".join(tbl) + "\n")

    print(f"copied {len(rows)}/{len(PLAN)} series, all hash-verified")
    if problems:
        print("\n*** SURFACE-AND-STOP ***")
        for sid, why in problems:
            print(f"  {sid}: {why}")
        return 1
    print("manifest -> connectedness/data/_manifest.tsv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
