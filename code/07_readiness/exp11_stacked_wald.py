"""
Experiment 11 — Stacked Wald joint test on six-outcome significance at h=1.

Replaces the indefensible (1/2)^6 = 0.016 independence-based joint-sign
p-value at results.tex:67-68 with a stacked Wald test that accounts for
cross-outcome residual correlation.

Specification (Hormuz event only, h=1, X_PortWatch_tanker):
  1. For each of the six outcomes g ∈ {brent_fred, ovx, vix, move_close,
     stoxx600_close, eurusd}, build design matrix (X_g, y_g) via
     regmat.build_design_matrix on the Hormuz event-window panel.
  2. Compute the common sample within Hormuz by intersecting the six
     per-outcome sample_index arrays. The Family B per-outcome samples
     at h=1 differ by 5 obs (T_min=92, T_max=97) due to outcome-specific
     dropna; the stacked covariance MUST use the common sample for
     E to be well-defined.
  3. Subset (X_g, y_g) to the common sample for each g.
  4. Refit OLS per outcome on the common sample; collect residuals
     ε̂_g (T_common-vector) and slope coefficient β̂_X^(g).
  5. Stack residuals into matrix E of shape T_common × 6.
  6. Σ̂_E = (1/T_common) · E'E   (the 6×6 cross-outcome residual
     covariance).
  7. The OLS slope-coefficient variance approximation under
     "common X" SUR is
        Var(β̂_X-vec)[g, g'] = a_g · a_{g'} · Σ̂_E[g, g']
     where a_g = sqrt of e_1' (X_g'X_g)^(-1) e_1, the OLS scale factor
     for the slope coefficient. Under exactly-common X this collapses
     to a_g = a_{g'} ≡ a, and the formula reduces to a^2 · Σ̂_E.
  8. Wald statistic for H_0: β̂_X-vec = 0:
        W = β̂_X-vec' V^{-1} β̂_X-vec ~ χ²_6 under H_0.

Self-verification checks:
  - Σ̂_E is PSD (eigenvalues ≥ 0, with -1e-8 numerical tolerance).
  - Residual correlation matrix has diagonal exactly 1 (by construction).
  - The 6 per-outcome β̂_X computed on the common sample are bit-equal
    to the per-outcome β̂ computed on each outcome's own full sample,
    within numerical noise; report max |Δ| over the six.

Output: results/exploratory/readiness/exp11_stacked_wald.parquet (1 row)
Schema:
  event="hormuz_2026", horizon=1, n_outcomes=6, T_common,
  beta_x_vec (list of 6 floats), wald_statistic, chisq6_p_value,
  residual_covariance_matrix (list of 36 floats, row-major),
  residual_correlation_matrix (list of 36 floats, row-major).

Run: python3 code/07_readiness/exp11_stacked_wald.py
"""
import json
import sys
from math import erfc, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
import regmat

sys.path.insert(0, str(REPO / "code" / "03_estimate" / "daily_lp_iv"))
from run_event_replications import apply_event_window  # reused for window slicing

sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

OUT = REPO / "results" / "exploratory" / "readiness" / "exp11_stacked_wald.parquet"
HORMUZ_PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"

SEED = 20260501
HORIZON = 1
X_VARIANT = "X_PortWatch_tanker"
EVENT_START = pd.Timestamp("2026-02-28")
PRE_DAYS = 60

OUTCOMES_SPEC = [
    ("brent_fred", "log_diff"),
    ("ovx", "level_diff"),
    ("vix", "level_diff"),
    ("move_close", "level_diff"),
    ("stoxx600_close", "log_diff"),
    ("eurusd", "log_diff"),
]


def build_hormuz_event_panel() -> pd.DataFrame:
    p = pd.read_parquet(HORMUZ_PANEL)
    p["date_utc"] = pd.to_datetime(p["date_utc"])
    return apply_event_window(p, EVENT_START.strftime("%Y-%m-%d"), PRE_DAYS)


def chisq_p_value(stat: float, df: int) -> float:
    """χ² survival function for non-negative integer df via incomplete gamma.

    Uses scipy if available; falls back to mpmath-free approximation.
    For df=6, the closed-form survival is available via the regularized
    upper incomplete gamma Q(df/2, stat/2). We use a series approximation.
    """
    try:
        from scipy.stats import chi2
        return float(chi2.sf(stat, df))
    except ImportError:
        pass
    # Series-based fallback (good for df=6, stat up to ~50):
    # Q(a, x) where a = df/2, x = stat/2.
    # Use the relationship Q(a, x) = Γ(a, x) / Γ(a); a=3 for df=6.
    a = df / 2.0
    x = stat / 2.0
    if a != int(a):
        raise NotImplementedError("series fallback assumes integer half-df")
    # For integer a = n, Q(n, x) = e^{-x} · sum_{k=0..n-1} x^k / k!
    n = int(a)
    s = 0.0
    term = 1.0  # x^0 / 0!
    for k in range(n):
        if k > 0:
            term *= x / k
        s += term
    return float(np.exp(-x) * s)


def main() -> int:
    print(f"Building Hormuz event-window panel (event_start={EVENT_START.date()}, "
          f"pre={PRE_DAYS} trading days) ...")
    panel = build_hormuz_event_panel()
    print(f"  panel rows: {len(panel)}")

    # Build per-outcome design matrices on the FULL panel
    designs: dict[str, dict] = {}
    for outcome, kind in OUTCOMES_SPEC:
        X, y, idx = regmat.build_design_matrix(
            panel, outcome, kind, HORIZON, X_VARIANT, lagged_controls=True
        )
        if X is None:
            raise RuntimeError(f"regmat returned None for {outcome}")
        designs[outcome] = {"X": X, "y": y, "idx": np.asarray(idx)}
        print(f"  {outcome:18s}  X.shape={X.shape}  T={len(y)}  "
              f"idx range [{idx.min()}, {idx.max()}]")

    # Common sample = intersection of per-outcome sample_index sets
    common = set(designs[OUTCOMES_SPEC[0][0]]["idx"].tolist())
    for outcome, _ in OUTCOMES_SPEC[1:]:
        common &= set(designs[outcome]["idx"].tolist())
    common_idx = np.array(sorted(common))
    T_common = len(common_idx)
    print(f"\nT_common (intersection across 6 outcomes): {T_common}")

    # Refit each outcome on the common sample and collect residuals + slopes
    residuals = np.zeros((T_common, 6))
    beta_x_vec = np.zeros(6)
    a_vec = np.zeros(6)         # OLS scale factor for slope: e_1' (X'X)^(-1) e_1
    max_beta_diff = 0.0

    for j, (outcome, _) in enumerate(OUTCOMES_SPEC):
        d = designs[outcome]
        # Map common_idx into d's row indices (where d["idx"][i] == common_idx[k])
        # d["idx"] is the panel index for each row of d["X"], d["y"]
        row_pos = np.searchsorted(d["idx"], common_idx)
        # Sanity check: d["idx"][row_pos] should equal common_idx
        if not np.array_equal(d["idx"][row_pos], common_idx):
            raise RuntimeError(f"common_idx mapping failed for {outcome}")
        X_c = d["X"][row_pos]
        y_c = d["y"][row_pos]

        # Refit on common sample
        XtX_inv = np.linalg.pinv(X_c.T @ X_c)
        coef = XtX_inv @ (X_c.T @ y_c)
        resid_c = y_c - X_c @ coef
        residuals[:, j] = resid_c
        beta_x_vec[j] = float(coef[1])  # slope on X_PortWatch_tanker (col index 1)
        # Slope scale factor: e_1' (X'X)^(-1) e_1
        a_vec[j] = float(XtX_inv[1, 1])

        # Bit-exact check vs full-sample β̂
        XtX_inv_full = np.linalg.pinv(d["X"].T @ d["X"])
        coef_full = XtX_inv_full @ (d["X"].T @ d["y"])
        diff = abs(float(coef_full[1]) - beta_x_vec[j])
        max_beta_diff = max(max_beta_diff, diff)
        print(f"  {outcome:18s}  β_X (common)={beta_x_vec[j]:+.4f}  "
              f"β_X (full)={coef_full[1]:+.4f}  |Δ|={diff:.2e}")

    print(f"\nMax |β_X(common) - β_X(full)| across 6 outcomes: {max_beta_diff:.2e}")

    # Cross-outcome residual covariance matrix Σ̂_E
    Sigma_E = (residuals.T @ residuals) / T_common
    print(f"\nΣ̂_E (6×6, units²):")
    np.set_printoptions(precision=4, suppress=True)
    print(Sigma_E)

    # Self-verification: PSD check
    eigvals = np.linalg.eigvalsh(Sigma_E)
    min_eig = float(eigvals.min())
    print(f"\nΣ̂_E eigenvalues: min = {min_eig:.4e}, max = {eigvals.max():.4e}")
    if min_eig < -1e-8:
        raise AssertionError(f"Σ̂_E not PSD: min eigenvalue {min_eig:.4e} < -1e-8")
    print("PSD check: PASS")

    # Correlation matrix
    sd = np.sqrt(np.diag(Sigma_E))
    Corr_E = Sigma_E / np.outer(sd, sd)
    diag_dev = float(np.max(np.abs(np.diag(Corr_E) - 1.0)))
    print(f"\nCorr_E diagonal deviation from 1.0: {diag_dev:.2e}")
    if diag_dev > 1e-10:
        raise AssertionError(f"Corr_E diagonal not 1: deviation {diag_dev:.2e}")
    print("Correlation diagonal check: PASS")
    print(f"\nCorr_E (6×6):")
    print(Corr_E)

    # Var(β̂_X-vec)[g, g'] = a_g · a_{g'} · Σ̂_E[g, g']
    # Under common-X (X is the same across the six designs since the slope
    # column and the lag construction share X_PortWatch_tanker), a_g ≈ a_{g'};
    # we use the per-outcome a_g for honesty since the controls differ.
    A = np.outer(np.sqrt(a_vec), np.sqrt(a_vec))
    Var_beta = A * Sigma_E

    print(f"\na_g vector (slope scale factor (X_g'X_g)^(-1)_{{X,X}}):")
    print(a_vec)
    print(f"\nVar(β̂_X-vec) (6×6):")
    print(Var_beta)

    # Wald statistic: W = β' V^{-1} β
    try:
        V_inv = np.linalg.inv(Var_beta)
    except np.linalg.LinAlgError:
        V_inv = np.linalg.pinv(Var_beta)
    W = float(beta_x_vec @ V_inv @ beta_x_vec)
    p_chisq6 = chisq_p_value(W, 6)
    print(f"\nβ̂_X-vec: {beta_x_vec}")
    print(f"Stacked Wald statistic W = {W:.4f}")
    print(f"χ²_6 p-value = {p_chisq6:.6f}")
    print(f"(For comparison, the old (1/2)^6 = {0.5**6:.6f})")

    # Write parquet
    out_row = {
        "event": "hormuz_2026",
        "horizon": HORIZON,
        "n_outcomes": 6,
        "T_common": T_common,
        "beta_x_vec_json": json.dumps([float(b) for b in beta_x_vec]),
        "wald_statistic": float(W),
        "chisq6_p_value": float(p_chisq6),
        "residual_covariance_matrix_json": json.dumps(Sigma_E.tolist()),
        "residual_correlation_matrix_json": json.dumps(Corr_E.tolist()),
        "outcomes_order_json": json.dumps([o for o, _ in OUTCOMES_SPEC]),
        "a_vec_json": json.dumps([float(a) for a in a_vec]),
    }
    out = pd.DataFrame([out_row])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}: 1 row")

    # Lineage
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="exp11_stacked_wald_joint_sign",
        inputs=[
            {"source": "this_repo_dataset_id:daily_lp_iv_panel",
             "sha256": "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml",
             "role": "Hormuz event-window panel (regmat input)"},
            {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
             "sha256": "see results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet.lineage.yaml",
             "role": "Cross-reference for per-outcome full-sample β̂ at h=1"},
        ],
        produced_by="code/07_readiness/exp11_stacked_wald.py",
        pap_version="exploratory",
        seed=None,  # Deterministic test; no RNG.
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
