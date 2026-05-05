"""
Daily LP-IV estimation — Hormuz event.

Spec per code/03_estimate/daily_lp_iv/MODEL.md (PAP §3 + Amendments 1-7).
Controls included per MODEL.md §5: lagged y (1-4), lagged X (1-2), and
risk-premium controls (OVX, VIX, MOVE) for non-volatility outcomes.

Note on "LP-IV": per Amendment 3 §3.4, the JWC binary multiplier was
dropped from the instrument and Z_t = X_t directly. The "LP-IV"
specification therefore collapses to LP-OLS (single regressor X_t plus
controls). The first-stage F-statistic of 2SLS does not apply; we report
the squared t-statistic on X_t as an OLS strength heuristic. Anderson-
Rubin robust CIs are conceptually a 2SLS diagnostic and are not invoked
under Z=X — documented as 0 invocations in the AR-CI fallback count.

Input:  data/processed/daily_lp_iv_panel.parquet
Output: results/exploratory/daily_lp_iv/hormuz_2026/lp_iv_estimates.parquet

Run: python3 code/03_estimate/daily_lp_iv/estimate_lp_iv.py --run
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT_DIR = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_2026"
OUT_PARQUET = OUT_DIR / "lp_iv_estimates.parquet"

OUTCOMES = [
    ("brent_fred", "log_diff", "Brent crude USD/bbl"),
    ("ovx", "level_diff", "CBOE OVX (already %-units)"),
    ("vix", "level_diff", "CBOE VIX (already %-units)"),
    ("move_close", "level_diff", "MOVE Treasury Volatility"),
    ("stoxx600_close", "log_diff", "STOXX 600 broad equity index"),
    ("eurusd", "log_diff", "EUR/USD reference rate"),
]
HORIZONS = [0, 1, 2, 5, 10]
X_VARIANTS = ["X_PortWatch_tanker", "X_PortWatch_total"]
PRE_EVENT_START = pd.Timestamp("2024-01-01")
LAG_Y = 4
LAG_X = 2
RISK_CONTROLS_BASE = ["ovx", "vix", "move_close"]
MOP_F_THRESHOLD = 23.109  # blueprint §4.3 / PAP §3.8 (τ=10%)


def transform_outcome(s: pd.Series, kind: str) -> pd.Series:
    if kind == "log_diff":
        return 100.0 * np.log(s).diff()
    if kind == "level_diff":
        return s.diff()
    raise ValueError(kind)


def hac_se(X: np.ndarray, resid: np.ndarray, bw: int) -> np.ndarray:
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    weighted = X * resid[:, None]
    S = weighted.T @ weighted
    for lag in range(1, bw + 1):
        weight = 1.0 - lag / (bw + 1)
        Z_l = weighted[lag:]
        Z_0 = weighted[:-lag]
        Gamma = Z_l.T @ Z_0
        S = S + weight * (Gamma + Gamma.T)
    cov = XtX_inv @ S @ XtX_inv
    return np.sqrt(np.maximum(np.diag(cov), 0.0)), cov


def fit_lp(panel: pd.DataFrame, y_name: str, y_kind: str,
            horizon: int, x_variant: str) -> dict:
    df = panel.copy()
    # Anchor to outcome's trading-day calendar — drop calendar days where
    # the outcome itself is NaN (weekends, holidays, FRED publication lag).
    df = df.dropna(subset=[y_name]).reset_index(drop=True)
    # Forward-fill X_t (which is daily-everywhere from PortWatch) and risk
    # controls so they align to the outcome's calendar without dropping rows.
    fill_cols = [x_variant] + RISK_CONTROLS_BASE
    df[fill_cols] = df[fill_cols].ffill().bfill()

    df["y_t"] = transform_outcome(df[y_name], y_kind)
    risk_controls = [c for c in RISK_CONTROLS_BASE if c != y_name]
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
        df[f"{rc}_t"] = transform_outcome(df[rc], "level_diff")
        feature_cols.append(f"{rc}_t")
    df["y_h"] = df["y_t"].shift(-horizon)
    keep_cols = ["date_utc", "y_h"] + feature_cols
    df = df[keep_cols].dropna()
    if len(df) < 60:
        return {"outcome": y_name, "horizon": horizon, "x_variant": x_variant,
                "ok": False, "reason": "insufficient data", "n_obs": len(df)}
    X = np.column_stack([np.ones(len(df))] + [df[c].values for c in feature_cols])
    y = df["y_h"].values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    se_arr, cov = hac_se(X, resid, bw=horizon + 1)
    # X coefficient is at index 1 (intercept at 0)
    beta_hat = float(coef[1])
    se_beta = float(se_arr[1])
    t_stat = beta_hat / se_beta if se_beta > 0 else float("nan")
    f_equiv = t_stat ** 2 if not np.isnan(t_stat) else float("nan")
    ss_res = float((resid ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    z95 = 1.96
    return {
        "outcome": y_name, "horizon": horizon, "x_variant": x_variant,
        "beta_hat": beta_hat, "hac_se": se_beta,
        "t_stat": float(t_stat), "f_equiv": float(f_equiv),
        "ci95_lo": beta_hat - z95 * se_beta,
        "ci95_hi": beta_hat + z95 * se_beta,
        "r_squared": r2, "n_obs": len(df),
        "n_features": len(feature_cols),
        "weak_instrument": bool(f_equiv < MOP_F_THRESHOLD) if not np.isnan(f_equiv) else True,
        "ar_ci_invoked": False,
        "sample_start": str(df["date_utc"].min().date()),
        "sample_end": str(df["date_utc"].max().date()),
        "ok": True,
    }


def main():
    if "--run" not in sys.argv:
        print("Skeleton mode — pass --run to execute estimation.")
        return 0

    if not PANEL.exists():
        print(f"ERROR: panel {PANEL.relative_to(REPO)} not found")
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])
    panel = panel[panel["date_utc"] >= PRE_EVENT_START].sort_values("date_utc").reset_index(drop=True)

    rows = []
    for x_var in X_VARIANTS:
        for outcome, kind, _ in OUTCOMES:
            for h in HORIZONS:
                rows.append(fit_lp(panel, outcome, kind, h, x_var))
    out = pd.DataFrame(rows)
    out.to_parquet(OUT_PARQUET, index=False)
    print(f"Wrote {OUT_PARQUET.relative_to(REPO)}: {len(out)} regressions")

    # Headline diagnostic
    headline = out[(out["x_variant"] == "X_PortWatch_tanker") & out["ok"]]
    print()
    print("=== HEADLINE LP-IV (X_PortWatch_tanker) ===")
    for outcome in [o[0] for o in OUTCOMES]:
        sub = headline[headline["outcome"] == outcome]
        for h in [0, 5, 10]:
            r = sub[sub["horizon"] == h]
            if len(r) == 0:
                continue
            r = r.iloc[0]
            print(f"  {outcome:18s}  h={h:2d}  β={r['beta_hat']:+.4f}  "
                  f"95% CI [{r['ci95_lo']:+.4f}, {r['ci95_hi']:+.4f}]  "
                  f"F-eq={r['f_equiv']:.2f}")

    # Aggregate F-stat & weak-instrument count
    print()
    weak = headline[headline["weak_instrument"]]
    print(f"Weak-instrument horizons (F-eq < {MOP_F_THRESHOLD}): {len(weak)} of {len(headline)}")
    print(f"AR-CI invocations: {int(headline['ar_ci_invoked'].sum())} (0 expected — Z=X simplification per Amendment 3)")

    # Lineage
    inputs = [
        {"source": "upstream_artifact_id:daily_lp_iv_panel",
         "sha256": "see_lineage_sidecar_at_data_processed",
         "role": "Daily LP-IV panel (X_t + 6 outcomes)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="daily_lp_iv_estimates_hormuz",
        inputs=inputs,
        produced_by="code/03_estimate/daily_lp_iv/estimate_lp_iv.py",
        pap_version="exploratory",
        seed=20260501,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
