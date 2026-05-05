"""
Daily LP-IV estimation — Hormuz event.

SKELETON (Session 4.11 Stage 2 S10): this script prints "ready to run"
and lists the input set it would consume. Estimation logic lives in
the body but is gated behind a CLI flag to prevent accidental runs
during scaffolding.

Input:  data/processed/daily_lp_iv_panel.parquet
Output: results/exploratory/daily_lp_iv/hormuz_2026/lp_iv_estimates.parquet
        with columns: outcome, horizon, beta_hat, hac_se,
                      ci95_lo, ci95_hi, r_squared, n_obs, sample_start,
                      sample_end, x_variant

Per Amendment 1 / Amendment 5 / Amendment 7. SEED = 20260501.

Run (skeleton — print readiness):
    python3 code/03_estimate/daily_lp_iv/estimate_lp_iv.py
Run (estimation — Session 6):
    python3 code/03_estimate/daily_lp_iv/estimate_lp_iv.py --run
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


def transform_outcome(s: pd.Series, kind: str) -> pd.Series:
    if kind == "log_diff":
        return 100.0 * np.log(s).diff()
    elif kind == "level_diff":
        return s.diff()
    raise ValueError(kind)


def hac_se(X: np.ndarray, resid: np.ndarray, bw: int) -> np.ndarray:
    """Newey-West HAC standard errors with bandwidth bw."""
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    # S0 (white noise) + cross-lag terms (Bartlett kernel)
    S = (X * resid[:, None]).T @ (X * resid[:, None])
    for lag in range(1, bw + 1):
        weight = 1.0 - lag / (bw + 1)
        Z_l = X[lag:] * resid[lag:, None]
        Z_0 = X[:-lag] * resid[:-lag, None]
        Gamma = Z_l.T @ Z_0
        S = S + weight * (Gamma + Gamma.T)
    cov = XtX_inv @ S @ XtX_inv
    return np.sqrt(np.maximum(np.diag(cov), 0.0))


def fit_lp_iv(panel: pd.DataFrame, y_name: str, y_kind: str,
               horizon: int, x_variant: str) -> dict:
    df = panel.copy()
    df["y_t"] = transform_outcome(df[y_name], y_kind)
    # Lead y by horizon
    df["y_h"] = df["y_t"].shift(-horizon)
    # Build design: intercept + X_t
    df = df[["date_utc", "y_h", x_variant]].dropna()
    if len(df) < 50:
        return {"outcome": y_name, "horizon": horizon, "x_variant": x_variant,
                "ok": False, "reason": "insufficient data"}
    X = np.column_stack([np.ones(len(df)), df[x_variant].values])
    y = df["y_h"].values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    se = hac_se(X, resid, bw=horizon + 1)
    beta_hat = float(coef[1])
    se_beta = float(se[1])
    ss_res = float((resid ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    z95 = 1.96
    return {
        "outcome": y_name, "horizon": horizon, "x_variant": x_variant,
        "beta_hat": beta_hat, "hac_se": se_beta,
        "ci95_lo": beta_hat - z95 * se_beta,
        "ci95_hi": beta_hat + z95 * se_beta,
        "r_squared": r2, "n_obs": len(df),
        "sample_start": str(df["date_utc"].min().date()),
        "sample_end": str(df["date_utc"].max().date()),
        "ok": True,
    }


def main():
    if "--run" not in sys.argv:
        # Skeleton mode: print readiness and exit
        print("=== Daily LP-IV (Hormuz) — SKELETON MODE ===")
        print(f"Panel input:    {PANEL.relative_to(REPO)}")
        if PANEL.exists():
            df = pd.read_parquet(PANEL)
            print(f"  panel rows:   {len(df)}, cols: {list(df.columns)}")
        else:
            print("  WARNING: panel not yet built. Run prepare_daily_panel.py first.")
        print(f"Outcomes ({len(OUTCOMES)}):")
        for o, kind, desc in OUTCOMES:
            print(f"  {o:18s} ({kind:11s}) — {desc}")
        print(f"Horizons: {HORIZONS}")
        print(f"X variants: {X_VARIANTS}")
        n_regs = len(OUTCOMES) * len(HORIZONS) * len(X_VARIANTS)
        print(f"Total LP-IV regressions: {n_regs}")
        print(f"Output (when --run): {OUT_PARQUET.relative_to(REPO)}")
        print()
        print("READY TO RUN. Add --run flag to execute estimation in Session 6.")
        return 0

    # Estimation mode (Session 6 +)
    if not PANEL.exists():
        print(f"ERROR: panel {PANEL.relative_to(REPO)} not found; run prepare_daily_panel.py first")
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])
    panel = panel[panel["date_utc"] >= PRE_EVENT_START].sort_values("date_utc").reset_index(drop=True)

    rows = []
    for x_var in X_VARIANTS:
        for outcome, kind, _ in OUTCOMES:
            for h in HORIZONS:
                rows.append(fit_lp_iv(panel, outcome, kind, h, x_var))
    out = pd.DataFrame(rows)
    out.to_parquet(OUT_PARQUET, index=False)
    print(f"Wrote {OUT_PARQUET.relative_to(REPO)}: {len(out)} regressions")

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


if __name__ == "__main__":
    sys.exit(main())
