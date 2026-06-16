"""
E4 — Equity / VIX risk-off confirmation.

Purpose: confirm the episode WAS a genuine risk-off event for conventional risk
assets (equities down, VIX up) over the event window, so the safe-haven failure
is a failure relative to a real risk-off backdrop, not the absence of risk-off.

EXTERNAL SERIES REQUIRED (NEW, FRED):
  - SP500  : FRED S&P 500 index (daily)
  - VIXCLS : FRED CBOE VIX close (daily)

Reports event-window move for SP500 (log return) and VIX (level change), vs the
pre-anchor, on the same 2026-03-02..03-06 window as the safe-haven panel.

NO value is fabricated. Fails loud if FRED is unreachable.

Usage:
  python3 E4_vix_equity_riskoff.py
  python3 E4_vix_equity_riskoff.py --dry-run
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

SERIES = {
    "SP500": "SP500",   # FRED S&P 500 (note: 10y rolling history on FRED)
    "VIX": "VIXCLS",
}


def riskoff() -> dict:
    sp = common.fetch_fred(SERIES["SP500"], label="S&P 500")
    vix = common.fetch_fred(SERIES["VIX"], label="VIX close")
    sp_move = common.event_window_return(sp, log=True)
    vix_move = common.event_window_return(vix, log=False)
    return {
        "sp500_log_return_pct": 100 * sp_move["move"],
        "vix_level_change": vix_move["move"],
        "vix_pre": vix_move["pre"],
        "vix_event_mean": vix_move["event_mean"],
        "interpretation_rule": (
            "equities DOWN and VIX UP over the window => genuine risk-off backdrop, "
            "against which the gold+yen declines are a true safe-haven failure."
        ),
    }


def main(argv: list[str]) -> int:
    if "--help" in argv or "--dry-run" in argv:
        print(__doc__)
        print("NEW series: SP500, VIXCLS (FRED).")
        common.require_network_or_explain()
        return 0
    import json
    print(json.dumps(riskoff(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
