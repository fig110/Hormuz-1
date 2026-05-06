"""
Shared LP estimation utilities for readiness experiments 1–7.
Mirrors the Family B spec from code/03_estimate/daily_lp_iv/estimate_lp_iv.py
but is self-contained so each experiment script has no circular imports.
"""
import numpy as np
import pandas as pd

OUTCOMES = [
    ("brent_fred",     "log_diff"),
    ("ovx",            "level_diff"),
    ("vix",            "level_diff"),
    ("move_close",     "level_diff"),
    ("stoxx600_close", "log_diff"),
    ("eurusd",         "log_diff"),
]
RISK_CONTROLS = ["ovx", "vix", "move_close"]
LAG_Y = 4
LAG_X = 2
Z95 = 1.96


def transform_outcome(s: pd.Series, kind: str) -> pd.Series:
    if kind == "log_diff":
        return 100.0 * np.log(s).diff()
    return s.diff()


def hac_se(X: np.ndarray, resid: np.ndarray, bw: int) -> np.ndarray:
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    S = np.zeros((k, k))
    for lag in range(bw):
        w = 1.0 - lag / (bw + 1)
        Xe = X * resid[:, None]
        S += w * (Xe[lag:].T @ Xe[:n - lag] + (Xe[:n - lag].T @ Xe[lag:]) * (lag > 0))
    cov = XtX_inv @ S @ XtX_inv
    return np.sqrt(np.maximum(np.diag(cov), 0.0))


def fit_lp(panel: pd.DataFrame, y_name: str, y_kind: str,
           horizon: int, x_variant: str,
           lagged_controls: bool = True,
           bw_override: int = None,
           min_obs: int = 30) -> dict:
    """Run one LP regression. Returns dict with beta_hat, hac_se, ok, etc."""
    df = panel.copy()
    df = df.dropna(subset=[y_name]).reset_index(drop=True)
    fill_cols = [x_variant] + RISK_CONTROLS
    df[fill_cols] = df[fill_cols].ffill().bfill()

    df["y_t"] = transform_outcome(df[y_name], y_kind)
    risk_controls = [c for c in RISK_CONTROLS if c != y_name]
    feature_cols = [x_variant]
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
            df[col] = transform_outcome(df[rc], "level_diff")
        feature_cols.append(col)

    df["y_h"] = df["y_t"].shift(-horizon)
    df = df[["date_utc", "y_h"] + feature_cols].dropna()

    if len(df) < min_obs:
        return {"outcome": y_name, "horizon": horizon, "x_variant": x_variant,
                "ok": False, "reason": "insufficient data", "n_obs": len(df)}

    X = np.column_stack([np.ones(len(df))] + [df[c].values for c in feature_cols])
    y = df["y_h"].values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    bw = bw_override if bw_override is not None else (horizon + 1)
    se_arr = hac_se(X, resid, bw=max(bw, 1))
    beta = float(coef[1])
    se = float(se_arr[1])
    t = beta / se if se > 0 else float("nan")
    return {
        "outcome": y_name, "horizon": horizon, "x_variant": x_variant,
        "beta_hat": beta, "hac_se": se, "t_stat": t,
        "ci95_lo": beta - Z95 * se, "ci95_hi": beta + Z95 * se,
        "r_squared": 1.0 - float((resid**2).sum()) / max(float(((y - y.mean())**2).sum()), 1e-12),
        "n_obs": len(df), "ok": True,
        "sample_start": str(df["date_utc"].min().date()),
        "sample_end": str(df["date_utc"].max().date()),
    }
