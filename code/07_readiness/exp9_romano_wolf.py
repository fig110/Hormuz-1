"""
Experiment 9 — Romano-Wolf step-down on the 66-cell Family B family.

Implements the Romano & Wolf (2005, Econometrica) step-down multiple-testing
procedure for the family of 6 outcomes × 11 horizons = 66 LP-IV t-tests
(H_0,j: β_j = 0, two-sided). Bootstrap critical values are derived from
exp8_block_bootstrap.parquet at L=10.

Algorithm (Romano-Wolf 2005, Algorithm 4.1):
  1. Compute observed |t_j| for each cell j = 1, ..., K (K = 66).
  2. For each bootstrap replicate b:
       For each cell j: studentize the recentered draw,
         t̃_b,j = (β̂_b,j - β̂_obs,j) / SE_b,j
     This imposes H_0: β = 0 by recentering the bootstrap β̂ around the
     observed point estimate.
  3. Order cells by |t_obs,j| descending: cell_(1), cell_(2), ..., cell_(K).
  4. Step-down: for k = 1 to K, with active set A_k = {(k), (k+1), ..., (K)},
       p̂*_k = (1/B) Σ_b 1{ max_{j ∈ A_k} |t̃_b,j| ≥ |t_obs,(k)| }
     Adjusted p-value enforces monotonicity:
       p_RW_(k) = max(p̂*_k, p_RW_(k-1)),  with p_RW_(0) = 0.
     Reject H_0,(k) at level α iff p_RW_(k) ≤ α.

Output: results/exploratory/readiness/exp9_romano_wolf.parquet (66 rows).

Schema:
  outcome, horizon, x_variant
  beta_hat, se_hat, t_obs, p_unadj
  p_rw_adj
  rejected_unadj_05, rejected_rw_05
  rejected_unadj_10, rejected_rw_10

Run: python3 code/07_readiness/exp9_romano_wolf.py
"""
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

EXP8 = REPO / "results" / "exploratory" / "readiness" / "exp8_block_bootstrap.parquet"
HORMUZ = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OUT = REPO / "results" / "exploratory" / "readiness" / "exp9_romano_wolf.parquet"

X_VARIANT = "X_PortWatch_tanker"
BLOCK_LENGTH = 10
SEED = 20260501


def two_sided_normal_p(t_abs: np.ndarray) -> np.ndarray:
    """Two-sided standard-normal p-value: 2 (1 - Φ(|t|))."""
    # Phi(x) = 0.5 (1 + erf(x / sqrt(2)))
    erf_v = np.vectorize(erf)
    phi = 0.5 * (1.0 + erf_v(t_abs / sqrt(2.0)))
    return 2.0 * (1.0 - phi)


def main() -> int:
    if not EXP8.exists():
        raise FileNotFoundError(f"exp8 not found: {EXP8}")
    if not HORMUZ.exists():
        raise FileNotFoundError(f"hormuz Family B not found: {HORMUZ}")

    print(f"Reading exp8: {EXP8.relative_to(REPO)}")
    boot = pd.read_parquet(EXP8)
    boot = boot[(boot["block_length"] == BLOCK_LENGTH) &
                (boot["x_variant"] == X_VARIANT)].copy()
    print(f"  L={BLOCK_LENGTH} subset rows: {len(boot)}")

    print(f"Reading observed: {HORMUZ.relative_to(REPO)}")
    obs = pd.read_parquet(HORMUZ)
    obs = obs[(obs["x_variant"] == X_VARIANT) & obs["ok"]].copy()
    obs = obs.sort_values(["outcome", "horizon"]).reset_index(drop=True)
    print(f"  observed cells: {len(obs)}")

    # Cell ordering (66 cells)
    cells = obs[["outcome", "horizon"]].apply(tuple, axis=1).tolist()
    K = len(cells)
    if K != 66:
        print(f"WARNING: expected 66 cells, got {K}")

    beta_obs = obs["beta_hat"].to_numpy()
    se_obs = obs["hac_se"].to_numpy()
    t_obs = obs["t_stat"].to_numpy()
    t_obs_abs = np.abs(t_obs)
    p_unadj = two_sided_normal_p(t_obs_abs)

    # Build (B, K) matrix of bootstrap β̂_b,j and SE_b,j by indexing exp8
    boot["cell"] = list(zip(boot["outcome"], boot["horizon"]))
    cell_to_idx = {c: i for i, c in enumerate(cells)}
    boot = boot[boot["cell"].isin(cell_to_idx.keys())].copy()
    boot["cell_idx"] = boot["cell"].map(cell_to_idx)

    B = int(boot["replicate_id"].max()) + 1
    print(f"  bootstrap replicates per cell: {B}")

    beta_b = np.full((B, K), np.nan)
    se_b = np.full((B, K), np.nan)
    for _, r in boot.iterrows():
        j = int(r["cell_idx"])
        b = int(r["replicate_id"])
        beta_b[b, j] = r["beta_hat_b"]
        se_b[b, j] = r["se_b"]

    # Recentered, studentized statistic under H_0: β=0
    # t̃_b,j = (β_b,j - β_obs,j) / SE_b,j
    with np.errstate(divide="ignore", invalid="ignore"):
        t_tilde = (beta_b - beta_obs[None, :]) / se_b
    t_tilde_abs = np.abs(t_tilde)

    # Diagnostic: NaN / inf rates per cell in t_tilde
    nan_per_cell = np.isnan(t_tilde_abs).mean(axis=0)
    inf_per_cell = np.isinf(t_tilde_abs).mean(axis=0)
    if (nan_per_cell > 0.05).any() or (inf_per_cell > 0).any():
        print("\nWARNING: high NaN or any inf in t_tilde:")
        for j in range(K):
            if nan_per_cell[j] > 0.05 or inf_per_cell[j] > 0:
                print(f"  {cells[j]}: NaN={nan_per_cell[j]:.3%} inf={inf_per_cell[j]:.3%}")

    # Replace inf with NaN; downstream max ignores NaN
    t_tilde_abs = np.where(np.isinf(t_tilde_abs), np.nan, t_tilde_abs)

    # Step-down algorithm on cells sorted by |t_obs| descending
    order = np.argsort(-t_obs_abs)  # indices in descending |t_obs|

    p_rw_adj = np.full(K, np.nan)
    p_rw_running_max = 0.0
    # active mask
    active = np.ones(K, dtype=bool)

    for step_idx, j in enumerate(order):
        # max over still-active cells of |t̃_b|
        active_cols = np.where(active)[0]
        active_t = t_tilde_abs[:, active_cols]
        # rowwise max ignoring NaN
        max_active = np.nanmax(active_t, axis=1)
        # bootstrap p̂*_k
        thresh = t_obs_abs[j]
        # count replicates where max_active >= thresh
        mask_finite = ~np.isnan(max_active)
        n_finite = int(mask_finite.sum())
        if n_finite == 0:
            p_hat = np.nan
        else:
            p_hat = float(np.sum(max_active[mask_finite] >= thresh)) / float(n_finite)
        # enforce monotonicity (non-decreasing along the order)
        p_rw = max(p_hat, p_rw_running_max) if not np.isnan(p_hat) else np.nan
        p_rw_adj[j] = p_rw
        if not np.isnan(p_rw):
            p_rw_running_max = p_rw
        # remove j from active
        active[j] = False

    rejected_unadj_05 = p_unadj <= 0.05
    rejected_unadj_10 = p_unadj <= 0.10
    rejected_rw_05 = p_rw_adj <= 0.05
    rejected_rw_10 = p_rw_adj <= 0.10

    out = obs[["outcome", "horizon", "x_variant"]].copy()
    out["beta_hat"] = beta_obs
    out["se_hat"] = se_obs
    out["t_obs"] = t_obs
    out["p_unadj"] = p_unadj
    out["p_rw_adj"] = p_rw_adj
    out["rejected_unadj_05"] = rejected_unadj_05
    out["rejected_rw_05"] = rejected_rw_05
    out["rejected_unadj_10"] = rejected_unadj_10
    out["rejected_rw_10"] = rejected_rw_10
    out["family_size"] = K
    out["bootstrap_replicates"] = B
    out["block_length"] = BLOCK_LENGTH

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}")

    print(f"\nFamily size: {K}")
    print(f"Bootstrap replicates: {B}")
    print(f"  Unadjusted rejections at α=0.05: {int(rejected_unadj_05.sum())} / {K}")
    print(f"  RW-adjusted rejections at α=0.05: {int(rejected_rw_05.sum())} / {K}")
    print(f"  Unadjusted rejections at α=0.10: {int(rejected_unadj_10.sum())} / {K}")
    print(f"  RW-adjusted rejections at α=0.10: {int(rejected_rw_10.sum())} / {K}")

    # Cells where conclusion changes at α=0.05
    changed_05 = rejected_unadj_05 != rejected_rw_05
    if changed_05.any():
        print(f"\nCells where α=0.05 conclusion changes (unadj → RW):")
        for j in np.where(changed_05)[0]:
            outc, hh = cells[j]
            print(f"  {outc:18s} h={hh:2d}  "
                  f"unadj_p={p_unadj[j]:.4f} rw_p={p_rw_adj[j]:.4f}  "
                  f"reject_unadj={rejected_unadj_05[j]} reject_rw={rejected_rw_05[j]}")

    # Same at α=0.10
    changed_10 = rejected_unadj_10 != rejected_rw_10
    print(f"\nCells where α=0.10 conclusion changes: {int(changed_10.sum())}")

    # Lineage sidecar
    inputs = [
        {"source": "upstream_artifact_id:exp8_block_bootstrap_distribution",
         "sha256": "see results/exploratory/readiness/exp8_block_bootstrap.parquet.lineage.yaml",
         "role": "Bootstrap β̂ and SE per cell per replicate (L=10)"},
        {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
         "sha256": "see results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet.lineage.yaml",
         "role": "Observed β̂, HAC SE, parametric t for the 66-cell family"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="exp9_romano_wolf_pvalues",
        inputs=inputs,
        produced_by="code/07_readiness/exp9_romano_wolf.py",
        pap_version="exploratory",
        seed=SEED,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
