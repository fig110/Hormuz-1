"""
E1 — Place the closure in the Caldara-Iacoviello daily GPR index (event severity).

Purpose: legitimize "safe havens should have rallied" by showing 2026-02-28 is
top-percentile geopolitical risk. Locate the closure date in the daily GPR
series, report its value and full-history percentile, and a figure annotating the
named historical spikes (world wars, Korean War, Cuban Missile Crisis, 9/11).

EXTERNAL SERIES REQUIRED (primary source):
  - GPRD (NEW): Caldara-Iacoviello daily Geopolitical Risk index.
    Primary: https://www.matteoiacoviello.com/gpr.htm (gpr_daily_recent.xls /
    data_gpr_daily_recent.xlsx). FRED mirror of the monthly index exists, but the
    DAILY series is from the authors' site; fetch from there.

NO value is fabricated. If the source is unreachable the script fails loud.

Usage:
  python3 E1_gpr_severity.py
  python3 E1_gpr_severity.py --dry-run
"""
from __future__ import annotations

import sys
import urllib.request
import urllib.error
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

CLOSURE = pd.Timestamp("2026-02-28")
GPR_DAILY_URL = "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls"
GPR_SRC_HINT = (
    "Caldara-Iacoviello daily GPR index, https://www.matteoiacoviello.com/gpr.htm "
    "(data_gpr_daily_recent.xls); column GPRD"
)
NAMED_SPIKES = ["World War I", "World War II", "Korean War",
                "Cuban Missile Crisis", "9/11", "Russia-Ukraine 2022"]


def fetch_gpr_daily() -> pd.Series:
    try:
        req = urllib.request.Request(GPR_DAILY_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as e:
        raise common.fail_loud("GPRD (Caldara-Iacoviello daily GPR)", GPR_SRC_HINT, e)
    try:
        df = pd.read_excel(raw)
        # the daily file carries a 'date' and a 'GPRD' column
        datecol = [c for c in df.columns if str(c).lower().startswith("date")][0]
        gprcol = [c for c in df.columns if str(c).upper() == "GPRD"][0]
        df[datecol] = pd.to_datetime(df[datecol])
        return df.dropna(subset=[gprcol]).set_index(datecol)[gprcol].astype(float)
    except Exception as e:  # noqa: BLE001
        raise common.fail_loud("GPRD [parse]", GPR_SRC_HINT, e)


def severity() -> dict:
    gpr = fetch_gpr_daily()
    if CLOSURE not in gpr.index:
        # use the closest available trading day on/after the closure
        cand = gpr[gpr.index >= CLOSURE]
        if cand.empty:
            raise common.fail_loud("GPRD on/after 2026-02-28", GPR_SRC_HINT)
        val_date, val = cand.index[0], float(cand.iloc[0])
    else:
        val_date, val = CLOSURE, float(gpr.loc[CLOSURE])
    pct = float((gpr <= val).mean() * 100.0)
    return {
        "closure_value": val,
        "value_date": str(val_date.date()),
        "percentile_full_history": pct,
        "history_start": str(gpr.index.min().date()),
        "history_end": str(gpr.index.max().date()),
        "named_reference_spikes": NAMED_SPIKES,
    }


def main(argv: list[str]) -> int:
    if "--help" in argv or "--dry-run" in argv:
        print(__doc__)
        print(f"NEW series: GPRD — {GPR_SRC_HINT}")
        common.require_network_or_explain()
        return 0
    import json
    print(json.dumps(severity(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
