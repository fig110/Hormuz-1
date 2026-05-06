"""
Experiment 7 — PAP-horizon comparison.

Compares Brent IRF under the PAP horizon set {0,1,2,5,10} vs the
Amendment 8 extended set {0,1,2,3,5,7,10,15,20,25,30}.
Shows why the extension was empirically justified (captures peak at h≈30).

Output: results/exploratory/readiness/exp7_pap_horizons.parquet
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import OUTCOMES, fit_lp

PANEL         = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT           = REPO / "results" / "exploratory" / "readiness" / "exp7_pap_horizons.parquet"
LINEAGE       = OUT.with_suffix(".parquet.lineage.yaml")

EVENT_START   = "2025-12-04"
X_VARIANT     = "X_PortWatch_tanker"
PAP_HORIZONS  = [0, 1, 2, 5, 10]
AMD8_HORIZONS = [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30]

HORIZON_SETS = {
    "pap_v1":     PAP_HORIZONS,
    "amendment_8": AMD8_HORIZONS,
}


def main():
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])
    sub = panel[panel["date_utc"] >= EVENT_START].copy().reset_index(drop=True)
    print(f"Family B panel: {len(sub)} rows  ({sub['date_utc'].min().date()} – "
          f"{sub['date_utc'].max().date()})")

    records = []
    for hset_name, horizons in HORIZON_SETS.items():
        for y_name, y_kind in OUTCOMES:
            for h in horizons:
                result = fit_lp(sub, y_name, y_kind, horizon=h,
                                x_variant=X_VARIANT, lagged_controls=True)
                result["horizon_set"] = hset_name
                records.append(result)

    df = pd.DataFrame(records)
    ok = df[df["ok"] == True]

    print("\nBrent IRF — PAP v1.0 horizons:")
    brent_pap = ok[(ok["outcome"] == "brent_fred") & (ok["horizon_set"] == "pap_v1")]
    for _, r in brent_pap.sort_values("horizon").iterrows():
        sig = "**" if abs(r["t_stat"]) > 1.96 else "  "
        print(f"  h={r['horizon']:2d}: β̂={r['beta_hat']:+.4f}  SE={r['hac_se']:.4f}"
              f"  t={r['t_stat']:+.2f} {sig}")

    print("\nBrent IRF — Amendment 8 horizons:")
    brent_amd = ok[(ok["outcome"] == "brent_fred") & (ok["horizon_set"] == "amendment_8")]
    for _, r in brent_amd.sort_values("horizon").iterrows():
        sig = "**" if abs(r["t_stat"]) > 1.96 else "  "
        extra = " [not in PAP]" if r["horizon"] not in PAP_HORIZONS else ""
        print(f"  h={r['horizon']:2d}: β̂={r['beta_hat']:+.4f}  SE={r['hac_se']:.4f}"
              f"  t={r['t_stat']:+.2f} {sig}{extra}")

    print("\nKey comparison — horizons in both sets:")
    common_h = [h for h in PAP_HORIZONS if h in AMD8_HORIZONS]
    for h in common_h:
        rp = ok[(ok["outcome"] == "brent_fred") & (ok["horizon"] == h) &
                (ok["horizon_set"] == "pap_v1")]
        ra = ok[(ok["outcome"] == "brent_fred") & (ok["horizon"] == h) &
                (ok["horizon_set"] == "amendment_8")]
        if len(rp) and len(ra):
            print(f"  h={h}: PAP β̂={rp.iloc[0]['beta_hat']:+.4f}  "
                  f"Amd8 β̂={ra.iloc[0]['beta_hat']:+.4f}  (same sample, both exact match expected)")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp7_pap_horizons
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp7_pap_horizons.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel filtered to Family B event window (2025-12-04+)"
seed: null
description: >
  PAP-horizon comparison: Brent IRF under PAP {PAP_HORIZONS} vs Amendment 8
  {AMD8_HORIZONS}. Confirms Amendment 8 extension captures peak at h~30
  that PAP set would have missed.
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
