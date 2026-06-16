"""
E2 — Real-rate decomposition of the gold move (THE centerpiece).

Hypothesis: the event-window gold decline was a real-rate response (energy price
-> inflation expectations -> expected policy path -> higher expected real rates ->
lower gold), not a failed flight-to-safety. We make this explicit by regressing
daily gold returns on changes in the 10y TIPS real yield and 10y breakeven over a
PRE-EVENT estimation window, then attributing the event-window gold move to the
fitted real-rate component vs a residual.

DECISION RULE (from the blueprint): if the real-rate term does NOT explain the
bulk of the move, the energy->real-rates story weakens and the framing should
pivot to the agnostic "anatomy of an energy-supply shock" (energy-economics
venue). E2 is run FIRST, before the safe-haven framing is locked. This script
returns its verdict ONLY on real fetched data — not in the assembly sandbox.

EXTERNAL SERIES REQUIRED (primary sources):
  - Gold daily        : REUSED from this compendium
                        gold_pivot/data/raw/commodities/gold_daily.parquet
                        (COMEX front-month, Yahoo GC=F; provenance in sidecar)
  - DFII10 (NEW)      : FRED — 10-Year TIPS real yield (Treasury constant maturity)
  - T10YIE (NEW)      : FRED — 10-Year breakeven inflation rate
  - DFII5,  T5YIE (NEW, robustness): 5-year analogues
  - DGS2   (NEW, robustness)       : 2-Year Treasury (short-rate/policy proxy)

NO value is fabricated. The NEW series are fetched live; if unreachable the
script fails loud naming each missing series. Gold is read from the local
provenance-verified copy.

Usage:
  python3 E2_gold_real_rate_decomposition.py            # full run (needs network)
  python3 E2_gold_real_rate_decomposition.py --dry-run  # declare needs, no fetch
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

HERE = Path(__file__).resolve().parents[1]  # gold_pivot/code
GOLD_PARQUET = HERE.parent / "data" / "raw" / "commodities" / "gold_daily.parquet"

# estimation window: pre-event, ends the trading day before the pre-anchor
EST_START = pd.Timestamp("2025-09-01")
EST_END = pd.Timestamp("2026-02-26")

REQUIRED_NEW = {
    "DFII10": "FRED 10-Year TIPS real yield (DFII10): https://fred.stlouisfed.org/series/DFII10",
    "T10YIE": "FRED 10-Year breakeven inflation (T10YIE): https://fred.stlouisfed.org/series/T10YIE",
    "DFII5":  "FRED 5-Year TIPS real yield (DFII5): https://fred.stlouisfed.org/series/DFII5",
    "T5YIE":  "FRED 5-Year breakeven inflation (T5YIE): https://fred.stlouisfed.org/series/T5YIE",
    "DGS2":   "FRED 2-Year Treasury CMT (DGS2): https://fred.stlouisfed.org/series/DGS2",
}


def load_gold() -> pd.Series:
    if not GOLD_PARQUET.is_file():
        raise common.fail_loud("gold_daily (local reused copy)", str(GOLD_PARQUET))
    df = pd.read_parquet(GOLD_PARQUET)
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")["value"].astype(float)


def decompose() -> dict:
    gold = load_gold()
    fred = {sid: common.fetch_fred(sid) for sid in REQUIRED_NEW}  # fails loud if blocked

    # daily changes
    g = np.log(gold).diff().rename("dlog_gold")
    d_real = fred["DFII10"].diff().rename("d_real10")
    d_be = fred["T10YIE"].diff().rename("d_be10")
    panel = pd.concat([g, d_real, d_be], axis=1).dropna()

    est = panel[(panel.index >= EST_START) & (panel.index <= EST_END)]
    if len(est) < 30:
        raise common.fail_loud("E2 estimation window", "need >=30 pre-event daily obs in 2025-09..2026-02")

    # OLS: dlog_gold = a + b*d_real10 + c*d_be10
    X = np.column_stack([np.ones(len(est)), est["d_real10"], est["d_be10"]])
    y = est["dlog_gold"].values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    a, b, c = (float(v) for v in coef)

    # event-window cumulative gold move and real-rate/breakeven changes
    ev = common.event_window_return(gold, log=True)["move"]
    ev_real = common.event_window_return(fred["DFII10"], log=False)["move"]
    ev_be = common.event_window_return(fred["T10YIE"], log=False)["move"]

    real_rate_component = b * ev_real
    breakeven_component = c * ev_be
    residual = ev - a - real_rate_component - breakeven_component
    share_real = real_rate_component / ev if ev != 0 else float("nan")

    return {
        "fitted": {"a": a, "b_real10": b, "c_be10": c, "n_est": int(len(est))},
        "event_window": {"dlog_gold": ev, "d_real10": ev_real, "d_be10": ev_be},
        "attribution": {
            "real_rate_component": real_rate_component,
            "breakeven_component": breakeven_component,
            "residual": residual,
            "share_explained_by_real_rate": share_real,
        },
        "verdict_rule": (
            "real-rate component explains the BULK of the event-window gold move "
            "=> safe-haven framing supported; otherwise pivot to energy-economics framing."
        ),
    }


def main(argv: list[str]) -> int:
    if "--help" in argv or "--dry-run" in argv:
        print(__doc__)
        print("\nNEW external series required:")
        for sid, src in REQUIRED_NEW.items():
            print(f"  - {sid}: {src}")
        print(f"\nGold: REUSED local copy {GOLD_PARQUET}")
        common.require_network_or_explain()
        return 0
    res = decompose()  # fails loud in a blocked environment
    import json
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
