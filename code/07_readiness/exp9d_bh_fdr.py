"""
Experiment 9d — Benjamini-Hochberg FDR + Holm step-down on the K=24 visible family.

Delivers Item 3 after FWER-bootstrap methods (exp9b RW K=66, exp9c
RW K=24) and Bonferroni-Holm both fail to reject any hypothesis at
α=0.10 in this T_eff regime. BH-FDR controls a different quantity
(expected false discovery proportion among rejections) that scales
the threshold linearly with rank rather than with K alone, and is
expected to deliver substantive rejections.

Family: K=24 cells (6 outcomes × {h=0, 1, 3, 5} × X_PortWatch_tanker),
identical to exp9c. Matches displayed Table 1.

Input choice: this script reads exp9c parquet rather than recomputing
parametric p-values from hormuz_results_family_b. Reasons:
  - exp9c already filtered the family to K=24 visible cells.
  - exp9c's `p_unadj` column is computed via the standard two-sided
    normal CDF on the parametric Newey-West HAC t-stat, which is the
    same input BH-FDR / Holm should consume.
  - Reusing exp9c's column avoids any subtle drift in the p-value
    computation across scripts.

BH-FDR procedure (Benjamini & Hochberg 1995, JRSS-B 57(1)):
  1. Sort p-values: p_(1) ≤ p_(2) ≤ ... ≤ p_(K).
  2. At level α, threshold at rank k: t_k = (k/K) × α.
  3. Find largest k* with p_(k*) ≤ t_(k*); reject H_(1), …, H_(k*).
  4. Adjusted p-value at rank k:
     p_BH^(k) = min over j ≥ k of (K/j) × p_(j),  capped at 1.

Holm step-down:
  1. Sort p-values ascending.
  2. At level α, reject H_(k) iff p_(j) ≤ α/(K - j + 1) for all j ≤ k.
  3. Adjusted: p_Holm^(k) = max over j ≤ k of (K - j + 1) × p_(j),
     capped at 1.

Self-verification: BH-FDR computed by two independent paths
(rank-threshold comparison vs the monotonized adjusted-p formula);
rejection sets must match. Same pattern as exp9c.

Output: results/exploratory/readiness/exp9d_bh_fdr.parquet (24 rows)

Run: python3 code/07_readiness/exp9d_bh_fdr.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

EXP9C = REPO / "results" / "exploratory" / "readiness" / "exp9c_romano_wolf_visible.parquet"
OUT = REPO / "results" / "exploratory" / "readiness" / "exp9d_bh_fdr.parquet"


def bh_adjusted_pvalues(p_unadj: np.ndarray) -> np.ndarray:
    """BH step-up adjusted p-values (Benjamini-Hochberg 1995).

    Returns array aligned with p_unadj's input order (not the sorted
    order). Adjusted p at rank k = min over j ≥ k of (K/j) × p_(j),
    capped at 1.
    """
    K = len(p_unadj)
    order = np.argsort(p_unadj)            # ascending order
    p_sorted = p_unadj[order]
    ranks = np.arange(1, K + 1)
    raw_adj = p_sorted * K / ranks         # (K/j) × p_(j)
    raw_adj = np.minimum(raw_adj, 1.0)
    # Step-up monotonization: cumulative min from the largest rank back.
    p_bh_sorted = np.minimum.accumulate(raw_adj[::-1])[::-1]
    # Restore original input order
    p_bh = np.empty(K)
    p_bh[order] = p_bh_sorted
    return p_bh


def holm_adjusted_pvalues(p_unadj: np.ndarray) -> np.ndarray:
    """Holm step-down adjusted p-values.

    Adjusted p at rank k = max over j ≤ k of (K − j + 1) × p_(j),
    capped at 1.
    """
    K = len(p_unadj)
    order = np.argsort(p_unadj)
    p_sorted = p_unadj[order]
    ranks = np.arange(1, K + 1)
    raw_adj = p_sorted * (K - ranks + 1)   # (K − j + 1) × p_(j)
    raw_adj = np.minimum(raw_adj, 1.0)
    p_holm_sorted = np.maximum.accumulate(raw_adj)
    p_holm = np.empty(K)
    p_holm[order] = p_holm_sorted
    return p_holm


def bh_rejection_via_rank_threshold(p_unadj: np.ndarray, alpha: float) -> np.ndarray:
    """Independent BH path: find largest k* with p_(k*) ≤ (k*/K) × α; reject ranks ≤ k*."""
    K = len(p_unadj)
    order = np.argsort(p_unadj)
    p_sorted = p_unadj[order]
    thresholds = np.arange(1, K + 1) / K * alpha
    passes = p_sorted <= thresholds
    if not passes.any():
        return np.zeros(K, dtype=bool)
    k_star = int(np.where(passes)[0].max())  # 0-indexed
    rejected_sorted = np.zeros(K, dtype=bool)
    rejected_sorted[: k_star + 1] = True
    rejected = np.empty(K, dtype=bool)
    rejected[order] = rejected_sorted
    return rejected


def main() -> int:
    if not EXP9C.exists():
        raise FileNotFoundError(f"exp9c not found: {EXP9C}")

    print(f"Reading exp9c: {EXP9C.relative_to(REPO)}")
    df = pd.read_parquet(EXP9C).copy()
    df = df.sort_values(["outcome", "horizon"]).reset_index(drop=True)
    K = len(df)
    if K != 24:
        print(f"WARNING: expected 24 cells, got {K}")
    print(f"  cells: {K}")

    p_unadj = df["p_unadj"].to_numpy()
    if np.isnan(p_unadj).any() or np.isinf(p_unadj).any():
        raise AssertionError("NaN/inf in p_unadj input — exp9c parquet integrity issue")

    p_bh = bh_adjusted_pvalues(p_unadj)
    p_holm = holm_adjusted_pvalues(p_unadj)

    rejected_unadj_05 = p_unadj <= 0.05
    rejected_unadj_10 = p_unadj <= 0.10
    rejected_holm_05 = p_holm <= 0.05
    rejected_holm_10 = p_holm <= 0.10
    rejected_bh_05 = p_bh <= 0.05
    rejected_bh_10 = p_bh <= 0.10

    # Self-verification: BH via rank-threshold path
    rej_rt_05 = bh_rejection_via_rank_threshold(p_unadj, 0.05)
    rej_rt_10 = bh_rejection_via_rank_threshold(p_unadj, 0.10)
    match_05 = bool(np.array_equal(rejected_bh_05, rej_rt_05))
    match_10 = bool(np.array_equal(rejected_bh_10, rej_rt_10))
    print(f"\n=== Self-verification (BH via two independent paths) ===")
    print(f"  α=0.05 rejection-set match (adj-p vs rank-threshold): {match_05}")
    print(f"  α=0.10 rejection-set match (adj-p vs rank-threshold): {match_10}")
    if not (match_05 and match_10):
        cells = list(zip(df["outcome"], df["horizon"]))
        d05 = [cells[j] for j in range(K) if rejected_bh_05[j] != rej_rt_05[j]]
        d10 = [cells[j] for j in range(K) if rejected_bh_10[j] != rej_rt_10[j]]
        raise AssertionError(
            f"Self-verification FAIL: BH rejection sets disagree.\n"
            f"  α=0.05 disagreements: {d05}\n  α=0.10 disagreements: {d10}"
        )

    # Output
    out = df[["outcome", "horizon", "x_variant", "beta_hat"]].copy()
    out["p_unadj"] = p_unadj
    out["p_holm_adj"] = p_holm
    out["p_bh_adj"] = p_bh
    out["rejected_unadj_05"] = rejected_unadj_05
    out["rejected_unadj_10"] = rejected_unadj_10
    out["rejected_holm_05"] = rejected_holm_05
    out["rejected_holm_10"] = rejected_holm_10
    out["rejected_bh_05"] = rejected_bh_05
    out["rejected_bh_10"] = rejected_bh_10
    out["family_size"] = K

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}")

    print(f"\nFamily size: {K}")
    print(f"  Unadj rejections at α=0.05: {int(rejected_unadj_05.sum())} / {K}")
    print(f"  Holm rejections  at α=0.05: {int(rejected_holm_05.sum())} / {K}")
    print(f"  BH rejections    at α=0.05: {int(rejected_bh_05.sum())} / {K}")
    print(f"  Unadj rejections at α=0.10: {int(rejected_unadj_10.sum())} / {K}")
    print(f"  Holm rejections  at α=0.10: {int(rejected_holm_10.sum())} / {K}")
    print(f"  BH rejections    at α=0.10: {int(rejected_bh_10.sum())} / {K}")

    cells = list(zip(df["outcome"], df["horizon"]))

    print(f"\nCells where BH α=0.05 conclusion differs from unadj:")
    diff_05 = rejected_unadj_05 != rejected_bh_05
    if diff_05.any():
        for j in np.where(diff_05)[0]:
            outc, hh = cells[j]
            print(f"  {outc:18s} h={hh:2d}  unadj={rejected_unadj_05[j]} bh={rejected_bh_05[j]}  "
                  f"p_unadj={p_unadj[j]:.4f} p_bh={p_bh[j]:.4f}")
    else:
        print("  (none — BH preserves all unadj α=0.05 conclusions)")

    print(f"\nCells where BH α=0.10 conclusion differs from unadj:")
    diff_10 = rejected_unadj_10 != rejected_bh_10
    if diff_10.any():
        for j in np.where(diff_10)[0]:
            outc, hh = cells[j]
            print(f"  {outc:18s} h={hh:2d}  unadj={rejected_unadj_10[j]} bh={rejected_bh_10[j]}  "
                  f"p_unadj={p_unadj[j]:.4f} p_bh={p_bh[j]:.4f}")
    else:
        print("  (none — BH preserves all unadj α=0.10 conclusions)")

    # Print full sorted table for reference
    print(f"\n=== Sorted p-values (ascending unadj) ===")
    sub = out.copy()
    sub["abs_beta"] = sub["beta_hat"].abs()
    sub_sorted = sub.sort_values("p_unadj").reset_index(drop=True)
    print(f"{'rank':>4s}  {'cell':30s} {'p_unadj':>8s} {'p_holm':>8s} {'p_bh':>8s} "
          f"{'unadj_05':>8s} {'holm_05':>7s} {'bh_05':>5s} {'bh_10':>5s}")
    for i, r in sub_sorted.iterrows():
        s = f"{r['outcome']:18s} h={int(r['horizon']):2d}"
        print(f"{i+1:4d}  {s:30s} {r['p_unadj']:.4f}   {r['p_holm_adj']:.4f}   "
              f"{r['p_bh_adj']:.4f}   {str(r['rejected_unadj_05']):>8s} "
              f"{str(r['rejected_holm_05']):>7s} {str(r['rejected_bh_05']):>5s} "
              f"{str(r['rejected_bh_10']):>5s}")

    # Lineage sidecar
    inputs = [
        {"source": "upstream_artifact_id:exp9c_romano_wolf_visible_family",
         "sha256": "see results/exploratory/readiness/exp9c_romano_wolf_visible.parquet.lineage.yaml",
         "role": "Parametric two-sided p-values for the K=24 visible family (BH/Holm input)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="exp9d_bh_fdr_visible_family",
        inputs=inputs,
        produced_by="code/07_readiness/exp9d_bh_fdr.py",
        pap_version="exploratory",
        seed=None,  # BH-FDR and Holm are deterministic functions of the input p-values; no RNG.
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
