"""
E3 — Benchmark the safe-haven deviations against prior risk-off episodes.

Purpose: show the gold and yen responses are genuinely anomalous, not what these
assets do in every high-variance period. Compute comparable event-window returns
for gold, USD/JPY, USD/EUR, USD/CAD across three comparison episodes and tabulate
alongside the Hormuz event. Expectation: gold and the yen appreciated (or held)
in the generic risk-off episodes and FELL at Hormuz.

EXTERNAL SERIES REQUIRED (all NEW — long histories from FRED):
  - Gold daily: prefer a long FRED gold series, or the authors' COMEX series. The
    Hormuz-window gold is REUSED locally; the comparison episodes (2008/2020/2022)
    need a long history not in this compendium -> fetch.
  - DEXJPUS (USD/JPY), DEXUSEU (USD/EUR), DEXCAUS (USD/CAD): FRED H.10, long history.
  - VIXCLS (optional risk-off confirmation): FRED.

Comparison episodes (close-to-pre-window mean, matching the Hormuz 5-session design):
  - GFC 2008      : pre 2008-09-12, window 2008-09-15..2008-09-19 (Lehman week)
  - COVID 2020    : pre 2020-03-06, window 2020-03-09..2020-03-13
  - Ukraine 2022  : pre 2022-02-23, window 2022-02-24..2022-03-02

NO value is fabricated; episode windows are explicit and auditable. Fails loud if
FRED is unreachable.

Usage:
  python3 E3_prior_episode_benchmark.py
  python3 E3_prior_episode_benchmark.py --dry-run
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

# FRED series for the long-history comparison
SERIES = {
    "USDJPY": "DEXJPUS",
    "USDEUR": "DEXUSEU",
    "USDCAD": "DEXCAUS",
}
GOLD_FRED_CANDIDATES = ["IR14270"]  # LBMA Gold PM (FRED ID); fail loud if unavailable
EPISODES = {
    "GFC_2008":    (pd.Timestamp("2008-09-12"), pd.Timestamp("2008-09-15"), pd.Timestamp("2008-09-19")),
    "COVID_2020":  (pd.Timestamp("2020-03-06"), pd.Timestamp("2020-03-09"), pd.Timestamp("2020-03-13")),
    "UKRAINE_2022":(pd.Timestamp("2022-02-23"), pd.Timestamp("2022-02-24"), pd.Timestamp("2022-03-02")),
    "HORMUZ_2026": (common.PRE_ANCHOR, common.EVENT_FIRST, common.EVENT_LAST),
}


def window_move(level: pd.Series, pre: pd.Timestamp, a: pd.Timestamp, b: pd.Timestamp, *, log: bool) -> float:
    p = level[level.index <= pre]
    ev = level[(level.index >= a) & (level.index <= b)]
    if p.empty or ev.empty:
        raise common.fail_loud("E3 episode window", f"series missing {pre.date()}..{b.date()}")
    pv, evv = float(p.iloc[-1]), float(ev.mean())
    return float(np.log(evv / pv)) if log else (evv - pv)


def benchmark() -> dict:
    fx = {k: common.fetch_fred(sid) for k, sid in SERIES.items()}
    gold = None
    for sid in GOLD_FRED_CANDIDATES:
        try:
            gold = common.fetch_fred(sid, label="gold (LBMA via FRED)")
            break
        except common.DataUnavailable:
            continue
    if gold is None:
        raise common.fail_loud(
            "long-history gold for comparison episodes",
            "FRED LBMA gold (e.g. IR14270) or an equivalent long daily gold series",
        )
    out = {}
    for ep, (pre, a, b) in EPISODES.items():
        row = {"gold_pct": 100 * window_move(gold, pre, a, b, log=True)}
        for k, s in fx.items():
            # FRED USD/JPY and USD/CAD are foreign-per-USD; USD/EUR is USD-per-EUR.
            # report each as % move of the series as published (documented in note).
            row[f"{k}_pct"] = 100 * window_move(s, pre, a, b, log=True)
        out[ep] = row
    out["_note"] = ("Gold % is log return. FX % is log change of the FRED series as "
                    "published (DEXJPUS/DEXCAUS are foreign-per-USD; DEXUSEU is USD-per-EUR); "
                    "sign convention is documented per series in the paper table.")
    return out


def main(argv: list[str]) -> int:
    if "--help" in argv or "--dry-run" in argv:
        print(__doc__)
        print("NEW series: gold (long FRED), DEXJPUS, DEXUSEU, DEXCAUS; optional VIXCLS.")
        common.require_network_or_explain()
        return 0
    import json
    print(json.dumps(benchmark(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
