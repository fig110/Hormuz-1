"""
Experiment 5 — Alternative X_t variants.

Re-estimates Family B with X_PortWatch_total (all vessels) vs the baseline
X_PortWatch_tanker. Reports β̂ and SE for all 6 outcomes at h=1, and full
Brent IRF for both variants.

Output: results/exploratory/readiness/exp5_alt_xt.parquet
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import OUTCOMES, fit_lp

PANEL       = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT         = REPO / "results" / "exploratory" / "readiness" / "exp5_alt_xt.parquet"
LINEAGE     = OUT.with_suffix(".parquet.lineage.yaml")

EVENT_START = "2025-12-04"
HORIZONS    = [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30]
X_VARIANTS  = ["X_PortWatch_tanker", "X_PortWatch_total"]


def main():
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])
    sub = panel[panel["date_utc"] >= EVENT_START].copy().reset_index(drop=True)
    print(f"Family B panel: {len(sub)} rows  ({sub['date_utc'].min().date()} – "
          f"{sub['date_utc'].max().date()})")

    records = []
    for x_var in X_VARIANTS:
        for y_name, y_kind in OUTCOMES:
            for h in HORIZONS:
                result = fit_lp(sub, y_name, y_kind, horizon=h, x_variant=x_var,
                                lagged_controls=True)
                records.append(result)

    df = pd.DataFrame(records)
    ok = df[df["ok"] == True]

    print("\nAll outcomes h=1 comparison (tanker vs total):")
    for y_name, _ in OUTCOMES:
        r_tank  = ok[(ok["outcome"] == y_name) & (ok["horizon"] == 1) &
                     (ok["x_variant"] == "X_PortWatch_tanker")]
        r_total = ok[(ok["outcome"] == y_name) & (ok["horizon"] == 1) &
                     (ok["x_variant"] == "X_PortWatch_total")]
        if len(r_tank) and len(r_total):
            rt, ro = r_tank.iloc[0], r_total.iloc[0]
            same_sign = (rt["beta_hat"] * ro["beta_hat"]) > 0
            print(f"  {y_name:20s}: tanker β̂={rt['beta_hat']:+.4f}"
                  f"  total β̂={ro['beta_hat']:+.4f}"
                  f"  {'same sign' if same_sign else 'SIGN FLIP'}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp5_alt_xt
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp5_alt_xt.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel with both X_PortWatch_tanker and X_PortWatch_total columns"
seed: null
description: >
  Alternative X_t: Family B re-estimated with X_PortWatch_total vs baseline
  X_PortWatch_tanker. Reports sign/magnitude comparison for all outcomes at h=1.
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
