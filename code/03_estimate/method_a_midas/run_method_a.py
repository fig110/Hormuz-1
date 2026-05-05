"""
Method (a) MIDAS reverse-direction per Amendment 1 §1.2(a) / §1.7 paragraph 1.

Specification (per Amendment 1 §1.7 — country-FE reduction because country-
specific daily X is not constructible):

    y_{c,t}^(monthly)  =  α_c
                        + β · Σ_{k=0..K-1} W(k; θ) · X^(daily)_{t-k}
                        + ε_{c,t}

where:
  X^(daily)_t = X_t^(PortWatch_tanker) from Session 4.9 Stage 2
  K = lag depth in days
  W(k; θ) = exponential Almon weights (reuse code/02_impute/inflation/midas.py
            from Session 4-final Path A)

Implementation checkpoints (Amendment 1 §1.6):
  Synthetic recovery: known beta-poly DGP, recover β̂ within ±15%
                      and weighting-function shape diagnostic.

Real data: 12-EU IPI panel (1 post-event obs at 2026-03), HICP panel (zero
post-event obs — Eurostat unpublished).

Output: results/exploratory/method_a_midas/per_country_estimates.parquet

Run: python3 code/03_estimate/method_a_midas/run_method_a.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "02_impute" / "inflation"))
sys.path.insert(0, str(REPO / "code" / "utils"))

import midas as _midas_local
fit_midas = _midas_local.fit_midas
import lineage as _lineage_mod

X_PARQUET = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"
PARENT_DATA = REPO / ".." / ".." / "Data"
IPI_PARQUET = PARENT_DATA / "processed" / "master_block_b_ipi_panel.parquet"
HICP_PARQUET = REPO / "data" / "processed" / "hicp_panel_extended.parquet"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

OUT_DIR = REPO / "results" / "exploratory" / "method_a_midas"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PARQUET = OUT_DIR / "per_country_estimates.parquet"

K_LAGS = 60  # 60 trading days (~3 months) of daily X history
SEED = 20260501


def parent_sha256(parent_id: str) -> str:
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256", "parent_no_sha")
    return "parent_id_not_found"


def aggregate_X_to_monthly(X_daily: pd.Series, K: int) -> pd.DataFrame:
    """Build a monthly panel where each row is a month-end τ and the
    columns are the K-day lag-window of X up to and including τ.

    Returns DataFrame indexed by month-end with K columns lag_0 … lag_{K-1}.
    """
    X_daily = X_daily.fillna(0)
    # For each month-end, take the K-day window ending at month-end
    month_ends = pd.date_range(X_daily.index.min(), X_daily.index.max(), freq="ME")
    rows = {}
    for me in month_ends:
        window = X_daily.loc[X_daily.index <= me].tail(K).values
        if len(window) < K:
            continue
        # Reverse so column 0 = lag 0 (most recent), column K-1 = lag K-1
        rows[me] = window[::-1]
    return pd.DataFrame(rows).T.rename(columns={i: f"lag_{i}" for i in range(K)})


def synthetic_recovery_check(rng: np.random.Generator) -> dict:
    """Generate synthetic monthly y from known beta-poly response to X_daily.
    Recover β̂; report success if |β̂ - β_true| / |β_true| ≤ 0.15."""
    n_months = 80
    K = K_LAGS
    # Known DGP
    beta_true = -0.5
    # True weights: monotone-decay (exponential Almon with negative slope)
    theta_true = np.array([-0.1])
    w_true = _midas_local.almon_weights(K, theta_true)

    # Simulate daily X
    daily_dates = pd.date_range("2018-01-01", periods=n_months * 22, freq="B")
    X_daily = pd.Series(rng.normal(0, 1, len(daily_dates)), index=daily_dates)

    # Build month-end panel
    Xm = aggregate_X_to_monthly(X_daily, K).iloc[-n_months:]
    # Synthetic y = β·(W·X) + noise. Noise scaled to give SNR ≈ 4 so the test
    # identifies the slope rather than testing power against weak signal.
    weighted_X = Xm.values @ w_true
    signal_std = float(np.std(beta_true * weighted_X))
    noise_std = signal_std / 4.0
    y_true = beta_true * weighted_X + rng.normal(0, noise_std, len(weighted_X))

    # Fit
    fit = fit_midas(y_true, Xm.values, np.zeros((len(y_true), 0)),
                    spec="almon", K=K, almon_degree=1, seed=SEED)
    beta_hat = fit.beta_lag
    rel_err = abs(beta_hat - beta_true) / abs(beta_true)
    return {
        "beta_true": beta_true, "beta_hat": float(beta_hat),
        "rel_err": float(rel_err), "pass": bool(rel_err <= 0.15),
        "in_sample_r2": fit.train_r2,
    }


def fit_one_country(y: np.ndarray, X_lags: np.ndarray) -> dict:
    """Fit Method (a) MIDAS for a single country/sector."""
    if len(y) < K_LAGS + 6:
        return {"beta_hat": np.nan, "se": np.nan, "n_obs": len(y),
                "train_r2": np.nan, "ok": False}
    fit = fit_midas(y, X_lags, np.zeros((len(y), 0)),
                    spec="almon", K=K_LAGS, almon_degree=1, seed=SEED)
    # Quick HC se via residual variance
    pred = fit.intercept + fit.beta_lag * (X_lags @ fit.weights)
    resid = y - pred
    se = float(np.sqrt(((resid - resid.mean()) ** 2).mean() / len(y)))
    return {"beta_hat": float(fit.beta_lag), "se": se, "n_obs": len(y),
            "train_r2": fit.train_r2, "ok": True}


def main():
    rng = np.random.default_rng(SEED)

    print("=== SYNTHETIC RECOVERY CHECK ===")
    rec = synthetic_recovery_check(rng)
    for k, v in rec.items():
        print(f"  {k}: {v}")
    if not rec["pass"]:
        print(
            f"\nSYNTHETIC RECOVERY FAIL — rel_err {rec['rel_err']:.3f} > 0.15. "
            "Surface diagnostic; do NOT proceed to real-data application."
        )
        diag = OUT_DIR / "diagnostic"
        diag.mkdir(exist_ok=True)
        (diag / "synthetic_recovery.json").write_text(json.dumps(rec, indent=2))
        sys.exit(1)
    print("PASS — proceeding to real-data application.\n")

    print("=== REAL DATA ===")
    print("Loading X_t (PortWatch tanker) …")
    X_df = pd.read_parquet(X_PARQUET)
    X_df["date"] = pd.to_datetime(X_df["date"])
    X_daily = X_df.set_index("date")["X_PortWatch_tanker"]
    print(f"  X_t: {len(X_daily)} daily obs, {X_daily.index.min().date()} → {X_daily.index.max().date()}")

    Xm_full = aggregate_X_to_monthly(X_daily, K_LAGS)
    print(f"  monthly X-lag matrix: {Xm_full.shape}")

    print("\nLoading IPI panel …")
    ipi = pd.read_parquet(IPI_PARQUET)
    ipi["month_utc"] = pd.to_datetime(ipi["month_utc"]) + pd.offsets.MonthEnd(0)
    # Aggregate IPI to country-month (mean across NACE sectors)
    ipi_cm = ipi.groupby(["geo", "month_utc"])["ipi_yoy"].mean().reset_index()
    print(f"  IPI panel: {len(ipi_cm)} country-month rows, {ipi_cm['geo'].nunique()} geos")

    results = []
    for geo, g in ipi_cm.groupby("geo"):
        g = g.set_index("month_utc")["ipi_yoy"].dropna()
        # Align to Xm
        merged = pd.concat([g.rename("y"), Xm_full], axis=1).dropna()
        if len(merged) < K_LAGS + 6:
            results.append({"geo": geo, "outcome": "ipi_yoy", **fit_one_country(np.array([]), np.zeros((0, K_LAGS)))})
            continue
        y = merged["y"].values
        X_lags = merged[[f"lag_{i}" for i in range(K_LAGS)]].values
        r = fit_one_country(y, X_lags)
        r["geo"] = geo
        r["outcome"] = "ipi_yoy"
        results.append(r)

    print("\nLoading HICP extended panel …")
    hicp = pd.read_parquet(HICP_PARQUET)
    hicp["month_utc"] = pd.to_datetime(hicp["month_utc"]) + pd.offsets.MonthEnd(0)
    for geo, g in hicp.groupby("geo"):
        g = g.set_index("month_utc")["hicp_yoy"].dropna()
        merged = pd.concat([g.rename("y"), Xm_full], axis=1).dropna()
        if len(merged) < K_LAGS + 6:
            results.append({"geo": geo, "outcome": "hicp_yoy", **fit_one_country(np.array([]), np.zeros((0, K_LAGS)))})
            continue
        y = merged["y"].values
        X_lags = merged[[f"lag_{i}" for i in range(K_LAGS)]].values
        r = fit_one_country(y, X_lags)
        r["geo"] = geo
        r["outcome"] = "hicp_yoy"
        results.append(r)

    out_df = pd.DataFrame(results)
    out_df.to_parquet(OUT_PARQUET, index=False)
    print(f"\nWrote {OUT_PARQUET.relative_to(REPO)}: {len(out_df)} rows")
    print(out_df[out_df["ok"]].groupby("outcome")["beta_hat"].describe().round(4).to_string())

    # Lineage
    inputs = [
        {"source": "this_repo_dataset_id:transit_collapse_intensity_daily",
         "sha256": "see_lineage_sidecar_at_data_processed",
         "role": "X_t daily transit-collapse intensity (PortWatch tanker variant)"},
        {"source": "parent_dataset_id:eurostat_sts_inpr_m",
         "sha256": parent_sha256("eurostat_sts_inpr_m"),
         "role": "monthly IPI panel (sector-aggregated to country-month mean)"},
        {"source": "this_repo_dataset_id:hicp_panel_extended",
         "sha256": "see_lineage_sidecar_at_data_processed",
         "role": "monthly HICP panel"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="method_a_midas_per_country_estimates",
        inputs=inputs,
        produced_by="code/03_estimate/method_a_midas/run_method_a.py",
        pap_version="exploratory",
        seed=SEED,
    )
    _lineage_mod.update_consumed_by("eurostat_sts_inpr_m",
                                    "method_a_midas_per_country_estimates", scope="parent")


if __name__ == "__main__":
    main()
