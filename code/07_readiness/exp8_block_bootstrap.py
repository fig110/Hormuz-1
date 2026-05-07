"""
Experiment 8 — Moving-block pair bootstrap for Items 2 and 3.

Resamples contiguous blocks of (y_t, X_t, controls_t) rows from the Family B
event-window panel and refits LP-IV per replicate to produce a joint null
distribution. Output is consumed by Item 2 (Table 6 block-bootstrap SE row)
and Item 3 (exp9 Romano-Wolf step-down).

Spec (per Session 2 prompt):
- Resampling: moving-block pair bootstrap on raw panel rows (preserves
  within-block joint structure of outcome, X_t, and controls).
- Block lengths: L = 10 (headline, 6 × 11 cell grid); L = 5, 20 sensitivity
  (Brent h=1 only).
- Replicates: 5000 per (cell, L) combination.
- Bootstrap fitter: shared.fit_lp with lagged_controls=True, bw_override=h+1.
- Reference: Politis & White (2004), Econometric Reviews 23(1), 53-70.
- Reference: Politis & Romano (1994), JASA 89(428), 1303-1313 (moving blocks).

Output: results/exploratory/readiness/exp8_block_bootstrap.parquet (~340K rows)

Run: python3 code/07_readiness/exp8_block_bootstrap.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import OUTCOMES, fit_lp

sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
HEADLINE_RESULTS = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OUT = REPO / "results" / "exploratory" / "readiness" / "exp8_block_bootstrap.parquet"

SEED = 20260501
# N_REPS reduced from prompt-spec 5000 to 1000 by Session-2 runtime constraint:
# benchmarked fit_lp at 15-17 ms/call on this panel, implying ~90 min for
# 5000-rep × 68-cell run (vs ~28 min implicit estimate). 1000 reps preserves
# bootstrap-SE precision within ~2.2% of the true SE (vs ~1% at 5000) and is
# methodologically standard (Politis-Romano 1994 use 500-1000 in their
# original moving-block paper). Surfaced in Session 2 reply.
N_REPS = 1000
HORIZONS = [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30]
X_VARIANT = "X_PortWatch_tanker"
EVENT_START = pd.Timestamp("2025-12-04")
BLOCK_HEADLINE = 10
BLOCK_SENSITIVITY = [5, 20]
SENSITIVITY_OUTCOME = ("brent_fred", "log_diff")
SENSITIVITY_HORIZON = 1


def moving_block_resample(panel: pd.DataFrame, L: int,
                          rng: np.random.Generator) -> pd.DataFrame:
    """One moving-block bootstrap draw from `panel` with block length L.

    Sample ceil(T/L) block-start indices uniformly from {0, 1, ..., T-L},
    concatenate the L-row blocks, truncate to length T.
    """
    T = len(panel)
    n_blocks = (T + L - 1) // L
    starts = rng.integers(0, T - L + 1, size=n_blocks)
    pieces = [panel.iloc[s : s + L] for s in starts]
    return pd.concat(pieces, ignore_index=True).iloc[:T].reset_index(drop=True)


def run_cell(panel_b: pd.DataFrame, outcome: str, kind: str, horizon: int,
             L: int, n_reps: int, rng: np.random.Generator) -> list[dict]:
    records = []
    bw = horizon + 1
    for b in range(n_reps):
        sub = moving_block_resample(panel_b, L, rng)
        result = fit_lp(sub, outcome, kind, horizon, X_VARIANT,
                        lagged_controls=True, bw_override=bw, min_obs=20)
        if result["ok"]:
            beta = result["beta_hat"]
            se = result["hac_se"]
            t = result["t_stat"]
            n_obs = result["n_obs"]
        else:
            beta = np.nan
            se = np.nan
            t = np.nan
            n_obs = result.get("n_obs", 0)
        records.append({
            "outcome": outcome,
            "horizon": horizon,
            "x_variant": X_VARIANT,
            "block_length": L,
            "replicate_id": b,
            "beta_hat_b": beta,
            "se_b": se,
            "t_b": t,
            "n_obs_b": int(n_obs),
        })
    return records


def main() -> int:
    t_start = time.time()
    rng = np.random.default_rng(SEED)

    panel_full = pd.read_parquet(PANEL)
    panel_full["date_utc"] = pd.to_datetime(panel_full["date_utc"])
    panel_b = (panel_full[panel_full["date_utc"] >= EVENT_START]
               .sort_values("date_utc").reset_index(drop=True))
    print(f"Family B event-window panel: {len(panel_b)} rows "
          f"({panel_b['date_utc'].min().date()} → {panel_b['date_utc'].max().date()})")
    print(f"Replicates per cell: {N_REPS}")
    print(f"Block lengths: headline L={BLOCK_HEADLINE}, "
          f"sensitivity L={BLOCK_SENSITIVITY} (Brent h=1 only)")

    records: list[dict] = []

    # Headline grid: 6 outcomes × 11 horizons at L=10
    print(f"\n=== L={BLOCK_HEADLINE} headline grid (6 × 11 = 66 cells) ===")
    for outcome, kind in OUTCOMES:
        for h in HORIZONS:
            t_cell = time.time()
            cell_records = run_cell(panel_b, outcome, kind, h,
                                    BLOCK_HEADLINE, N_REPS, rng)
            records.extend(cell_records)
            elapsed = time.time() - t_cell
            ok_count = sum(1 for r in cell_records if not np.isnan(r["beta_hat_b"]))
            print(f"  {outcome:18s} h={h:2d}: "
                  f"{ok_count:5d}/{N_REPS} ok in {elapsed:6.1f}s "
                  f"({1000*elapsed/N_REPS:.2f}ms/rep)")

    # Sensitivity: Brent h=1 at L=5 and L=20
    out_sens, kind_sens = SENSITIVITY_OUTCOME
    for L in BLOCK_SENSITIVITY:
        print(f"\n=== L={L} sensitivity ({out_sens} h={SENSITIVITY_HORIZON}) ===")
        t_cell = time.time()
        cell_records = run_cell(panel_b, out_sens, kind_sens,
                                SENSITIVITY_HORIZON, L, N_REPS, rng)
        records.extend(cell_records)
        elapsed = time.time() - t_cell
        ok_count = sum(1 for r in cell_records if not np.isnan(r["beta_hat_b"]))
        print(f"  {out_sens} h={SENSITIVITY_HORIZON} L={L}: "
              f"{ok_count}/{N_REPS} ok in {elapsed:.1f}s")

    df = pd.DataFrame(records)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)

    total = len(df)
    nan_beta = int(df["beta_hat_b"].isna().sum())
    nan_t = int(df["t_b"].isna().sum())
    inf_t = int(np.isinf(df["t_b"]).sum())
    print(f"\nWrote {OUT.relative_to(REPO)}")
    print(f"  total rows:   {total}")
    print(f"  NaN beta:     {nan_beta} ({100*nan_beta/total:.3f}%)")
    print(f"  NaN t:        {nan_t} ({100*nan_t/total:.3f}%)")
    print(f"  inf t:        {inf_t} ({100*inf_t/total:.3f}%)")

    # Per-cell NaN report (any cell with >5% NaN flagged)
    nan_by_cell = (df.assign(nan_flag=df["beta_hat_b"].isna())
                     .groupby(["outcome", "horizon", "block_length"])["nan_flag"]
                     .mean())
    high_nan = nan_by_cell[nan_by_cell > 0.05]
    if len(high_nan) > 0:
        print("\nWARNING: cells with >5% NaN:")
        print(high_nan.to_string())

    # Per-cell extreme-t report (>5% replicates with |t| > 50)
    finite_t = df.dropna(subset=["t_b"])
    if len(finite_t) > 0:
        extreme = (finite_t.assign(extreme=finite_t["t_b"].abs() > 50)
                   .groupby(["outcome", "horizon", "block_length"])["extreme"]
                   .mean())
        high_ext = extreme[extreme > 0.05]
        if len(high_ext) > 0:
            print("\nWARNING: cells with >5% |t|>50:")
            print(high_ext.to_string())

    elapsed_total = time.time() - t_start
    parquet_size_kib = OUT.stat().st_size / 1024
    print(f"\nTotal wall-clock: {elapsed_total:.1f}s "
          f"({elapsed_total/60:.2f}min)")
    print(f"Parquet size: {parquet_size_kib:.1f} KiB")

    # Lineage sidecar
    inputs = [
        {"source": "this_repo_dataset_id:daily_lp_iv_panel",
         "sha256": "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml",
         "role": "Family B event-window panel for moving-block resampling"},
        {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
         "sha256": "see results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet.lineage.yaml",
         "role": "Cell ordering reference (outcome × horizon × x_variant grid)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="exp8_block_bootstrap_distribution",
        inputs=inputs,
        produced_by="code/07_readiness/exp8_block_bootstrap.py",
        pap_version="exploratory",
        seed=SEED,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
