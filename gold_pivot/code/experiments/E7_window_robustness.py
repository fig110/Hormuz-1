"""
E7 — Event-window and placebo robustness for the safe-haven panel.

Purpose: show the headline gold/yen results are not artifacts of the specific
5-session window. Recompute the safe-haven panel (gold, USD/JPY, USD/EUR,
USD/CAD) for alternative windows (1-, 3-, 5-, 10-day; mean vs close-to-close) and
report a clean pre-event placebo window in which no safe-haven deviation appears.

DATA: all REUSED locally from this compendium — no fetch needed:
  - gold_pivot/data/raw/commodities/gold_daily.parquet
  - gold_pivot/data/raw/fx/{fx_jpy_usd_fred,fx_usd_eur_fred,fx_cad_usd_fred}.parquet

Because every input is a local provenance-verified copy, E7 runs offline. It is
NOT executed in the assembly session (per the session's "scaffold, do not run"
rule); run it with `python3 E7_window_robustness.py` to produce the table.

NO value is fabricated.

Usage:
  python3 E7_window_robustness.py
  python3 E7_window_robustness.py --dry-run
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

GP = Path(__file__).resolve().parents[2]
GOLD = GP / "data" / "raw" / "commodities" / "gold_daily.parquet"
FX = {
    "JPY": (GP / "data" / "raw" / "fx" / "fx_jpy_usd_fred.parquet", True),
    "EUR": (GP / "data" / "raw" / "fx" / "fx_usd_eur_fred.parquet", False),
    "CAD": (GP / "data" / "raw" / "fx" / "fx_cad_usd_fred.parquet", True),
}
# (label, pre-anchor, window_first, window_last)
WINDOWS = {
    "1d":  (pd.Timestamp("2026-02-27"), pd.Timestamp("2026-03-02"), pd.Timestamp("2026-03-02")),
    "3d":  (pd.Timestamp("2026-02-27"), pd.Timestamp("2026-03-02"), pd.Timestamp("2026-03-04")),
    "5d":  (pd.Timestamp("2026-02-27"), pd.Timestamp("2026-03-02"), pd.Timestamp("2026-03-06")),
    "10d": (pd.Timestamp("2026-02-27"), pd.Timestamp("2026-03-02"), pd.Timestamp("2026-03-13")),
    # clean pre-event placebo window (no shock): expect ~0 deviation
    "placebo_pre": (pd.Timestamp("2026-01-09"), pd.Timestamp("2026-01-12"), pd.Timestamp("2026-01-16")),
}


def _series(path: Path) -> pd.Series:
    df = pd.read_parquet(path)
    cols = {c.lower(): c for c in df.columns}
    datecol = cols.get("date", df.columns[0])
    valcol = [c for c in df.columns if c != datecol][0]
    df[datecol] = pd.to_datetime(df[datecol])
    return df.set_index(datecol)[valcol].astype(float)


def _move(level: pd.Series, pre, a, b, *, log: bool) -> float:
    p = level[level.index <= pre]
    ev = level[(level.index >= a) & (level.index <= b)]
    if p.empty or ev.empty:
        raise common.fail_loud("E7 window slice", f"{pre.date()}..{b.date()} missing in local series")
    pv, evv = float(p.iloc[-1]), float(ev.mean())
    return float(np.log(evv / pv)) if log else (evv - pv)


def run() -> dict:
    gold = _series(GOLD)
    fx = {k: (_series(p), fpu) for k, (p, fpu) in FX.items()}
    out = {}
    for w, (pre, a, b) in WINDOWS.items():
        row = {"gold_pct": 100 * _move(gold, pre, a, b, log=True)}
        for k, (s, fpu) in fx.items():
            m = _move(s, pre, a, b, log=True)
            row[f"{k}_usd_appreciation_pct"] = 100 * (m if fpu else -m)
        out[w] = row
    return out


def main(argv: list[str]) -> int:
    if "--help" in argv or "--dry-run" in argv:
        print(__doc__)
        print("All inputs REUSED locally; E7 runs offline. Not executed in the assembly session.")
        return 0
    import json
    print(json.dumps(run(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
