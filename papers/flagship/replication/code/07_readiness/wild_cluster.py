"""
Pure-numpy wild-cluster bootstrap primitives — extracted as a sibling of
exp10_pooled_cross_event.py so other scripts can import the bootstrap
without triggering the heavy panel-construction side effects of that
module.

Bit-identical to the exp10 implementation (Webb 2014; CGM 2008
framework): `cluster_robust_se()` is CR1 cluster-robust covariance,
`wild_cluster_bootstrap()` is the unrestricted Webb 6-point wild
bootstrap with bootstrap-t p-value and percentile β CI.

Provenance: extracted from code/07_readiness/exp10_pooled_cross_event.py
(verbatim) on 2026-06-01 for use by the flagship cross-sectional Phase 3
estimation (code/08_cross_commodity/estimate_real.py). exp10 is
untouched; this is an additive sibling per CLAUDE.md §15.2 (shared
scope, extend additively).

For very small J (e.g. cross-sectional panel with J ≈ 9 commodities),
the Webb 6-point wild bootstrap is the standard small-sample inference
choice in the post-2008 literature (CGM 2008; Webb 2014). With J=9 and
1 observation per cluster, the cluster-robust SE collapses to HC0, and
the bootstrap rerandomises the sign of each observation's residual via
Webb weights — exactly what the small-J inference needs.
"""
from __future__ import annotations

import numpy as np

WEBB_WEIGHTS = np.array([
    -np.sqrt(1.5), -1.0, -np.sqrt(0.5),
    np.sqrt(0.5), 1.0, np.sqrt(1.5),
])


def cluster_robust_se(X: np.ndarray, resid: np.ndarray,
                      clusters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """CR1 cluster-robust covariance matrix and SE vector.

    Returns (se_vec, cov_matrix).
    """
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    unique_clusters = np.unique(clusters)
    G = len(unique_clusters)
    S = np.zeros((k, k))
    for c in unique_clusters:
        mask = (clusters == c)
        Xc = X[mask]
        ec = resid[mask]
        u = Xc.T @ ec
        S += np.outer(u, u)
    if G > 1 and n > k:
        adj = (G / (G - 1.0)) * ((n - 1.0) / (n - k))
    else:
        adj = 1.0
    cov = adj * XtX_inv @ S @ XtX_inv
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    return se, cov


def wild_cluster_bootstrap(X: np.ndarray, y: np.ndarray, beta_hat: np.ndarray,
                           resid_obs: np.ndarray, clusters: np.ndarray,
                           x_col_idx: int, n_boot: int,
                           rng: np.random.Generator) -> dict:
    """CGM unrestricted wild cluster bootstrap with Webb 6-point weights.

    Returns dict with keys: se_wild, t_wild, p_wild, ci_lo_wild,
    ci_hi_wild, se_cluster_obs.
    """
    unique_clusters = list(np.unique(clusters))
    G = len(unique_clusters)
    n, k = X.shape

    se_obs_full, _ = cluster_robust_se(X, resid_obs, clusters)
    se_obs = float(se_obs_full[x_col_idx])
    beta_obs = float(beta_hat[x_col_idx])
    t_obs = beta_obs / se_obs if se_obs > 0 else float("nan")

    beta_b_arr = np.empty(n_boot)
    t_b_arr = np.empty(n_boot)
    XtX_inv = np.linalg.pinv(X.T @ X)

    for b in range(n_boot):
        weights = rng.choice(WEBB_WEIGHTS, size=G, replace=True)
        eps_b = np.empty(n)
        for c_idx, c in enumerate(unique_clusters):
            eps_b[clusters == c] = resid_obs[clusters == c] * weights[c_idx]
        y_b = X @ beta_hat + eps_b
        coef_b = XtX_inv @ (X.T @ y_b)
        resid_b = y_b - X @ coef_b
        se_b_full, _ = cluster_robust_se(X, resid_b, clusters)
        se_b = float(se_b_full[x_col_idx])
        beta_b = float(coef_b[x_col_idx])
        t_b = (beta_b - beta_obs) / se_b if se_b > 0 else 0.0
        beta_b_arr[b] = beta_b
        t_b_arr[b] = t_b

    se_wild = float(np.std(beta_b_arr, ddof=1))
    p_wild = float(np.mean(np.abs(t_b_arr) >= abs(t_obs)))
    ci_lo_wild = float(np.percentile(beta_b_arr, 2.5))
    ci_hi_wild = float(np.percentile(beta_b_arr, 97.5))

    return {
        "se_wild": se_wild,
        "t_wild": t_obs,
        "p_wild": p_wild,
        "ci_lo_wild": ci_lo_wild,
        "ci_hi_wild": ci_hi_wild,
        "se_cluster_obs": se_obs,
        "n_boot": n_boot,
        "G": G,
    }
