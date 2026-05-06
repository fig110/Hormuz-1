"""
Experiment 4 — HAC bandwidth sensitivity.

Re-estimates Family B (full event-window panel, 2025-12-04+) with three
HAC bandwidth rules:
  BW1: h + 1     (baseline per shared.py)
  BW2: h + 2
  BW3: ceil(2 * sqrt(T))  where T = number of observations

Reports β̂ and SE for all outcomes at h=1, and full IRF for Brent.

Output: results/exploratory/readiness/exp4_hac_bandwidth.parquet
"""
import sys
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import OUTCOMES, fit_lp

PANEL        = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT          = REPO / "results" / "exploratory" / "readiness" / "exp4_hac_bandwidth.parquet"
LINEAGE      = OUT.with_suffix(".parquet.lineage.yaml")

EVENT_START  = "2025-12-04"
X_VARIANT    = "X_PortWatch_tanker"
HORIZONS     = [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30]
BW_RULES     = ["h_plus_1", "h_plus_2", "two_sqrt_T"]


def get_bw(rule: str, h: int, T: int) -> int:
    if rule == "h_plus_1":
        return h + 1
    if rule == "h_plus_2":
        return h + 2
    return math.ceil(2 * math.sqrt(T))


def main():
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])
    sub = panel[panel["date_utc"] >= EVENT_START].copy().reset_index(drop=True)
    T_approx = len(sub)
    print(f"Family B panel: {len(sub)} rows  ({sub['date_utc'].min().date()} – "
          f"{sub['date_utc'].max().date()})")

    records = []
    for bw_rule in BW_RULES:
        for y_name, y_kind in OUTCOMES:
            for h in HORIZONS:
                bw_val = get_bw(bw_rule, h, T_approx)
                result = fit_lp(
                    sub, y_name, y_kind, horizon=h,
                    x_variant=X_VARIANT, lagged_controls=True,
                    bw_override=bw_val,
                )
                result["bw_rule"] = bw_rule
                result["bw_value"] = bw_val
                records.append(result)

    df = pd.DataFrame(records)
    ok = df[df["ok"] == True]

    print("\nBrent h=1 β̂ / SE across BW rules:")
    brent_h1 = ok[(ok["outcome"] == "brent_fred") & (ok["horizon"] == 1)]
    for rule in BW_RULES:
        row = brent_h1[brent_h1["bw_rule"] == rule]
        if len(row):
            r = row.iloc[0]
            print(f"  {rule:15s}: β̂={r['beta_hat']:+.4f}  SE={r['hac_se']:.4f}"
                  f"  t={r['t_stat']:+.2f}  BW={r['bw_value']}")

    print("\nAll outcomes h=1 (baseline h+1 vs two_sqrt_T):")
    for y_name, _ in OUTCOMES:
        r1 = ok[(ok["outcome"] == y_name) & (ok["horizon"] == 1) & (ok["bw_rule"] == "h_plus_1")]
        r3 = ok[(ok["outcome"] == y_name) & (ok["horizon"] == 1) & (ok["bw_rule"] == "two_sqrt_T")]
        if len(r1) and len(r3):
            print(f"  {y_name:20s}: h+1 SE={r1.iloc[0]['hac_se']:.4f}"
                  f"  2√T SE={r3.iloc[0]['hac_se']:.4f}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp4_hac_bandwidth
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp4_hac_bandwidth.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel filtered to Family B event window (2025-12-04+)"
seed: null
description: >
  HAC bandwidth sensitivity: Family B re-estimated with BW = h+1 (baseline),
  h+2, and ceil(2*sqrt(T)). Reports beta_hat and SE across rules.
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
