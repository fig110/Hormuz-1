"""
Experiment 3 — Pre-event window sensitivity.

Re-estimates Family B at different pre-event window lengths {30, 45, 60, 90, 120}
trading days before the event start (2026-02-28). The LP panel for each window
variant = [last N trading days before 2026-02-28] ∪ [post-2026-02-27 rows].

Baseline is ~60 trading days (pre_event_start = 2025-12-04 per PAP Amendment 8).
Reports Brent h=1 β̂ across window lengths.

Output: results/exploratory/readiness/exp3_window_sensitivity.parquet
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import OUTCOMES, fit_lp

PANEL   = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT     = REPO / "results" / "exploratory" / "readiness" / "exp3_window_sensitivity.parquet"
LINEAGE = OUT.with_suffix(".parquet.lineage.yaml")

EVENT_START  = pd.Timestamp("2026-02-28")
X_VARIANT    = "X_PortWatch_tanker"
HORIZONS     = [0, 1, 2, 3, 5, 7, 10]
WINDOW_DAYS  = [30, 45, 60, 90, 120]


def build_panel(panel_full: pd.DataFrame, n_trading_days: int) -> pd.DataFrame:
    """Return rows = last n_trading_days before EVENT_START + all post-event rows."""
    pre_rows = (panel_full[panel_full["date_utc"] < EVENT_START]
                .sort_values("date_utc").tail(n_trading_days).copy())
    post_rows = panel_full[panel_full["date_utc"] >= EVENT_START].copy()
    return pd.concat([pre_rows, post_rows], ignore_index=True)


def main():
    panel_full = pd.read_parquet(PANEL)
    panel_full["date_utc"] = pd.to_datetime(panel_full["date_utc"])

    records = []
    for w in WINDOW_DAYS:
        sub = build_panel(panel_full, w)
        is_baseline = (w == 60)
        n_pre  = (sub["date_utc"] < EVENT_START).sum()
        n_post = (sub["date_utc"] >= EVENT_START).sum()
        print(f"\nWindow {w:3d}d: {n_pre} pre + {n_post} post = {len(sub)} rows"
              f"  ({sub['date_utc'].min().date()} – {sub['date_utc'].max().date()})"
              + (" [BASELINE]" if is_baseline else ""))
        for y_name, y_kind in OUTCOMES:
            for h in HORIZONS:
                result = fit_lp(
                    sub, y_name, y_kind, horizon=h,
                    x_variant=X_VARIANT, lagged_controls=True, min_obs=15,
                )
                result["window_days"] = w
                result["is_baseline"] = is_baseline
                records.append(result)

    df = pd.DataFrame(records)
    ok = df[df["ok"] == True]

    print("\nBrent h=1 β̂ across window lengths:")
    brent_h1 = ok[(ok["outcome"] == "brent_fred") & (ok["horizon"] == 1)]
    for w in WINDOW_DAYS:
        row = brent_h1[brent_h1["window_days"] == w]
        if len(row):
            r = row.iloc[0]
            tag = " [BASELINE]" if r["is_baseline"] else ""
            print(f"  W={w:3d}d: β̂={r['beta_hat']:+.4f}  SE={r['hac_se']:.4f}"
                  f"  t={r['t_stat']:+.2f}  n={r['n_obs']}{tag}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp3_window_sensitivity
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp3_window_sensitivity.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel — varying pre-event window lengths (30/45/60/90/120 trading days)"
seed: null
description: >
  Window sensitivity: Family B re-estimated at {WINDOW_DAYS} pre-event trading
  days before event start 2026-02-28. Baseline is 60 days (2025-12-04 start).
  Reports Brent h=1 beta_hat range across window lengths.
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
