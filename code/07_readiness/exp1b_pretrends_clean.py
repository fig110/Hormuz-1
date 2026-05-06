"""
Experiment 1b — Clean pre-trend test.

Runs LP regressions on the genuinely clean pre-shock window 2024-09-01 to
2024-11-30: 14+ months before any transit deterioration, X_t ≈ 0 (full
baseline, n_tanker ~50/day). Session 7.1 Exp 1 used 2025-12-04 – 2026-02-27
which was contaminated by the transit collapse itself.

If identification is valid, β̂ should be near zero and insignificant for ALL
outcomes in this clean window.

Output: results/exploratory/readiness/exp1b_pretrends_clean_window.parquet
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
OUT   = REPO / "results" / "exploratory" / "readiness" / "exp1b_pretrends_clean_window.parquet"
LINEAGE = OUT.with_suffix(".parquet.lineage.yaml")

CLEAN_START = "2024-09-01"
CLEAN_END   = "2024-11-30"
X_VARIANT   = "X_PortWatch_tanker"
HORIZONS    = [0, 1, 2, 3, 5, 7, 10]


def main():
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])

    clean = (panel[(panel["date_utc"] >= CLEAN_START) &
                   (panel["date_utc"] <= CLEAN_END)]
             .copy().reset_index(drop=True))

    print(f"Clean window rows: {len(clean)}")
    print(f"Date range: {clean['date_utc'].min().date()} – {clean['date_utc'].max().date()}")
    print(f"X_PortWatch_tanker: mean={clean['X_PortWatch_tanker'].mean():.4f}  "
          f"std={clean['X_PortWatch_tanker'].std():.4f}  "
          f"max={clean['X_PortWatch_tanker'].max():.4f}")

    records = []
    for y_name, y_kind in OUTCOMES:
        for h in HORIZONS:
            result = fit_lp(
                clean, y_name, y_kind, horizon=h,
                x_variant=X_VARIANT, lagged_controls=True, min_obs=15,
            )
            records.append(result)

    df = pd.DataFrame(records)
    ok = df[df["ok"] == True]
    print(f"\nCompleted: {len(ok)} regressions ({len(df) - len(ok)} skipped).")

    print("\nAll outcomes h=1:")
    clean_flag = True
    for y_name, _ in OUTCOMES:
        row = ok[(ok["outcome"] == y_name) & (ok["horizon"] == 1)]
        if len(row):
            r = row.iloc[0]
            sig = abs(r["t_stat"]) > 1.96
            if sig:
                clean_flag = False
            tag = " *** SIGNIFICANT" if sig else ""
            print(f"  {y_name:20s}: β̂={r['beta_hat']:+.4f}  SE={r['hac_se']:.4f}"
                  f"  t={r['t_stat']:+.2f}{tag}")

    print(f"\nPre-trend identification verdict: {'CLEAN — all h=1 n.s.' if clean_flag else 'FLAG — at least one outcome significant'}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp1b_pretrends_clean_window
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp1b_pretrends_clean.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel — genuinely clean pre-shock window (2024-09-01 to 2024-11-30)"
seed: null
description: >
  Clean pre-trend test: LP regressions on 2024-09-01 to 2024-11-30 window,
  where X_t is near baseline (mean=-0.28, no transit collapse yet).
  Session 7.1 Exp 1 window (2025-12-04 to 2026-02-27) was contaminated by
  the transit collapse; this window is genuinely clean.
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
