"""
Experiment 1 — Pre-trends test.

Runs LP regressions using ONLY the pre-event window (2025-12-04 to 2026-02-27),
i.e. the period when the transit collapse was already underway but before the
2026-02-28 military strikes. If the strikes are the causal driver (not just the
transit disruption alone), β̂ should be near zero and insignificant here.

Output: results/exploratory/readiness/exp1_pretrends_results.parquet
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import OUTCOMES, fit_lp

PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT   = REPO / "results" / "exploratory" / "readiness" / "exp1_pretrends_results.parquet"
LINEAGE = OUT.with_suffix(".parquet.lineage.yaml")

PRETREND_START = "2025-12-04"
PRETREND_END   = "2026-02-27"
X_VARIANT      = "X_PortWatch_tanker"
HORIZONS       = [0, 1, 2, 3, 5, 7, 10]


def main():
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])

    pretrend_panel = panel[
        (panel["date_utc"] >= PRETREND_START) &
        (panel["date_utc"] <= PRETREND_END)
    ].copy().reset_index(drop=True)

    print(f"Pre-trend window rows: {len(pretrend_panel)}")
    print(f"Date range: {pretrend_panel['date_utc'].min().date()} – "
          f"{pretrend_panel['date_utc'].max().date()}")

    records = []
    for y_name, y_kind in OUTCOMES:
        for h in HORIZONS:
            result = fit_lp(
                pretrend_panel, y_name, y_kind, horizon=h,
                x_variant=X_VARIANT, lagged_controls=True, min_obs=20,
            )
            records.append(result)

    df = pd.DataFrame(records)
    ok = df[df["ok"] == True]
    print(f"\nCompleted: {len(ok)} regressions ({len(df) - len(ok)} skipped).")
    if len(ok) > 0:
        brent_h1 = ok[(ok["outcome"] == "brent_fred") & (ok["horizon"] == 1)]
        if len(brent_h1):
            row = brent_h1.iloc[0]
            sig = abs(row["t_stat"]) > 1.96
            print(f"  Brent h=1: β̂={row['beta_hat']:.4f}  SE={row['hac_se']:.4f}"
                  f"  t={row['t_stat']:.2f}  {'SIGNIFICANT' if sig else 'not significant'}")
        print("\nAll outcomes h=1:")
        for y_name, _ in OUTCOMES:
            row = ok[(ok["outcome"] == y_name) & (ok["horizon"] == 1)]
            if len(row):
                r = row.iloc[0]
                print(f"  {y_name:20s}: β̂={r['beta_hat']:+.4f}  t={r['t_stat']:+.2f}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp1_pretrends_results
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp1_pretrends.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel — pre-trend window filter applied (2025-12-04 to 2026-02-27)"
seed: null
description: >
  Pre-trends test: LP regressions on pre-event window only.
  If identification is valid, beta_hat should be near zero and insignificant
  (transit disruption alone did not move financial markets before military strikes).
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
