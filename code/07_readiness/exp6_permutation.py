"""
Experiment 6 — Permutation / placebo test.

Generates ~400 placebo event dates between 2024-03-20 and 2025-12-01.
For each placebo date: constructs a 60-day pre + 64-day post window using
the real PortWatch data; runs Brent h=1 LP regression.
Builds null distribution of β̂; reports p-value for the real result (+2.067).

Real result: β̂_brent_h1 = +2.067 (from hormuz_results_family_b.parquet).

Output: results/exploratory/readiness/exp6_permutation.parquet
"""
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import fit_lp

PANEL       = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT         = REPO / "results" / "exploratory" / "readiness" / "exp6_permutation.parquet"
LINEAGE     = OUT.with_suffix(".parquet.lineage.yaml")

REAL_BETA   = 2.067
PLACEBO_START = pd.Timestamp("2024-03-20")
PLACEBO_END   = pd.Timestamp("2025-12-01")
PRE_DAYS    = 60
POST_DAYS   = 64
H_TARGET    = 1
X_VARIANT   = "X_PortWatch_tanker"
Y_NAME      = "brent_fred"
Y_KIND      = "log_diff"
SEED        = 20260501
N_PLACEBO   = 400


def build_placebo_panel(panel_full: pd.DataFrame, placebo_date: pd.Timestamp,
                        pre_days: int, post_days: int) -> pd.DataFrame:
    """Slice panel around a placebo event date."""
    start = placebo_date - pd.Timedelta(days=pre_days * 2)
    end   = placebo_date + pd.Timedelta(days=post_days * 2)
    window = panel_full[
        (panel_full["date_utc"] >= start) & (panel_full["date_utc"] <= end)
    ].copy().sort_values("date_utc").reset_index(drop=True)

    pre_rows  = window[window["date_utc"] < placebo_date].tail(pre_days)
    post_rows = window[window["date_utc"] >= placebo_date].head(post_days)
    return pd.concat([pre_rows, post_rows], ignore_index=True)


def main():
    rng = np.random.default_rng(SEED)

    panel_full = pd.read_parquet(PANEL)
    panel_full["date_utc"] = pd.to_datetime(panel_full["date_utc"])

    trading_days = panel_full[
        (panel_full["date_utc"] >= PLACEBO_START) &
        (panel_full["date_utc"] <= PLACEBO_END)
    ]["date_utc"].sort_values().values

    if len(trading_days) < N_PLACEBO:
        placebo_dates = list(trading_days)
    else:
        idx = rng.choice(len(trading_days), size=N_PLACEBO, replace=False)
        placebo_dates = [pd.Timestamp(trading_days[i]) for i in sorted(idx)]

    print(f"Running {len(placebo_dates)} placebo regressions...")
    records = []
    skipped = 0
    for i, pdate in enumerate(placebo_dates):
        sub = build_placebo_panel(panel_full, pdate, PRE_DAYS, POST_DAYS)
        if len(sub) < 20:
            skipped += 1
            continue
        result = fit_lp(
            sub, Y_NAME, Y_KIND, horizon=H_TARGET,
            x_variant=X_VARIANT, lagged_controls=True, min_obs=20,
        )
        result["placebo_date"] = pdate.date().isoformat()
        records.append(result)
        if (i + 1) % 50 == 0:
            print(f"  {i + 1}/{len(placebo_dates)} done...")

    df = pd.DataFrame(records)
    ok_df = df[df["ok"] == True]
    print(f"\nCompleted: {len(ok_df)} regressions ({skipped} skipped for insufficient data).")

    null_betas = ok_df["beta_hat"].values
    p_right = float((null_betas >= REAL_BETA).mean())
    p_two   = float((np.abs(null_betas) >= abs(REAL_BETA)).mean())
    pct     = float((null_betas < REAL_BETA).mean()) * 100

    print(f"\nNull distribution of Brent h=1 β̂:")
    print(f"  N placebo regressions: {len(null_betas)}")
    print(f"  Null mean:  {null_betas.mean():+.4f}")
    print(f"  Null std:   {null_betas.std():.4f}")
    print(f"  Null p5–p95: [{np.percentile(null_betas, 5):.4f}, {np.percentile(null_betas, 95):.4f}]")
    print(f"\nReal β̂ = {REAL_BETA:+.4f}")
    print(f"  One-sided p-value (β̂ ≥ real): {p_right:.4f}")
    print(f"  Two-sided p-value (|β̂| ≥ |real|): {p_two:.4f}")
    print(f"  Percentile of real result: {pct:.1f}th")

    meta_row = pd.DataFrame([{
        "outcome": "brent_fred", "horizon": H_TARGET, "x_variant": X_VARIANT,
        "ok": True, "placebo_date": "REAL_RESULT",
        "beta_hat": REAL_BETA, "null_mean": null_betas.mean(),
        "null_std": null_betas.std(), "p_one_sided": p_right,
        "p_two_sided": p_two, "percentile": pct,
        "n_placebo": len(null_betas),
    }])
    df_out = pd.concat([df, meta_row], ignore_index=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df_out.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp6_permutation
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp6_permutation.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel — placebo windows constructed from real PortWatch X_t data"
seed: {SEED}
description: >
  Permutation test: {N_PLACEBO} placebo event dates (2024-03-20 to 2025-12-01).
  Builds null distribution of Brent h=1 beta_hat; p-value for real result +{REAL_BETA}.
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
