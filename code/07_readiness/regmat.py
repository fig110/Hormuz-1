"""
Regression-matrix builder for LP-IV bootstrap.

This module duplicates the matrix-construction portion of
`code/07_readiness/shared.py::fit_lp` so that downstream bootstrap scripts
can resample blocks of post-construction (X, y) rows without re-running
the per-replicate pandas-based feature construction.

Why duplicate? The fit_lp function in shared.py mixes feature construction
with OLS+HAC fitting in a single call. Resampling raw panel rows and
calling fit_lp re-derives lags from the resampled time series — which
introduces lag-mixing across block boundaries, biasing β̂_b. The
regression-matrix bootstrap (build features once on the original panel,
then resample post-construction rows in blocks) is the standard LP-IV
implementation (Stata's lpirf, Plagborg-Møller & Wolf 2021's applied
code) and avoids the lag-mixing issue. The price of leaving shared.py
untouched is duplicated lag logic here.

Cross-check guarantee: `build_design_matrix` returns (X, y, sample_index)
where np.linalg.lstsq(X, y)[0][1] (the coefficient on the X_t column,
which is the second column after the intercept) equals shared.py::fit_lp's
β̂_obs to numerical precision. Bootstrap callers must verify this
assertion before trusting the resampling results.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Project conventions — must mirror code/07_readiness/shared.py
RISK_CONTROLS = ["ovx", "vix", "move_close"]
LAG_Y = 4
LAG_X = 2


def _transform_outcome(s: pd.Series, kind: str) -> pd.Series:
    if kind == "log_diff":
        return 100.0 * np.log(s).diff()
    return s.diff()


def build_design_matrix(panel: pd.DataFrame, y_name: str, y_kind: str,
                        horizon: int, x_variant: str,
                        lagged_controls: bool = True,
                        min_obs: int = 30):
    """Build the post-construction (X, y) matrix for the Family B LP spec.

    Mirrors shared.py::fit_lp's feature construction step exactly:
      - ffill/bfill on x_variant + risk controls
      - 100·Δlog or Δ-level transform of y_name
      - 4 own-y lags + 2 own-x lags
      - lagged-level (Family B) or contemporaneous-Δ (Family A) risk controls
      - shift y by `horizon` to produce the LP outcome
      - dropna across all columns

    Returns
    -------
    X : np.ndarray, shape (T_eff, k+1)  — intercept + 1 X column + lags + controls
    y : np.ndarray, shape (T_eff,)      — horizon-shifted outcome
    sample_index : np.ndarray, shape (T_eff,) — original row positions retained
        after dropna; aligned with the pandas index of the underlying panel.

    The X column with index 1 corresponds to `x_variant`; downstream callers
    extract β̂_X via lstsq(X, y)[0][1].

    If the cleaned sample has fewer than `min_obs` rows, returns
    (None, None, None) — the caller should treat this as "cell unavailable."
    """
    df = panel.copy()
    df = df.dropna(subset=[y_name]).reset_index(drop=True)

    fill_cols = [x_variant] + RISK_CONTROLS
    df[fill_cols] = df[fill_cols].ffill().bfill()

    df["y_t"] = _transform_outcome(df[y_name], y_kind)
    risk_controls = [c for c in RISK_CONTROLS if c != y_name]

    feature_cols: list[str] = [x_variant]
    for lag in range(1, LAG_Y + 1):
        col = f"y_lag_{lag}"
        df[col] = df["y_t"].shift(lag)
        feature_cols.append(col)
    for lag in range(1, LAG_X + 1):
        col = f"x_lag_{lag}"
        df[col] = df[x_variant].shift(lag)
        feature_cols.append(col)
    for rc in risk_controls:
        if lagged_controls:
            col = f"{rc}_lag1"
            df[col] = df[rc].shift(1)
        else:
            col = f"{rc}_t"
            df[col] = _transform_outcome(df[rc], "level_diff")
        feature_cols.append(col)

    df["y_h"] = df["y_t"].shift(-horizon)
    keep = ["y_h"] + feature_cols
    sub = df[keep].dropna()

    if len(sub) < min_obs:
        return None, None, None

    X = np.column_stack([np.ones(len(sub))] + [sub[c].values for c in feature_cols])
    y = sub["y_h"].values
    sample_index = np.asarray(sub.index)
    return X, y, sample_index


def hac_sandwich(X: np.ndarray, resid: np.ndarray, bw: int) -> np.ndarray:
    """Newey-West HAC sandwich variance, Bartlett kernel.

    Mirrors shared.py::hac_se but returns just the SE vector. Local copy so
    bootstrap scripts have no import dependency on the production fitter.
    """
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    Xe = X * resid[:, None]
    S = Xe.T @ Xe
    for lag in range(1, bw + 1):
        w = 1.0 - lag / (bw + 1)
        Z_l = Xe[lag:]
        Z_0 = Xe[:n - lag]
        Gamma = Z_l.T @ Z_0
        S = S + w * (Gamma + Gamma.T)
    cov = XtX_inv @ S @ XtX_inv
    return np.sqrt(np.maximum(np.diag(cov), 0.0))
