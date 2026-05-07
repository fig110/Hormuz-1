"""
Experiment 8b — Corrected moving-block pair bootstrap (regression-matrix rows).

Retry of exp8 after Session 2's surface-and-stop on biased β̂_b. The fix:
build the LP-IV regression matrix once per (outcome, horizon, x_variant)
cell using `regmat.build_design_matrix`, then bootstrap blocks of post-
construction (X, y) row-pairs — not raw-panel rows. This avoids the
lag-mixing across block boundaries that Session 2's exp8 suffered.

Cross-check assertion: for each cell, regmat-derived β̂ via
`np.linalg.lstsq(X, y)` must match shared.py::fit_lp's β̂_obs within 1e-10
(absolute). Failure surfaces immediately and aborts the run.

Spec (per Session 2.5 prompt):
  - Block lengths: L = 10 headline (66 cells × 2 x_variants = 132 cells
    matching exp8 grid: 6 outcomes × 11 horizons × 2 x_variants);
    L = 5, 20 sensitivity (Brent h=1 / X_PortWatch_tanker only).
  - Replicates: 1000 per (cell, L).
  - Bootstrap: sample ceil(T_eff / L) block-start indices uniformly from
    [0, T_eff - L] with replacement; concatenate L-row blocks, truncate
    to length T_eff.
  - HAC SE on bootstrap sample with bandwidth bw = h + 1 (matching
    Family B headline spec).

Output: results/exploratory/readiness/exp8b_block_bootstrap_regmat.parquet

Run: python3 code/07_readiness/exp8b_block_bootstrap_regmat.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import OUTCOMES, fit_lp
import regmat

sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT = REPO / "results" / "exploratory" / "readiness" / "exp8b_block_bootstrap_regmat.parquet"

SEED = 20260501
N_REPS = 1000
HORIZONS = [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30]
X_VARIANTS = ["X_PortWatch_tanker", "X_PortWatch_total"]
EVENT_START = pd.Timestamp("2025-12-04")
BLOCK_HEADLINE = 10
BLOCK_SENSITIVITY = [5, 20]
SENSITIVITY_OUTCOME = ("brent_fred", "log_diff")
SENSITIVITY_X = "X_PortWatch_tanker"
SENSITIVITY_HORIZON = 1
CROSS_CHECK_TOL = 1e-10


def block_resample_indices(T_eff: int, L: int,
                           rng: np.random.Generator) -> np.ndarray:
    """Sample row indices for one moving-block bootstrap draw.

    Returns an array of length T_eff containing T_eff row-positions sampled
    by concatenating ceil(T_eff/L) blocks of L consecutive original-row
    indices, truncated to T_eff.
    """
    n_blocks = (T_eff + L - 1) // L
    starts = rng.integers(0, T_eff - L + 1, size=n_blocks)
    indices = np.concatenate([np.arange(s, s + L) for s in starts])
    return indices[:T_eff]


def run_cell(panel: pd.DataFrame, outcome: str, kind: str, horizon: int,
             x_variant: str, L: int, n_reps: int,
             rng: np.random.Generator) -> tuple[list[dict], dict]:
    """Run n_reps moving-block bootstrap replicates for one cell.

    Returns (records, diagnostics) where diagnostics carries the cross-
    check pass/fail and observed β̂.
    """
    X, y, _ = regmat.build_design_matrix(
        panel, outcome, kind, horizon, x_variant, lagged_controls=True
    )
    if X is None:
        return [], {"ok": False, "reason": "insufficient sample"}

    # OLS β̂ on the original (X, y) — must match shared.fit_lp's β̂.
    coef_obs, *_ = np.linalg.lstsq(X, y, rcond=None)
    beta_obs_regmat = float(coef_obs[1])

    # Cross-check vs shared.fit_lp
    fit = fit_lp(panel, outcome, kind, horizon, x_variant,
                 lagged_controls=True, bw_override=horizon + 1)
    if not fit["ok"]:
        return [], {"ok": False, "reason": "shared.fit_lp not ok"}
    beta_obs_shared = float(fit["beta_hat"])
    delta = abs(beta_obs_regmat - beta_obs_shared)
    if delta > CROSS_CHECK_TOL:
        raise AssertionError(
            f"Cross-check FAIL: cell ({outcome}, h={horizon}, {x_variant}) "
            f"regmat β̂={beta_obs_regmat:.10f} vs shared β̂={beta_obs_shared:.10f}, "
            f"|Δ|={delta:.2e} > tol {CROSS_CHECK_TOL:.0e}"
        )

    T_eff = len(y)
    bw = horizon + 1
    records = []
    for b in range(n_reps):
        idx = block_resample_indices(T_eff, L, rng)
        X_b = X[idx]
        y_b = y[idx]
        coef_b, *_ = np.linalg.lstsq(X_b, y_b, rcond=None)
        resid_b = y_b - X_b @ coef_b
        se_arr = regmat.hac_sandwich(X_b, resid_b, bw=bw)
        beta_b = float(coef_b[1])
        se_b = float(se_arr[1])
        t_b = beta_b / se_b if se_b > 0 else float("nan")
        records.append({
            "outcome": outcome,
            "horizon": horizon,
            "x_variant": x_variant,
            "block_length": L,
            "replicate_id": b,
            "beta_hat_b": beta_b,
            "se_b": se_b,
            "t_b": t_b,
            "n_obs_b": T_eff,
        })

    diagnostics = {
        "ok": True,
        "beta_obs_regmat": beta_obs_regmat,
        "beta_obs_shared": beta_obs_shared,
        "cross_check_delta": delta,
        "T_eff": T_eff,
    }
    return records, diagnostics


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
          f"sensitivity L={BLOCK_SENSITIVITY} (Brent h=1 X_PortWatch_tanker only)")
    print(f"Cross-check tolerance: |Δβ̂| ≤ {CROSS_CHECK_TOL:.0e}")

    records: list[dict] = []
    cross_check_max = 0.0

    # Headline grid: 6 outcomes × 11 horizons × 2 x_variants at L=10
    print(f"\n=== L={BLOCK_HEADLINE} headline grid (6 × 11 × 2 = 132 cells) ===")
    for x_variant in X_VARIANTS:
        for outcome, kind in OUTCOMES:
            for h in HORIZONS:
                t_cell = time.time()
                cell_records, diag = run_cell(
                    panel_b, outcome, kind, h, x_variant,
                    BLOCK_HEADLINE, N_REPS, rng,
                )
                if not diag["ok"]:
                    print(f"  {outcome:18s} h={h:2d} {x_variant:20s}: SKIP ({diag.get('reason','?')})")
                    continue
                records.extend(cell_records)
                cross_check_max = max(cross_check_max, diag["cross_check_delta"])
                elapsed = time.time() - t_cell
                print(f"  {outcome:18s} h={h:2d} {x_variant:20s}: "
                      f"{N_REPS} reps in {elapsed:5.2f}s  "
                      f"T_eff={diag['T_eff']:3d}  "
                      f"β̂_obs={diag['beta_obs_regmat']:+.4f}  "
                      f"Δ={diag['cross_check_delta']:.1e}")

    # Sensitivity: Brent h=1 X_PortWatch_tanker at L=5 and L=20
    out_sens, kind_sens = SENSITIVITY_OUTCOME
    for L in BLOCK_SENSITIVITY:
        print(f"\n=== L={L} sensitivity ({out_sens} h={SENSITIVITY_HORIZON} {SENSITIVITY_X}) ===")
        t_cell = time.time()
        cell_records, diag = run_cell(
            panel_b, out_sens, kind_sens, SENSITIVITY_HORIZON,
            SENSITIVITY_X, L, N_REPS, rng,
        )
        if not diag["ok"]:
            print(f"  SKIP ({diag.get('reason','?')})")
            continue
        records.extend(cell_records)
        cross_check_max = max(cross_check_max, diag["cross_check_delta"])
        elapsed = time.time() - t_cell
        print(f"  {N_REPS} reps in {elapsed:.2f}s  T_eff={diag['T_eff']}  "
              f"β̂_obs={diag['beta_obs_regmat']:+.4f}  Δ={diag['cross_check_delta']:.1e}")

    print(f"\nCross-check max |Δβ̂| across all cells: {cross_check_max:.2e}  "
          f"(tol {CROSS_CHECK_TOL:.0e}: {'PASS' if cross_check_max <= CROSS_CHECK_TOL else 'FAIL'})")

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

    # Per-cell extreme-t report (>5% replicates with |t| > 50)
    finite_t = df.dropna(subset=["t_b"])
    if len(finite_t) > 0:
        extreme = (finite_t.assign(extreme=finite_t["t_b"].abs() > 50)
                   .groupby(["outcome", "horizon", "x_variant", "block_length"])["extreme"]
                   .mean())
        high_ext = extreme[extreme > 0.05]
        if len(high_ext) > 0:
            print("\nWARNING: cells with >5% |t|>50:")
            print(high_ext.to_string())

    # Headline diagnostic — Brent h=1 / X_PortWatch_tanker across block lengths
    fit_obs = fit_lp(panel_b, "brent_fred", "log_diff", 1,
                     "X_PortWatch_tanker", lagged_controls=True, bw_override=2)
    beta_obs = fit_obs["beta_hat"]
    print(f"\n=== Brent h=1 X_PortWatch_tanker — bootstrap distribution by block length ===")
    print(f"OBSERVED: β̂ = {beta_obs:+.4f}  HAC_SE = {fit_obs['hac_se']:.4f}")
    for L in [5, BLOCK_HEADLINE, 20]:
        sub = df[(df["outcome"] == "brent_fred") & (df["horizon"] == 1) &
                 (df["x_variant"] == "X_PortWatch_tanker") &
                 (df["block_length"] == L)]
        if len(sub) == 0:
            continue
        bvals = sub["beta_hat_b"].values
        sevals = sub["se_b"].values
        bias_se = (np.nanmean(bvals) - beta_obs) / np.nanstd(bvals, ddof=1)
        lo = float(np.percentile(bvals, 2.5))
        hi = float(np.percentile(bvals, 97.5))
        covers = lo <= beta_obs <= hi
        print(f"  L={L:2d}: β̂_b mean={np.nanmean(bvals):+.4f}  std={np.nanstd(bvals, ddof=1):.4f}  "
              f"bias_SE={bias_se:+.3f}  pct_CI=[{lo:+.4f}, {hi:+.4f}]  covers_obs={covers}")

    elapsed_total = time.time() - t_start
    parquet_size_kib = OUT.stat().st_size / 1024
    print(f"\nTotal wall-clock: {elapsed_total:.1f}s ({elapsed_total/60:.2f}min)")
    print(f"Parquet size: {parquet_size_kib:.1f} KiB")

    # Lineage sidecar
    inputs = [
        {"source": "this_repo_dataset_id:daily_lp_iv_panel",
         "sha256": "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml",
         "role": "Family B event-window panel; regmat builds design matrix once per cell"},
        {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
         "sha256": "see results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet.lineage.yaml",
         "role": "Cross-check baseline (β̂_obs from shared.fit_lp)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="exp8b_block_bootstrap_regmat_distribution",
        inputs=inputs,
        produced_by="code/07_readiness/exp8b_block_bootstrap_regmat.py",
        pap_version="exploratory",
        seed=SEED,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
