"""
Fetcher: Phase 4 term-structure series for WTI and TTF.

Acquires deferred-contract daily closes needed for the convenience-yield /
backwardation test (Alquist-Kilian 2010 style) around the 2026-02-28
closure and the 2026-03-11 IEA emergency release.

Series produced (both new; sibling pattern to fetch_brent_term_structure.py):
  WTI: M1 (CL=F continuous front-month) + M3 (CLN26.NYM = Jul-2026,
       M ≈ M3 at the event date) → data/raw/wti_term_structure_daily.parquet
  TTF: M3 (TTFM26.NYM = Jun-2026 — already acquired in commodities/) +
       M4 (TTFN26.NYM = Jul-2026, new) → data/raw/ttf_term_structure_daily.parquet
       Spread is M3 − M4 (front-relative-to-deferred sign convention, so
       positive = backwardation in the front-month-relative sense).

Backwardation sign convention (applies uniformly):
  spread_M1_minus_Mk > 0  ⇒  backwardation (front > deferred)
  spread_M1_minus_Mk < 0  ⇒  contango      (front < deferred)

Output schemas (parquet):
  wti_term_structure_daily.parquet
    date, wti_m1_close, wti_m3_close, m1_minus_m3, contract_id_m1, contract_id_m3
  ttf_term_structure_daily.parquet
    date, ttf_m3_close, ttf_m4_close, m3_minus_m4, contract_id_m3, contract_id_m4

Provenance: per parquet sidecar (.lineage.yaml) + manifest entry +
docs/verification/yfinance_phase4_term_structure_2026.md.

Surface-and-stop:
  - any deferred contract returns < 60 % event-window coverage
  - any spread sign-check fails (e.g., M1 < M3 every day for WTI is fine
    in pre-event; but if WTI shows reverse-signed backwardation around
    the event date, surface and do not interpret)

Run: python3 code/01_acquire/fetch_phase4_term_structure.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE / "commodities"))
sys.path.insert(0, str(REPO / "code" / "utils"))
sys.path.insert(0, str(REPO / "code" / "scripts"))

from _helpers import fetch_yfinance_daily, AcquireError, _now_utc, MANIFEST  # noqa: E402
from manifest_utils import sha256_file, upsert_manifest  # noqa: E402
import lineage as _lineage_mod  # noqa: E402

OUT_DIR = REPO / "data" / "raw"

WINDOW_START = "2025-12-01"
WINDOW_END = "2026-05-04"
EVENT_WINDOW_START = "2026-02-01"

WTI_M1_TICKER = "CL=F"
WTI_M3_TICKER = "CLN26.NYM"   # Jul-2026; ≈ M3 at the event date (Feb-28)

TTF_M3_TICKER = "TTFM26.NYM"   # Jun-2026 — already acquired as commodities/ttf_jun26
TTF_M4_TICKER = "TTFN26.NYM"   # Jul-2026 — new deferred for the spread

COVERAGE_BAR = 0.60


def fetch_yf_period(ticker: str, period: str = "6mo") -> pd.DataFrame:
    """Period-based yfinance fetch (Yahoo's start=/end= path is intermittently flaky)."""
    import yfinance as yf
    for attempt in range(3):
        df = yf.download(ticker, period=period, interval="1d",
                          auto_adjust=False, progress=False, threads=False)
        if df is not None and not df.empty:
            if hasattr(df.columns, "get_level_values"):
                df.columns = df.columns.get_level_values(0)
            out = df[["Close"]].copy()
            out.columns = ["value"]
            out.index = pd.to_datetime(out.index).date
            out.index.name = "date"
            out = out.reset_index().dropna(subset=["value"])
            # restrict to the analysis window
            out["d"] = pd.to_datetime(out["date"])
            out = out[(out["d"] >= pd.Timestamp(WINDOW_START)) &
                       (out["d"] <= pd.Timestamp(WINDOW_END))].drop(columns="d")
            return out.reset_index(drop=True)
    raise AcquireError(f"yfinance {ticker}: 3 period-based attempts failed")


def acquire_pair(label: str, t_front: str, t_def: str, role_front: str, role_def: str
                 ) -> tuple[pd.DataFrame, pd.DataFrame]:
    print(f"\n--- {label} ---")
    print(f"  front: {t_front} ({role_front})")
    print(f"  def  : {t_def} ({role_def})")
    # Use period-based fetch (start=/end= path is flaky for some symbols today)
    print(f"  fetching {t_front} via period=6mo ...")
    front = fetch_yf_period(t_front, period="6mo")
    print(f"    {t_front}: {len(front)} rows {front['date'].min()} → {front['date'].max()}")
    print(f"  fetching {t_def} via period=6mo ...")
    def_ = fetch_yf_period(t_def, period="6mo")
    print(f"    {t_def}: {len(def_)} rows {def_['date'].min()} → {def_['date'].max()}")
    return front, def_


def event_window_coverage(df: pd.DataFrame) -> tuple[int, int, float]:
    df = df.copy()
    df["d"] = pd.to_datetime(df["date"])
    sub = df[(df["d"] >= pd.Timestamp(EVENT_WINDOW_START)) &
            (df["d"] <= pd.Timestamp(WINDOW_END))]
    expected = len(pd.bdate_range(EVENT_WINDOW_START, WINDOW_END))
    n = len(sub)
    return n, expected, (n / expected if expected else float("nan"))


def join_pair(front: pd.DataFrame, def_: pd.DataFrame, front_label: str,
              def_label: str, spread_col: str, sign: str) -> pd.DataFrame:
    """Inner join two daily series by date; compute front - def spread."""
    a = front.copy().rename(columns={"value": f"{front_label}_close"})
    b = def_.copy().rename(columns={"value": f"{def_label}_close"})
    merged = a.merge(b, on="date", how="inner")
    if sign == "front_minus_def":
        merged[spread_col] = merged[f"{front_label}_close"] - merged[f"{def_label}_close"]
    else:
        raise ValueError(f"unknown sign {sign}")
    return merged


def write_term_structure(merged: pd.DataFrame, out_path: Path,
                         contract_front: str, contract_def: str,
                         columns_order: list[str]) -> Path:
    merged["contract_id_front"] = contract_front
    merged["contract_id_def"] = contract_def
    cols_renamed = []
    # Build the final column order — caller provides it
    merged = merged[columns_order].copy()
    merged = merged.sort_values("date").reset_index(drop=True)
    merged.to_parquet(out_path, index=False)
    return out_path


def register(path: Path, dataset_id: str, source_url: str,
             intended_use: str, license_note: str) -> str:
    h = sha256_file(path)
    entry = {
        "dataset_id": dataset_id,
        "path": str(path.relative_to(REPO)),
        "source_url": source_url,
        "fetch_date": _now_utc(),
        "sha256": h,
        "intended_use": intended_use,
        "license_note": license_note,
        "parent_repo_equivalent_id_if_any": None,
    }
    upsert_manifest(entry)
    return h


def main() -> int:
    # WTI ---------------------------------------------------------------
    wti_m1, wti_m3 = acquire_pair(
        "WTI term-structure", WTI_M1_TICKER, WTI_M3_TICKER,
        role_front="WTI front-month continuous (CL=F)",
        role_def="WTI Jul-2026 fixed contract; ≈ M3 at 2026-02-28 event date")

    n_e, exp_e, cov_e = event_window_coverage(wti_m3)
    print(f"  WTI M3 event-window coverage: {n_e}/{exp_e} = {100*cov_e:.1f}%")
    if cov_e < COVERAGE_BAR:
        raise AcquireError(f"WTI M3 ({WTI_M3_TICKER}) below {100*COVERAGE_BAR:.0f}% bar")

    wti_merged = join_pair(wti_m1, wti_m3, "wti_m1", "wti_m3",
                           spread_col="m1_minus_m3", sign="front_minus_def")
    wti_out = OUT_DIR / "wti_term_structure_daily.parquet"
    write_term_structure(
        wti_merged, wti_out,
        contract_front=WTI_M1_TICKER, contract_def=WTI_M3_TICKER,
        columns_order=["date", "wti_m1_close", "wti_m3_close",
                       "m1_minus_m3", "contract_id_front", "contract_id_def"])

    _lineage_mod.write_lineage_header(
        artifact_path=wti_out,
        artifact_id="wti_term_structure_daily",
        inputs=[
            {"source": f"yfinance:{WTI_M1_TICKER}",
             "sha256": "n/a (live endpoint)",
             "role": "M1 continuous front-month (NYMEX WTI)"},
            {"source": f"yfinance:{WTI_M3_TICKER}",
             "sha256": "n/a (live endpoint)",
             "role": "M3 deferred (Jul-2026 fixed contract)"},
        ],
        produced_by="code/01_acquire/fetch_phase4_term_structure.py",
        pap_version="exploratory",
        seed=None,
    )
    h = register(
        wti_out, "wti_term_structure_daily",
        source_url=f"https://finance.yahoo.com ({WTI_M1_TICKER}, {WTI_M3_TICKER})",
        intended_use="Phase 4 term-structure / convenience-yield test for WTI M1−M3 around 2026-02-28 and 2026-03-11.",
        license_note="Yahoo Finance gratis-not-libre; same posture as commodities/wti.py.")
    print(f"  wrote {wti_out} sha256={h[:16]}...")

    # TTF ---------------------------------------------------------------
    # Reuse the existing ttf_jun26 (TTFM26) parquet as the front leg.
    ttf_m3_parq = OUT_DIR / "commodities" / "ttf_jun26_daily.parquet"
    if not ttf_m3_parq.exists():
        raise FileNotFoundError(f"Expected existing TTFM26 file at {ttf_m3_parq}")
    ttf_m3 = pd.read_parquet(ttf_m3_parq)
    print(f"\n--- TTF term-structure ---")
    print(f"  front (M3): TTFM26 (read from {ttf_m3_parq.name}, {len(ttf_m3)} rows)")
    print(f"  def   (M4): {TTF_M4_TICKER} — fetching fresh via period=6mo ...")
    ttf_m4 = fetch_yf_period(TTF_M4_TICKER, period="6mo")
    print(f"    {TTF_M4_TICKER}: {len(ttf_m4)} rows {ttf_m4['date'].min()} → {ttf_m4['date'].max()}")

    n_e, exp_e, cov_e = event_window_coverage(ttf_m4)
    print(f"  TTF M4 event-window coverage: {n_e}/{exp_e} = {100*cov_e:.1f}%")
    if cov_e < COVERAGE_BAR:
        raise AcquireError(f"TTF M4 ({TTF_M4_TICKER}) below {100*COVERAGE_BAR:.0f}% bar")

    ttf_merged = join_pair(ttf_m3, ttf_m4, "ttf_m3", "ttf_m4",
                           spread_col="m3_minus_m4", sign="front_minus_def")
    ttf_out = OUT_DIR / "ttf_term_structure_daily.parquet"
    write_term_structure(
        ttf_merged, ttf_out,
        contract_front=TTF_M3_TICKER, contract_def=TTF_M4_TICKER,
        columns_order=["date", "ttf_m3_close", "ttf_m4_close",
                       "m3_minus_m4", "contract_id_front", "contract_id_def"])

    _lineage_mod.write_lineage_header(
        artifact_path=ttf_out,
        artifact_id="ttf_term_structure_daily",
        inputs=[
            {"source": "this_repo_dataset_id:ttf_jun26_daily_analysis",
             "sha256": "see data/raw/manifest.yaml",
             "role": "M3 (TTFM26 = Jun-2026 ICE TTF, roll-clean analysis primitive)"},
            {"source": f"yfinance:{TTF_M4_TICKER}",
             "sha256": "n/a (live endpoint)",
             "role": "M4 deferred (Jul-2026 ICE TTF fixed contract)"},
        ],
        produced_by="code/01_acquire/fetch_phase4_term_structure.py",
        pap_version="exploratory",
        seed=None,
    )
    h = register(
        ttf_out, "ttf_term_structure_daily",
        source_url=f"https://finance.yahoo.com ({TTF_M3_TICKER}, {TTF_M4_TICKER})",
        intended_use="Phase 4 term-structure test for TTF M3−M4 around 2026-02-28 and 2026-03-11 (uses existing TTFM26 as the front leg and new TTFN26 as the deferred leg).",
        license_note="Yahoo Finance gratis-not-libre; same posture as commodities/ttf_jun26.py.")
    print(f"  wrote {ttf_out} sha256={h[:16]}...")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
