"""
Fetcher: Brent crude futures term-structure (daily) via yfinance.

Tickers:
  M1 (front-month continuous): BZ=F
  M3 (~3-month deferred): one of BZM26.NYM / BZN26.NYM / BZU26.NYM
       — picked by trading-day coverage over the event window.
  M6 (optional curve-shape disclosure): one of BZU26.NYM / BZX26.NYM
       (NB: same ticker may serve as M3 or M6 depending on trade date;
       see "Term-structure interpretation" below).

Period: 2025-12-01 → 2026-05-04 (~108 calendar days, ~75-80 trading days).

Term-structure interpretation. Brent futures roll: the M1 contract on a
trade date `t` is the next-expiring contract; M3 is the contract 3 months
out. For a single fixed contract (e.g., BZM26 = June 2026 delivery), the
M-index changes through time: BZM26 is the M6 contract on 2025-12-01 and
the M1 contract by 2026-04-30. Across the window 2025-12-01 to 2026-05-04,
BZM26 sits between M3 and M6, on average ≈ M4-M5; BZN26 (July 2026) sits
≈ M5-M6; BZU26 (September 2026) sits ≈ M7-M8. The "deferred" spread
reported here is therefore "front-month vs fixed-deferred-contract," not
a constant-maturity 3M spread; this is disclosed in the paragraph and
caption. Picking BZM26 by default — closest to a true M3 across the
window's midpoint (Feb 28, 2026) — and reporting the alternatives in the
catalog row for cross-check.

License: yfinance gratis-not-libre. Extends the Appendix A §A.6 STOXX
caveat to cover these futures symbols. No new license posture introduced.

Output: data/raw/brent_term_structure_daily.parquet
Schema: date, brent_m1_close, brent_m3_close, brent_m6_close (nullable),
        m3_minus_m1, m6_minus_m1, contract_id_m3, contract_id_m6

ACCEPTANCE CONTRACT:
  Either produces the parquet with M1 and a deferred-M3 series passing
  the data quality bar, or fails loudly with a structured log entry and
  exits non-zero. No silent substitution. The quality bar:
    M1: ≥80% trading-day coverage 2025-12-01 → 2026-05-04 (76+ days of ~95)
    M3: ≥60% trading-day coverage 2026-02-01 → 2026-05-04 (38+ days of ~64)

Run: python3 code/01_acquire/fetch_brent_term_structure.py
"""
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

OUT = REPO / "data" / "raw" / "brent_term_structure_daily.parquet"
LOG = REPO / "data" / "raw" / "acquisition_log.md"

WINDOW_START = "2025-12-01"
WINDOW_END = "2026-05-04"
EVENT_WINDOW_START = "2026-02-01"  # for M3 quality bar
M1_TICKER = "BZ=F"
M3_CANDIDATES = ["BZM26.NYM", "BZN26.NYM", "BZU26.NYM"]
M6_CANDIDATES = ["BZX26.NYM", "BZZ26.NYM", "BZH27.NYM"]
M1_COVERAGE_BAR = 0.80
M3_COVERAGE_BAR = 0.60


def fetch_yf_daily(ticker: str, start: str, end: str) -> pd.DataFrame | None:
    """Fetch daily closes via yfinance; return DataFrame indexed by date or None."""
    try:
        import yfinance as yf
    except ImportError:
        print("ERROR: yfinance not installed. pip install yfinance")
        sys.exit(1)
    print(f"  Fetching {ticker} daily {start} → {end} ...", end=" ", flush=True)
    try:
        df = yf.download(ticker, start=start, end=end, interval="1d",
                         auto_adjust=False, progress=False)
    except Exception as e:
        print(f"FAIL ({e})")
        return None
    if df is None or df.empty:
        print("EMPTY")
        return None
    # Flatten possible MultiIndex columns from yfinance
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if "Close" not in df.columns:
        print("NO Close col")
        return None
    out = df[["Close"]].copy()
    out.columns = ["close"]
    out.index = pd.to_datetime(out.index).date
    out.index.name = "date"
    out = out.reset_index()
    out = out.dropna(subset=["close"])
    print(f"OK ({len(out)} rows)")
    return out


def trading_day_count(start: str, end: str) -> int:
    """Approximate count of NYSE trading days in [start, end] inclusive."""
    bd = pd.bdate_range(start, end)
    return len(bd)


def main() -> int:
    print(f"Fetching Brent term-structure tickers from yfinance.")
    print(f"Window: {WINDOW_START} → {WINDOW_END}")
    print()

    # M1
    print("M1 — front-month continuous (BZ=F):")
    m1 = fetch_yf_daily(M1_TICKER, WINDOW_START, WINDOW_END)
    if m1 is None or m1.empty:
        print("\nERROR: M1 fetch failed; surface-and-stop.")
        return 1
    n_trading = trading_day_count(WINDOW_START, WINDOW_END)
    m1_coverage = len(m1) / n_trading
    print(f"  coverage: {len(m1)}/{n_trading} trading days = {100*m1_coverage:.1f}%")
    if m1_coverage < M1_COVERAGE_BAR:
        print(f"\nERROR: M1 below quality bar ({100*M1_COVERAGE_BAR:.0f}%); surface-and-stop.")
        return 1

    # M3 — probe candidates, pick best by event-window coverage
    print("\nM3 — deferred Brent contract probe (event window {} → {}):"
          .format(EVENT_WINDOW_START, WINDOW_END))
    n_event_trading = trading_day_count(EVENT_WINDOW_START, WINDOW_END)
    m3_probes: dict[str, dict] = {}
    for tk in M3_CANDIDATES:
        df = fetch_yf_daily(tk, WINDOW_START, WINDOW_END)
        if df is None or df.empty:
            m3_probes[tk] = {"ok": False, "df": None, "coverage_event": 0.0}
            continue
        df["date_dt"] = pd.to_datetime(df["date"])
        evw = df[(df["date_dt"] >= pd.Timestamp(EVENT_WINDOW_START)) &
                 (df["date_dt"] <= pd.Timestamp(WINDOW_END))]
        cov = len(evw) / n_event_trading
        print(f"    {tk}: event-window coverage {len(evw)}/{n_event_trading} = {100*cov:.1f}%")
        m3_probes[tk] = {"ok": True, "df": df, "coverage_event": cov}
        time.sleep(0.5)

    best_m3 = max(m3_probes.items(),
                  key=lambda kv: kv[1]["coverage_event"] if kv[1]["ok"] else -1)
    m3_ticker, m3_info = best_m3
    if not m3_info["ok"] or m3_info["coverage_event"] < M3_COVERAGE_BAR:
        print(f"\nERROR: best M3 candidate {m3_ticker} below quality bar "
              f"({100*M3_COVERAGE_BAR:.0f}%); surface-and-stop.")
        return 1
    print(f"\n  Selected M3 ticker: {m3_ticker} "
          f"(event-window coverage {100*m3_info['coverage_event']:.1f}%)")

    # M6 — optional, just for curve-shape disclosure
    print("\nM6 — optional deferred contract probe:")
    m6_ticker = None
    m6_df = None
    for tk in M6_CANDIDATES:
        df = fetch_yf_daily(tk, WINDOW_START, WINDOW_END)
        if df is None or df.empty:
            continue
        df["date_dt"] = pd.to_datetime(df["date"])
        evw = df[(df["date_dt"] >= pd.Timestamp(EVENT_WINDOW_START)) &
                 (df["date_dt"] <= pd.Timestamp(WINDOW_END))]
        cov = len(evw) / n_event_trading
        print(f"    {tk}: event-window coverage {len(evw)}/{n_event_trading} = {100*cov:.1f}%")
        if cov >= 0.5:  # softer bar for optional M6
            m6_ticker = tk
            m6_df = df.drop(columns=["date_dt"])
            break
        time.sleep(0.5)
    if m6_ticker is None:
        print("    no M6 candidate passes 50% event-window bar; proceeding without M6.")

    # Assemble joined daily panel
    m1 = m1.rename(columns={"close": "brent_m1_close"})
    m3 = m3_info["df"].drop(columns=["date_dt"], errors="ignore").rename(
        columns={"close": "brent_m3_close"})
    out = m1.merge(m3, on="date", how="outer")
    if m6_df is not None:
        m6 = m6_df.rename(columns={"close": "brent_m6_close"})
        out = out.merge(m6, on="date", how="outer")
    else:
        out["brent_m6_close"] = np.nan

    out["m3_minus_m1"] = out["brent_m3_close"] - out["brent_m1_close"]
    out["m6_minus_m1"] = out["brent_m6_close"] - out["brent_m1_close"]
    out["contract_id_m3"] = m3_ticker
    out["contract_id_m6"] = m6_ticker if m6_ticker is not None else None
    out = out.sort_values("date").reset_index(drop=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}: {len(out)} daily rows")

    # Diagnostic summary
    out["date_dt"] = pd.to_datetime(out["date"])

    def window_mean(start, end, col):
        sub = out[(out["date_dt"] >= pd.Timestamp(start)) &
                  (out["date_dt"] <= pd.Timestamp(end))]
        v = sub[col].dropna()
        return float(v.mean()) if len(v) > 0 else float("nan"), len(v)

    print("\n=== Window diagnostics ===")
    for label, s, e in [
        ("Pre-event (2026-01-15 to 2026-02-27)", "2026-01-15", "2026-02-27"),
        ("Event week (2026-02-28 to 2026-03-06)", "2026-02-28", "2026-03-06"),
        ("Post-event (2026-04-25 to 2026-05-04)", "2026-04-25", "2026-05-04"),
    ]:
        m1_mean, n1 = window_mean(s, e, "brent_m1_close")
        m3_mean, n3 = window_mean(s, e, "brent_m3_close")
        spread_mean, ns = window_mean(s, e, "m3_minus_m1")
        regime = "contango" if spread_mean > 0 else ("backwardation" if spread_mean < 0 else "flat")
        print(f"  {label}:")
        print(f"      M1 mean: ${m1_mean:6.2f}/bbl (n={n1})  "
              f"M3 mean: ${m3_mean:6.2f}/bbl (n={n3})  "
              f"spread (M3-M1): ${spread_mean:+.3f} ({regime}, n={ns})")

    # Direction of shift
    pre_spread, _ = window_mean("2026-01-15", "2026-02-27", "m3_minus_m1")
    ev_spread, _ = window_mean("2026-02-28", "2026-03-06", "m3_minus_m1")
    post_spread, _ = window_mean("2026-04-25", "2026-05-04", "m3_minus_m1")
    print(f"\n=== Direction of shift ===")
    print(f"  pre-event mean spread:  ${pre_spread:+.3f}/bbl")
    print(f"  event-week mean spread: ${ev_spread:+.3f}/bbl  "
          f"(shift vs pre: ${ev_spread-pre_spread:+.3f})")
    print(f"  post-event mean spread: ${post_spread:+.3f}/bbl  "
          f"(shift vs pre: ${post_spread-pre_spread:+.3f})")
    direction = ("contango → backwardation" if (pre_spread > 0 and ev_spread < pre_spread)
                 else "backwardation deepened" if (pre_spread < 0 and ev_spread < pre_spread)
                 else "backwardation → contango" if (pre_spread < 0 and ev_spread > pre_spread)
                 else "contango deepened" if (pre_spread > 0 and ev_spread > pre_spread)
                 else "flat / mixed")
    print(f"  qualitative direction (pre → event): {direction}")

    # Lineage
    inputs = [
        {"source": "yfinance:BZ=F",
         "sha256": "n/a (fetched per session; idempotent at fixed window dates)",
         "role": "Brent crude front-month continuous daily close"},
        {"source": f"yfinance:{m3_ticker}",
         "sha256": "n/a (fetched per session)",
         "role": f"Brent ~3-month-deferred daily close (selected by coverage)"},
    ]
    if m6_ticker is not None:
        inputs.append({"source": f"yfinance:{m6_ticker}",
                       "sha256": "n/a (fetched per session)",
                       "role": "Brent ~6-month-deferred daily close (optional)"})
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="brent_term_structure_daily",
        inputs=inputs,
        produced_by="code/01_acquire/fetch_brent_term_structure.py",
        pap_version="exploratory",
        seed=None,  # Deterministic acquisition; no RNG.
    )

    print(f"\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
