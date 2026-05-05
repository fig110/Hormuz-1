"""
Scratch MIDAS implementation following Ghysels-Santa-Clara-Valkanov 2004,
"The MIDAS Touch: Mixed Data Sampling Regression Models," CIRANO WP 2004s-20.

Per Amendment 2 §2.3 Decision 4 (2026-05-05): the daily HICP inflation
imputation uses pure-Python MIDAS. midas-pro is not available on PyPI
(verified Session 4-resume); this module is the explicit fallback path.

Three weighting schemes are implemented:

  1. Beta polynomial (Ghysels-Santa-Clara-Valkanov 2004 eq. 4.5):
        W(k; θ1, θ2) ∝ x^(θ1-1) * (1-x)^(θ2-1),  x = (k-1)/(K-1)
     Two parameters.

  2. Almon polynomial (degree-d, untruncated):
        W(k; θ) = Σ_{j=0..d} θ_j * k^j  followed by L1 normalisation
     d+1 parameters (default d=2).

  3. Unrestricted lag (no shrinkage):
        W(k) = w_k for k=1..K, free coefficients
     K parameters.

Estimation uses scipy.optimize.minimize (Powell for unconstrained beta;
linear least-squares for Almon / unrestricted given fixed weights).

This module does not perform pre-event-vs-post-event leakage checks; the
caller (fit_midas.py) is responsible for splitting the sample.

SEED = 20260501 unless overridden by caller.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from scipy.optimize import minimize

SEED = 20260501


# ───────────────────────────── weight functions ──────────────────────────────


def beta_weights(K: int, theta1: float, theta2: float) -> np.ndarray:
    """Beta-polynomial weights normalised to sum=1.

    K : number of lags
    theta1, theta2 : shape parameters; theta1=theta2=1 → uniform; theta1>1,
                    theta2>1 → hump-shaped; theta1=1, theta2>1 → monotone decay.
    """
    if K <= 1:
        return np.ones(max(K, 1))
    x = np.linspace(1e-6, 1 - 1e-6, K)
    w = x ** (theta1 - 1) * (1 - x) ** (theta2 - 1)
    return w / w.sum()


def almon_weights(K: int, theta: np.ndarray) -> np.ndarray:
    """Almon polynomial weights, length-K, normalised to sum=1.

    theta has length d+1, polynomial degree d.
    """
    K = int(K)
    k = np.arange(1, K + 1, dtype=float)
    powers = np.vstack([k ** j for j in range(len(theta))])  # (d+1, K)
    raw = theta @ powers
    raw = raw - raw.min() + 1e-9  # ensure positive before normalising
    return raw / raw.sum()


def unrestricted_weights(weights: np.ndarray) -> np.ndarray:
    """Pass through; just normalise to sum=1 if positive, else return as-is."""
    s = weights.sum()
    if s > 0:
        return weights / s
    return weights


# ───────────────────────────── design matrices ──────────────────────────────


def build_lag_matrix(y: np.ndarray, K: int) -> np.ndarray:
    """Build matrix of K lags of y; rows align with y[K:]; columns are lag 1..K."""
    n = len(y)
    if n <= K:
        raise ValueError(f"need n>K, got n={n}, K={K}")
    X = np.column_stack([y[K - k - 1:n - k - 1] for k in range(K)])
    # X[:, 0] is lag 1, X[:, K-1] is lag K
    return X


# ───────────────────────────── fit / predict ──────────────────────────────


@dataclass
class MidasFit:
    spec: Literal["beta", "almon", "unrestricted"]
    K: int
    weights: np.ndarray  # length-K, sums to 1 (when valid)
    beta_lag: float  # coefficient on (W·y_lag-mat·1)
    intercept: float
    gamma: np.ndarray  # daily covariate coefficients (length M)
    theta: np.ndarray  # weighting-function parameters (or empty for unrestricted)
    train_r2: float
    seed: int


def _objective(theta: np.ndarray, spec: str, K: int,
               y: np.ndarray, X_lags: np.ndarray, Z: np.ndarray) -> float:
    if spec == "beta":
        if theta[0] <= 0 or theta[1] <= 0:
            return 1e10
        w = beta_weights(K, theta[0], theta[1])
    elif spec == "almon":
        w = almon_weights(K, theta)
    else:
        raise ValueError(spec)
    weighted_lag = X_lags @ w  # (T,)
    # OLS for [intercept, beta_lag, gamma] given weighted_lag and Z
    design = np.column_stack([np.ones(len(y)), weighted_lag, Z])
    try:
        coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    except np.linalg.LinAlgError:
        return 1e10
    resid = y - design @ coef
    return float((resid * resid).sum())


def fit_midas(
    y: np.ndarray,
    X_lags: np.ndarray,
    Z: np.ndarray,
    spec: Literal["beta", "almon", "unrestricted"] = "beta",
    K: int | None = None,
    almon_degree: int = 2,
    seed: int = SEED,
) -> MidasFit:
    """Fit a MIDAS regression.

    y       : (T,) endogenous (e.g., monthly HICP YoY)
    X_lags  : (T, K) matrix of lagged y values, columns = lag 1, 2, ..., K
    Z       : (T, M) daily / contemporaneous covariates (averaged to anchor freq)
    spec    : weighting scheme
    K       : inferred from X_lags.shape[1] if None
    """
    if K is None:
        K = X_lags.shape[1]
    rng = np.random.default_rng(seed)

    if spec == "beta":
        theta0 = np.array([2.0, 4.0])
        result = minimize(
            _objective, theta0, args=("beta", K, y, X_lags, Z),
            method="Powell", options={"xtol": 1e-7, "ftol": 1e-9, "maxiter": 5000},
        )
        theta = result.x
        weights = beta_weights(K, theta[0], theta[1])
    elif spec == "almon":
        theta0 = rng.normal(0, 0.1, size=almon_degree + 1)
        theta0[0] = 1.0
        result = minimize(
            _objective, theta0, args=("almon", K, y, X_lags, Z),
            method="Powell", options={"xtol": 1e-7, "ftol": 1e-9, "maxiter": 5000},
        )
        theta = result.x
        weights = almon_weights(K, theta)
    elif spec == "unrestricted":
        # Solve as plain OLS on [1, X_lags(K cols), Z]; weights are the lag coefs / sum
        design = np.column_stack([np.ones(len(y)), X_lags, Z])
        coef, *_ = np.linalg.lstsq(design, y, rcond=None)
        intercept = float(coef[0])
        lag_coefs = coef[1:1 + K]
        gamma = coef[1 + K:]
        s = lag_coefs.sum()
        if abs(s) < 1e-12:
            weights = np.ones(K) / K
            beta_lag = 0.0
        else:
            weights = lag_coefs / s  # signed weights (sum=1 if all positive)
            beta_lag = float(s)
        pred = design @ coef
        ss_res = float(((y - pred) ** 2).sum())
        ss_tot = float(((y - y.mean()) ** 2).sum())
        r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
        return MidasFit(
            spec="unrestricted", K=K, weights=weights, beta_lag=beta_lag,
            intercept=intercept, gamma=gamma, theta=np.empty(0),
            train_r2=r2, seed=seed,
        )
    else:
        raise ValueError(f"unknown spec {spec}")

    # Recover coefficients given fitted weights
    weighted_lag = X_lags @ weights
    design = np.column_stack([np.ones(len(y)), weighted_lag, Z])
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    intercept = float(coef[0])
    beta_lag = float(coef[1])
    gamma = coef[2:]
    pred = design @ coef
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return MidasFit(
        spec=spec, K=K, weights=weights, beta_lag=beta_lag,
        intercept=intercept, gamma=gamma, theta=theta,
        train_r2=r2, seed=seed,
    )


def predict_midas(fit: MidasFit, X_lags: np.ndarray, Z: np.ndarray) -> np.ndarray:
    """Return fitted predictions on a new sample matching the fit's K, M."""
    weighted_lag = X_lags @ fit.weights
    design = np.column_stack([np.ones(X_lags.shape[0]), weighted_lag, Z])
    coef = np.concatenate([[fit.intercept, fit.beta_lag], fit.gamma])
    return design @ coef


def predict_midas_daily(
    fit: MidasFit,
    monthly_y: np.ndarray,           # length-T monthly anchors, in chronological order
    daily_Z: np.ndarray,             # (D, M) daily covariates aligned to dates
    daily_to_month: np.ndarray,      # (D,) integer index pointing into monthly_y for each day
) -> np.ndarray:
    """Daily-frequency prediction using the fitted monthly model.

    For each day d, look up the monthly anchor index daily_to_month[d], take K
    lagged monthly values back from there, compute the weighted-lag scalar, and
    add daily covariates (already in anchor units, e.g. log changes).
    """
    K = fit.K
    D = daily_Z.shape[0]
    out = np.full(D, np.nan)
    for d in range(D):
        anchor_idx = daily_to_month[d]
        if anchor_idx < K:
            continue  # not enough monthly history
        lag_window = monthly_y[anchor_idx - K:anchor_idx][::-1]  # lag 1, 2, ..., K
        weighted_lag = float(fit.weights @ lag_window)
        z_d = daily_Z[d]
        out[d] = fit.intercept + fit.beta_lag * weighted_lag + float(fit.gamma @ z_d)
    return out
