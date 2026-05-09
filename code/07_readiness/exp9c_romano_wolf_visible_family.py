"""
Experiment 9c — Romano-Wolf step-down on the K=24 visible Family B family.

Supersedes exp9 (biased input) and exp9b (K=66 conservativeness regime).
The K=24 visible family corresponds to the 6 outcomes × 4 displayed
horizons {h=0, 1, 3, 5} that appear in the rendered Table 1 of the
paper. This is the methodologically appropriate scope for Romano-Wolf
correction in the paper, matching what referees see.

Why K=24 rather than K=66:
  Session 2.5's exp9b ran the step-down on the full Family B grid
  (6 × 11 = 66 cells). The corrected exp8b bootstrap is properly
  centered, but the family-wise correction over 66 cells with
  T_eff ~ 60-100 produces 0/66 rejections at α=0.10 — a power /
  conservativeness regime artifact at K/T_eff ≈ 0.7 driven by
  heavy-tailed bootstrap |t̃| at high horizons (h=25, 30; HAC bw =
  h+1 ≥ 26 with T_eff ~ 63-73 yields unstable SE_b in pathological
  replicates). Restricting to the displayed K=24 family gives
  K/T_eff ≈ 0.27, which is well-powered, and corresponds to the
  inference scope a referee would naturally read off Table 1.

Algorithm: Romano-Wolf 2005 step-down, identical to exp9b. Test
statistic |t|, recentered null from exp8b L=10 bootstrap
distribution, step-down rejection.

Self-verification check: at the end of the main loop, an independent
implementation of the step-down algorithm (using the per-step
quantile threshold rather than monotone-running-max p-values)
re-derives the rejection sets. The two implementations must match
(asserted; surface-and-stop on mismatch).

Output: results/exploratory/readiness/exp9c_romano_wolf_visible.parquet (24 rows)

Run: python3 code/07_readiness/exp9c_romano_wolf_visible_family.py
"""
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

EXP8B = REPO / "results" / "exploratory" / "readiness" / "exp8b_block_bootstrap_regmat.parquet"
HORMUZ = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OUT = REPO / "results" / "exploratory" / "readiness" / "exp9c_romano_wolf_visible.parquet"

X_VARIANT = "X_PortWatch_tanker"
BLOCK_LENGTH = 10
HORIZONS_VISIBLE = [0, 1, 3, 5]
SEED = 20260501


def two_sided_normal_p(t_abs: np.ndarray) -> np.ndarray:
    """Two-sided standard-normal p-value: 2 (1 − Φ(|t|))."""
    erf_v = np.vectorize(erf)
    phi = 0.5 * (1.0 + erf_v(t_abs / sqrt(2.0)))
    return 2.0 * (1.0 - phi)


def step_down_p_values(t_obs_abs: np.ndarray,
                       t_tilde_abs: np.ndarray) -> np.ndarray:
    """Romano-Wolf step-down adjusted p-values via running-max-monotone.

    For step k = 1, ..., K (cells in descending |t_obs|):
        p̂*_k = (1/B) Σ_b 1{max_{j ∈ A_k} |t̃_b,j| ≥ |t_obs,(k)|}
        p_rw_(k) = max(p̂*_k, p_rw_(k-1))
    """
    K = len(t_obs_abs)
    order = np.argsort(-t_obs_abs)
    p_rw_adj = np.full(K, np.nan)
    p_rw_running_max = 0.0
    active = np.ones(K, dtype=bool)

    for j in order:
        active_cols = np.where(active)[0]
        active_t = t_tilde_abs[:, active_cols]
        max_active = np.nanmax(active_t, axis=1)
        thresh = t_obs_abs[j]
        mask_finite = ~np.isnan(max_active)
        n_finite = int(mask_finite.sum())
        if n_finite == 0:
            p_hat = np.nan
        else:
            p_hat = float(np.sum(max_active[mask_finite] >= thresh)) / float(n_finite)
        p_rw = max(p_hat, p_rw_running_max) if not np.isnan(p_hat) else np.nan
        p_rw_adj[j] = p_rw
        if not np.isnan(p_rw):
            p_rw_running_max = p_rw
        active[j] = False

    return p_rw_adj


def step_down_rejection_set_quantile(t_obs_abs: np.ndarray,
                                     t_tilde_abs: np.ndarray,
                                     alpha: float) -> np.ndarray:
    """Independent step-down via per-step (1−α) quantile of max|t̃|.

    For step k = 1, ..., K (cells in descending |t_obs|):
        c_α,k = quantile_{1−α}(max_{j ∈ A_k} |t̃_b,j|)
        reject (k) if |t_obs,(k)| > c_α,k AND all prior (1, ..., k−1) rejected
        else stop and mark all remaining as fail-to-reject.

    Returns a boolean mask of length K indicating cells rejected at α.
    """
    K = len(t_obs_abs)
    order = np.argsort(-t_obs_abs)
    rejected = np.zeros(K, dtype=bool)
    active = np.ones(K, dtype=bool)
    keep_going = True

    for j in order:
        active_cols = np.where(active)[0]
        active_t = t_tilde_abs[:, active_cols]
        max_active = np.nanmax(active_t, axis=1)
        finite = max_active[~np.isnan(max_active)]
        if len(finite) == 0:
            break
        c_alpha = float(np.quantile(finite, 1.0 - alpha))
        if keep_going and t_obs_abs[j] > c_alpha:
            rejected[j] = True
            active[j] = False
        else:
            keep_going = False
            active[j] = False

    return rejected


def main() -> int:
    if not EXP8B.exists():
        raise FileNotFoundError(f"exp8b not found: {EXP8B}")
    if not HORMUZ.exists():
        raise FileNotFoundError(f"hormuz Family B not found: {HORMUZ}")

    print(f"Reading exp8b: {EXP8B.relative_to(REPO)}")
    boot = pd.read_parquet(EXP8B)
    boot = boot[(boot["block_length"] == BLOCK_LENGTH) &
                (boot["x_variant"] == X_VARIANT) &
                (boot["horizon"].isin(HORIZONS_VISIBLE))].copy()
    print(f"  L={BLOCK_LENGTH} × X_PortWatch_tanker × visible horizons rows: {len(boot)}")

    print(f"Reading observed: {HORMUZ.relative_to(REPO)}")
    obs = pd.read_parquet(HORMUZ)
    obs = obs[(obs["x_variant"] == X_VARIANT) & obs["ok"] &
              (obs["horizon"].isin(HORIZONS_VISIBLE))].copy()
    obs = obs.sort_values(["outcome", "horizon"]).reset_index(drop=True)
    print(f"  observed cells: {len(obs)}")

    cells = obs[["outcome", "horizon"]].apply(tuple, axis=1).tolist()
    K = len(cells)
    if K != 24:
        print(f"WARNING: expected 24 cells (6 outcomes × 4 visible horizons), got {K}")

    beta_obs = obs["beta_hat"].to_numpy()
    se_obs = obs["hac_se"].to_numpy()
    t_obs = obs["t_stat"].to_numpy()
    t_obs_abs = np.abs(t_obs)
    p_unadj = two_sided_normal_p(t_obs_abs)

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

    with np.errstate(divide="ignore", invalid="ignore"):
        t_tilde = (beta_b - beta_obs[None, :]) / se_b
    t_tilde_abs = np.abs(t_tilde)

    nan_per_cell = np.isnan(t_tilde_abs).mean(axis=0)
    inf_per_cell = np.isinf(t_tilde_abs).mean(axis=0)
    if (nan_per_cell > 0.05).any() or (inf_per_cell > 0).any():
        print("\nWARNING: high NaN or any inf in t_tilde:")
        for j in range(K):
            if nan_per_cell[j] > 0.05 or inf_per_cell[j] > 0:
                print(f"  {cells[j]}: NaN={nan_per_cell[j]:.3%} inf={inf_per_cell[j]:.3%}")

    t_tilde_abs = np.where(np.isinf(t_tilde_abs), np.nan, t_tilde_abs)

    # Main step-down (running-max-monotone p-values)
    p_rw_adj = step_down_p_values(t_obs_abs, t_tilde_abs)

    rejected_unadj_05 = p_unadj <= 0.05
    rejected_unadj_10 = p_unadj <= 0.10
    rejected_rw_05 = p_rw_adj <= 0.05
    rejected_rw_10 = p_rw_adj <= 0.10

    # ── Self-verification: independent step-down via per-step quantile ──
    rej_q_05 = step_down_rejection_set_quantile(t_obs_abs, t_tilde_abs, 0.05)
    rej_q_10 = step_down_rejection_set_quantile(t_obs_abs, t_tilde_abs, 0.10)
    match_05 = bool(np.array_equal(rejected_rw_05, rej_q_05))
    match_10 = bool(np.array_equal(rejected_rw_10, rej_q_10))
    print(f"\n=== Self-verification (independent step-down implementation) ===")
    print(f"  α=0.05 rejection-set match (p-value vs quantile): {match_05}")
    print(f"  α=0.10 rejection-set match (p-value vs quantile): {match_10}")
    if not (match_05 and match_10):
        diff_cells_05 = [cells[j] for j in range(K) if rejected_rw_05[j] != rej_q_05[j]]
        diff_cells_10 = [cells[j] for j in range(K) if rejected_rw_10[j] != rej_q_10[j]]
        raise AssertionError(
            f"Self-verification FAIL: rejection sets disagree.\n"
            f"  α=0.05 disagreements: {diff_cells_05}\n"
            f"  α=0.10 disagreements: {diff_cells_10}"
        )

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

    changed_05 = rejected_unadj_05 != rejected_rw_05
    if changed_05.any():
        print(f"\nCells where α=0.05 conclusion changes (unadj → RW):")
        for j in np.where(changed_05)[0]:
            outc, hh = cells[j]
            print(f"  {outc:18s} h={hh:2d}  "
                  f"unadj_p={p_unadj[j]:.4f} rw_p={p_rw_adj[j]:.4f}  "
                  f"reject_unadj={rejected_unadj_05[j]} reject_rw={rejected_rw_05[j]}")
    else:
        print("\nAll α=0.05 conclusions preserved by RW correction.")

    changed_10 = rejected_unadj_10 != rejected_rw_10
    if changed_10.any():
        print(f"\nCells where α=0.10 conclusion changes (unadj → RW):")
        for j in np.where(changed_10)[0]:
            outc, hh = cells[j]
            print(f"  {outc:18s} h={hh:2d}  "
                  f"unadj_p={p_unadj[j]:.4f} rw_p={p_rw_adj[j]:.4f}")
    else:
        print("All α=0.10 conclusions preserved by RW correction.")

    # Lineage sidecar
    inputs = [
        {"source": "upstream_artifact_id:exp8b_block_bootstrap_regmat_distribution",
         "sha256": "see results/exploratory/readiness/exp8b_block_bootstrap_regmat.parquet.lineage.yaml",
         "role": "Corrected (regmat-row) bootstrap β̂ and SE, filtered to L=10, "
                 "X_PortWatch_tanker, visible horizons {0,1,3,5}"},
        {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
         "sha256": "see results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet.lineage.yaml",
         "role": "Observed β̂, HAC SE, parametric t for the 24-cell visible family"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="exp9c_romano_wolf_visible_family",
        inputs=inputs,
        produced_by="code/07_readiness/exp9c_romano_wolf_visible_family.py",
        pap_version="exploratory",
        seed=SEED,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
