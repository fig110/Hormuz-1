"""
Phase 1 integrity closeout — futures-roll + gold-units diagnostic.

For each of the 5 Yahoo continuous front-month series (TTF=F, JKM=F, ZW=F,
TIO=F, GC=F):

  1. Identify daily Δlog returns over 2026-02-20 → 2026-04-30.
  2. Identify *expected* contract-roll dates per contract cycle.
  3. Cross-check Yahoo continuous returns against a single fixed-contract
     reference that does not roll within the window (where retrievable).
  4. Report the largest single-day |Δlog| inside the event window and
     within 5 sessions of any expected roll date.

For GC=F also: verify the price level is consistent with COMEX gold
in USD/troy oz across pre/post-event reference points, with no splice
or scaling break.

This script READS data/raw/commodities/*.parquet (already acquired) and
issues additional yfinance fetches for fixed-contract tickers (probes
only — does not write to data/raw/). Output is a console report consumed
by the Phase 1 integrity closeout session.
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw" / "commodities"

WINDOW_START = pd.Timestamp("2026-02-20")
WINDOW_END = pd.Timestamp("2026-04-30")
EVENT_PRE = pd.Timestamp("2026-02-27")
EVENT_END_5D = pd.Timestamp("2026-03-06")

# Expected roll dates per series — derived from CME / ICE / SGX contract
# specifications. The "expected" date here is approximate (typically a
# few sessions before formal expiry, when active volume shifts).
EXPECTED_ROLLS = {
    "ttf":        ["2026-02-26", "2026-03-30", "2026-04-29"],  # ICE TTF, monthly: expires 2 BD before delivery month start
    "jkm":        ["2026-02-13", "2026-03-13", "2026-04-15"],  # NYMEX JKM, monthly
    "cbot_wheat": ["2026-02-27", "2026-03-13"],                # CBOT Wheat: Mar (H) expires mid-Mar; active roll early Mar
    "iron_ore":   ["2026-02-27", "2026-03-27", "2026-04-29"],  # NYMEX TSI Iron Ore, monthly: end of month
    "gold":       ["2026-02-26", "2026-04-28"],                # COMEX Gold: active months G(Feb)/J(Apr)/M(Jun)
}

# Fixed-contract Yahoo probes (best-effort symbology). Where these
# resolve, they give us a single-contract series that does NOT roll
# within 2026-02-20 → 2026-04-30, so the chain of within-contract
# returns is roll-clean.
FIXED_CONTRACT_PROBES = {
    "gold":       ["GCM26.CMX", "GCM26.CMK", "GCM26.CMG", "GC=M26"],  # June 2026 COMEX (M = Jun)
    "ttf":        ["TGM26.NYM", "TFM26.NYM"],                          # June 2026 TTF
    "jkm":        ["JKMM26.NYM"],                                       # June 2026 JKM
    "cbot_wheat": ["ZWK26.CBT", "ZWN26.CBT"],                          # May (K) or Jul (N) 2026
    "iron_ore":   ["TIOM26.NYM", "TIOK26.NYM"],                        # May/Jun 2026 TIO
}

SERIES_FILES = {
    "ttf":        "ttf_daily.parquet",
    "jkm":        "jkm_daily.parquet",
    "cbot_wheat": "cbot_wheat_daily.parquet",
    "iron_ore":   "iron_ore_daily.parquet",
    "gold":       "gold_daily.parquet",
}


def load_continuous(name: str) -> pd.DataFrame:
    df = pd.read_parquet(RAW / SERIES_FILES[name])
    df["d"] = pd.to_datetime(df["date"])
    df = df.sort_values("d").reset_index(drop=True)
    df["dlog"] = np.log(df["value"]).diff()
    return df


def probe_yfinance(ticker: str) -> pd.DataFrame | None:
    try:
        df = yf.download(ticker, interval="1d", start="2025-09-01",
                         end="2026-05-23", auto_adjust=False, progress=False,
                         threads=False)
        if df is None or df.empty:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        if "Close" not in df.columns:
            return None
        out = df[["Close"]].copy()
        out.columns = ["value"]
        out.index = pd.to_datetime(out.index).date
        out.index.name = "date"
        return out.reset_index().dropna(subset=["value"])
    except Exception as exc:
        print(f"    [yfinance error {ticker}: {exc}]")
        return None


def fixed_contract_probe(name: str) -> tuple[str | None, pd.DataFrame | None]:
    print(f"  fixed-contract probe for {name}:")
    for t in FIXED_CONTRACT_PROBES.get(name, []):
        df = probe_yfinance(t)
        n = 0 if df is None else len(df)
        last = (df["date"].iloc[-1] if n else "—")
        print(f"    {t:14s}  rows={n:4d}  last={last}")
        if n > 30:
            return t, df
    return None, None


def baseline_sigma(df: pd.DataFrame) -> float:
    """Daily-Δlog standard deviation over the 60 sessions prior to 2026-02-01."""
    sub = df[(df["d"] >= "2025-11-01") & (df["d"] < "2026-02-01")]
    return float(sub["dlog"].std(ddof=1))


def report_series(name: str) -> dict:
    print(f"\n=== {name} ===")
    df = load_continuous(name)
    sigma = baseline_sigma(df)
    print(f"  baseline σ(Δlog) Nov-2025 → Jan-2026: {sigma:.4f}")

    ev_first5 = df[(df["d"] >= "2026-03-02") & (df["d"] <= "2026-03-06")]
    pre = df[df["d"] <= EVENT_PRE].iloc[-1]
    naive_pre = pre["value"]
    naive_ev = ev_first5["value"].mean()
    naive_dlog = np.log(naive_ev / naive_pre)
    print(f"  pre-anchor {pre['date']}={naive_pre:.4f}; ev-mean5d={naive_ev:.4f}; naive Δlog={naive_dlog:+.4f} ({100*naive_dlog:+.2f}%)")

    # Window check
    window = df[(df["d"] >= WINDOW_START) & (df["d"] <= WINDOW_END)].copy()
    window["abs_dlog"] = window["dlog"].abs()
    window["z"] = window["dlog"] / sigma if sigma > 0 else np.nan
    print(f"  in-window single-day Δlog distribution (n={len(window)}):")
    print(f"    median |Δlog| = {window['abs_dlog'].median():.4f}")
    print(f"    max |Δlog|    = {window['abs_dlog'].max():.4f}  on {window.loc[window['abs_dlog'].idxmax(), 'date'] if len(window) else '—'}")
    print(f"    n(|z|>3)      = {int((window['z'].abs() > 3).sum())}")
    print(f"    n(|z|>5)      = {int((window['z'].abs() > 5).sum())}")

    # Check Δlog near each expected roll date
    flagged = []
    for r in EXPECTED_ROLLS[name]:
        rd = pd.Timestamp(r)
        near = window[(window["d"] >= rd - pd.Timedelta(days=3))
                       & (window["d"] <= rd + pd.Timedelta(days=3))]
        if len(near) == 0:
            print(f"  expected roll {r}: no sessions in window ±3d (out of acquired range or weekend)")
            continue
        top = near.loc[near["abs_dlog"].idxmax()]
        z = top["dlog"] / sigma if sigma > 0 else np.nan
        in_event_window = (top["d"] >= EVENT_PRE) and (top["d"] <= EVENT_END_5D)
        within_20s = (top["d"] >= pd.Timestamp("2026-02-28")) and (top["d"] <= pd.Timestamp("2026-03-30"))
        flag = ""
        if abs(z) > 3:
            flag = " *** large move near roll ***"
        if in_event_window:
            flag += " [INSIDE EVENT WINDOW]"
        elif within_20s:
            flag += " [within first 20 sessions]"
        print(f"  expected roll {r}: largest |Δlog| nearby = {top['abs_dlog']:.4f} (z={z:.2f}) on {top['date']}{flag}")
        if abs(z) > 3 or in_event_window or within_20s:
            flagged.append({"expected_roll": r, "date": str(top["date"]), "dlog": float(top["dlog"]), "z": float(z), "in_event_window": bool(in_event_window)})

    # Cross-check with fixed-contract probe
    t_fixed, df_fixed = fixed_contract_probe(name)
    fixed_dlog = None
    if df_fixed is not None and len(df_fixed) > 0:
        df_fixed["d"] = pd.to_datetime(df_fixed["date"])
        fpre = df_fixed[df_fixed["d"] <= EVENT_PRE]
        fev = df_fixed[(df_fixed["d"] >= "2026-03-02") & (df_fixed["d"] <= "2026-03-06")]
        if len(fpre) > 0 and len(fev) > 0:
            fpre_val = fpre.iloc[-1]["value"]
            fev_val = fev["value"].mean()
            fixed_dlog = float(np.log(fev_val / fpre_val))
            diff_pp = 100 * (fixed_dlog - naive_dlog)
            print(f"  fixed-contract {t_fixed}: pre={fpre_val:.4f} on {fpre.iloc[-1]['date']}; "
                  f"ev-mean={fev_val:.4f}; fixed Δlog={fixed_dlog:+.4f} ({100*fixed_dlog:+.2f}%)")
            print(f"  naive vs fixed Δlog difference: {diff_pp:+.2f} pp")
        else:
            print(f"  fixed-contract {t_fixed}: insufficient coverage to compare")
    else:
        print(f"  no fixed-contract series available to cross-check {name}")

    return {
        "name": name,
        "naive_dlog": float(naive_dlog),
        "fixed_contract_ticker": t_fixed,
        "fixed_dlog": fixed_dlog,
        "flagged_rolls": flagged,
        "naive_pct": 100 * naive_dlog,
        "fixed_pct": 100 * fixed_dlog if fixed_dlog is not None else None,
        "diff_pp": (100 * (fixed_dlog - naive_dlog)) if fixed_dlog is not None else None,
    }


def gold_units_check() -> dict:
    """Confirm GC=F is COMEX gold front-month in USD/troy oz; check 2025-12,
    2026-02-27, 2026-03-06 levels and overall continuity."""
    print("\n=== GOLD UNITS / CONTINUITY ===")
    df = load_continuous("gold")
    points = ["2025-12-01", "2026-01-15", "2026-02-13", "2026-02-27",
              "2026-03-06", "2026-04-15", "2026-05-15"]
    rows = []
    for p in points:
        sub = df[df["d"] <= p].tail(1)
        if len(sub) == 0:
            continue
        r = sub.iloc[0]
        rows.append({"date": str(r["date"]), "value": float(r["value"])})
        print(f"    {r['date']}  GC=F close = ${r['value']:.2f}/oz")
    # Largest |Δlog| anywhere over the full window (sanity for splice break)
    df["abs_dlog"] = df["dlog"].abs()
    df_2026 = df[df["d"] >= "2026-01-01"]
    top = df_2026.loc[df_2026["abs_dlog"].idxmax()]
    print(f"  Largest |Δlog| 2026: {top['abs_dlog']:.4f} on {top['date']} (level → ${top['value']:.2f})")
    return {"reference_points": rows, "max_dlog_2026": float(top["abs_dlog"]), "max_dlog_date": str(top["date"])}


def main() -> int:
    results = {}
    for name in ("ttf", "jkm", "cbot_wheat", "iron_ore", "gold"):
        results[name] = report_series(name)
    g = gold_units_check()
    print("\n=== SUMMARY ===")
    print(f"{'series':12s} | {'naive Δlog %':>15s} | {'fixed Δlog %':>15s} | {'diff pp':>8s} | flagged rolls")
    print("-" * 100)
    for name, r in results.items():
        fp = f"{r['fixed_pct']:+.2f}" if r["fixed_pct"] is not None else "  —  "
        dp = f"{r['diff_pp']:+.2f}" if r["diff_pp"] is not None else "  —  "
        nf = len(r["flagged_rolls"])
        print(f"{name:12s} | {r['naive_pct']:+13.2f}   | {fp:>13s}   | {dp:>6s}   | {nf} flagged")
    print(f"\ngold extras: levels at 2025-12-01 / 2026-02-27 / 2026-03-06 from §gold_units_check above.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
