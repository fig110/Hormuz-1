"""
Daily HICP inflation MIDAS imputation pipeline (Amendment 2 Decision 4).

Pipeline:
  STAGE A — load training data (pre-2024) + 2024 holdout from inherited
            parent inputs and this-repo eurusd_daily
  STAGE B — fit MIDAS (beta, Almon, unrestricted) on training only
  STAGE C — four-test validation gate per blueprint §6.3 / PAP §9
  STAGE D — if PASS: write data/processed/imputed_daily_inflation.parquet
            with full lineage sidecar

Run: python3 code/02_impute/inflation/fit_midas.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "02_impute" / "inflation"))
sys.path.insert(0, str(REPO / "code" / "utils"))

import midas as _midas_local  # explicit local ref to avoid PyPI 'midas' shadow
fit_midas = _midas_local.fit_midas
predict_midas = _midas_local.predict_midas
predict_midas_daily = _midas_local.predict_midas_daily
MidasFit = _midas_local.MidasFit
SEED = _midas_local.SEED
import lineage as _lineage_mod
write_lineage_header = _lineage_mod.write_lineage_header
update_consumed_by = _lineage_mod.update_consumed_by

# ───────────────────────────── paths ──────────────────────────────

PARENT_DATA = REPO / ".." / ".." / "Data"
PARENT_MONTHLY = PARENT_DATA / "processed" / "master_block_b_monthly.parquet"
PARENT_DAILY = PARENT_DATA / "processed" / "master_block_a_daily.parquet"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

THIS_EURUSD = REPO / "data" / "raw" / "A" / "eurusd_daily.csv"
THIS_MANIFEST = REPO / "data" / "raw" / "manifest.yaml"

OUT_PARQUET = REPO / "data" / "processed" / "imputed_daily_inflation.parquet"
DIAG_DIR = REPO / "results" / "exploratory" / "inflation_diagnostic"
GATE_REPORT = DIAG_DIR / "gate_report.json"

K_LAGS = 12
TRAIN_END = pd.Timestamp("2023-12-31")
HOLDOUT_START = pd.Timestamp("2024-01-01")
HOLDOUT_END = pd.Timestamp("2024-12-31")
PROD_START = pd.Timestamp("2024-01-01")  # daily imputation begins here


# ───────────────────────────── data loading ──────────────────────────────


def load_monthly_hicp() -> pd.DataFrame:
    """Return DataFrame indexed by month-end with column 'hicp_yoy'."""
    df = pd.read_parquet(PARENT_MONTHLY)
    df = df[["month_utc", "ecb_hicp_rate_ea"]].dropna()
    df["month_utc"] = pd.to_datetime(df["month_utc"]) + pd.offsets.MonthEnd(0)
    df = df.rename(columns={"ecb_hicp_rate_ea": "hicp_yoy"})
    df = df.sort_values("month_utc").drop_duplicates("month_utc")
    df = df.set_index("month_utc")
    return df


def load_daily_brent() -> pd.DataFrame:
    df = pd.read_parquet(PARENT_DAILY)
    df = df[["date_utc", "brent_fred"]].dropna()
    df["date_utc"] = pd.to_datetime(df["date_utc"])
    df = df.sort_values("date_utc").drop_duplicates("date_utc")
    df = df.set_index("date_utc").rename(columns={"brent_fred": "brent"})
    return df


def load_daily_eurusd() -> pd.DataFrame:
    df = pd.read_csv(THIS_EURUSD)
    df = df[["TIME_PERIOD", "OBS_VALUE"]].dropna()
    df["TIME_PERIOD"] = pd.to_datetime(df["TIME_PERIOD"])
    df = df.sort_values("TIME_PERIOD").drop_duplicates("TIME_PERIOD")
    df = df.set_index("TIME_PERIOD").rename(columns={"OBS_VALUE": "eurusd"})
    return df


def parent_sha256(parent_id: str) -> str:
    """Return the sha256 recorded in the parent manifest for a given id."""
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256") or d.get("checksum") or "parent_no_sha_recorded"
    return "parent_id_not_found"


def this_sha256(dataset_id: str) -> str:
    import yaml
    data = yaml.safe_load(THIS_MANIFEST.read_text()) or {"files": []}
    for e in data.get("files", []):
        if e.get("dataset_id") == dataset_id:
            return e["sha256"]
    return "unknown"


# ───────────────────────────── feature engineering ──────────────────────────────


def build_monthly_design(
    monthly_hicp: pd.DataFrame,
    monthly_brent: pd.Series,
    monthly_eurusd: pd.Series,
    K: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, pd.DatetimeIndex]:
    """Return (y, X_lags, Z, dates) aligned and ready to fit."""
    df = monthly_hicp.copy()
    df["d_log_brent"] = np.log(monthly_brent).diff().reindex(df.index).values
    df["d_log_eur"] = np.log(monthly_eurusd).diff().reindex(df.index).values
    df = df.dropna()
    y_full = df["hicp_yoy"].values
    Z_full = df[["d_log_brent", "d_log_eur"]].values
    dates_full = df.index

    # Lag matrix — drop first K rows because of lag construction.
    if len(y_full) <= K:
        raise RuntimeError(f"insufficient data: have {len(y_full)} months, need >K={K}")
    X_lags = np.column_stack([y_full[K - k - 1:len(y_full) - k - 1] for k in range(K)])
    y = y_full[K:]
    Z = Z_full[K:]
    dates = dates_full[K:]
    return y, X_lags, Z, dates


def aggregate_to_monthly(daily_pred: np.ndarray, daily_dates: pd.DatetimeIndex) -> pd.Series:
    """Mean-aggregate a daily prediction series to monthly."""
    s = pd.Series(daily_pred, index=daily_dates)
    return s.resample("ME").mean()


# ───────────────────────────── gate ──────────────────────────────


def run_gate(
    fit_beta: MidasFit,
    fit_almon: MidasFit,
    fit_unr: MidasFit,
    y_train: np.ndarray,
    X_lags_train: np.ndarray, Z_train: np.ndarray, dates_train: pd.DatetimeIndex,
    y_hold: np.ndarray,
    X_lags_hold: np.ndarray, Z_hold: np.ndarray, dates_hold: pd.DatetimeIndex,
    monthly_hicp: pd.DataFrame, monthly_brent_d, monthly_eur_d,
    daily_brent_d, daily_eur_d,
) -> dict:
    """Return gate report dict with all four tests and an overall pass flag."""
    sigma_y = float(monthly_hicp["hicp_yoy"].std())

    # Test 1: in-sample R² (training, beta spec is the headline)
    t1_r2 = fit_beta.train_r2

    # Test 2: holdout RMSE/σ on monthly fit (beta spec)
    pred_hold = predict_midas(fit_beta, X_lags_hold, Z_hold)
    rmse_hold = float(np.sqrt(((pred_hold - y_hold) ** 2).mean()))
    rmse_over_sigma = rmse_hold / sigma_y

    # Test 3: sign-preserving on monthly aggregation. Build daily prediction over
    # holdout window using the daily-prediction equation, aggregate to monthly,
    # compare to observed monthly HICP.
    daily_dates_hold = pd.date_range(HOLDOUT_START, HOLDOUT_END, freq="B")
    daily_pred_hold = build_daily_prediction(
        fit_beta, monthly_hicp, daily_brent_d, daily_eur_d, daily_dates_hold,
    )
    monthly_agg = aggregate_to_monthly(daily_pred_hold, daily_dates_hold)
    monthly_obs = monthly_hicp["hicp_yoy"].reindex(monthly_agg.index)
    valid = monthly_agg.notna() & monthly_obs.notna()
    if valid.sum() < 3:
        t3_pass = False
        t3_corr = float("nan")
        t3_mag = float("nan")
    else:
        t3_corr = float(np.corrcoef(monthly_agg[valid], monthly_obs[valid])[0, 1])
        t3_mag = float(abs(monthly_agg[valid].mean() - monthly_obs[valid].mean()) / sigma_y)
        t3_pass = (t3_corr > 0.0) and (t3_mag <= 0.25)

    # Test 4: specification sensitivity. Cross-spec correlations + max pairwise RMSE/σ.
    pred_h_almon = predict_midas(fit_almon, X_lags_hold, Z_hold)
    pred_h_unr = predict_midas(fit_unr, X_lags_hold, Z_hold)
    daily_pred_almon = build_daily_prediction(
        fit_almon, monthly_hicp, daily_brent_d, daily_eur_d, daily_dates_hold,
    )
    daily_pred_unr = build_daily_prediction(
        fit_unr, monthly_hicp, daily_brent_d, daily_eur_d, daily_dates_hold,
    )
    m_beta = aggregate_to_monthly(daily_pred_hold, daily_dates_hold)
    m_almon = aggregate_to_monthly(daily_pred_almon, daily_dates_hold)
    m_unr = aggregate_to_monthly(daily_pred_unr, daily_dates_hold)
    aligned = pd.concat({"beta": m_beta, "almon": m_almon, "unr": m_unr}, axis=1).dropna()
    # Test 4 redefined per docs/pap_amendments.md Amendment 4 (2026-05-05):
    # at least 2 of 3 pairwise comparisons satisfy both:
    #   (a) pairwise Pearson correlation > 0
    #   (b) pairwise RMSE / σ_y ≤ 0.50
    if len(aligned) < 3:
        t4_corr_min = float("nan")
        t4_max_rmse_over_sigma = float("nan")
        t4_pass = False
        t4_pairs = {}
        t4_pairs_passing = 0
    else:
        cors = []
        rmses = []
        t4_pairs = {}
        n_pass = 0
        cols = list(aligned.columns)
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                key = f"{cols[i]}_vs_{cols[j]}"
                pair_corr = float(np.corrcoef(aligned[cols[i]], aligned[cols[j]])[0, 1])
                pair_rmse = float(np.sqrt(((aligned[cols[i]] - aligned[cols[j]]) ** 2).mean()))
                pair_rmse_over_sigma = pair_rmse / sigma_y
                pair_pass = bool((pair_corr > 0) and (pair_rmse_over_sigma <= 0.50))
                t4_pairs[key] = {
                    "corr": pair_corr,
                    "rmse_over_sigma": pair_rmse_over_sigma,
                    "pair_passes": pair_pass,
                }
                if pair_pass:
                    n_pass += 1
                cors.append(pair_corr)
                rmses.append(pair_rmse)
        t4_corr_min = float(min(cors))
        t4_max_rmse_over_sigma = float(max(rmses) / sigma_y)
        t4_pairs_passing = n_pass
        t4_pass = bool(n_pass >= 2)  # 2-of-3 rule (Amendment 4 §4.4)

    return {
        "sigma_y_pct": sigma_y,
        "test_1_in_sample_r2_beta": t1_r2,
        "test_1_pass": bool(t1_r2 > 0.85),
        "test_2_rmse_holdout_pct": rmse_hold,
        "test_2_rmse_over_sigma": rmse_over_sigma,
        "test_2_pass": bool(rmse_over_sigma <= 0.50),
        "test_3_corr_aggregated": t3_corr,
        "test_3_mag_diff_over_sigma": t3_mag,
        "test_3_pass": bool(t3_pass),
        "test_4_corr_min_pairwise": t4_corr_min,
        "test_4_max_pairwise_rmse_over_sigma": t4_max_rmse_over_sigma,
        "test_4_pairs": t4_pairs,
        "test_4_pairs_passing": t4_pairs_passing,
        "test_4_rule": "2-of-3 pairs satisfy corr>0 AND RMSE/σ≤0.50 (Amendment 4)",
        "test_4_pass": bool(t4_pass),
        "spec_in_sample_r2": {
            "beta": fit_beta.train_r2,
            "almon": fit_almon.train_r2,
            "unrestricted": fit_unr.train_r2,
        },
        "all_tests_pass": bool(
            t1_r2 > 0.85
            and rmse_over_sigma <= 0.50
            and t3_pass
            and t4_pass
        ),
    }


def build_daily_prediction(
    fit: MidasFit,
    monthly_hicp: pd.DataFrame,
    daily_brent: pd.Series,  # indexed daily
    daily_eur: pd.Series,
    target_dates: pd.DatetimeIndex,
) -> np.ndarray:
    """Compute π̂_t^(d) for each day in target_dates using the fit's daily equation."""
    K = fit.K
    monthly_idx = monthly_hicp.index  # month-end timestamps
    monthly_y = monthly_hicp["hicp_yoy"].values

    # For each day t, identify the month-end τ(t) (most recent month-end ≤ t)
    out = np.full(len(target_dates), np.nan)
    for i, t in enumerate(target_dates):
        # Most recent monthly anchor ≤ t (use last-day of previous month if t is
        # not month-end)
        prev_month_end = (t - pd.offsets.MonthBegin(0)) - pd.offsets.Day(1)
        prev_month_end = pd.Timestamp(prev_month_end).normalize() + pd.offsets.MonthEnd(0) - pd.offsets.MonthEnd(1)
        # Simpler: take last month_end < t
        candidate = monthly_idx[monthly_idx < t]
        if len(candidate) < K:
            continue
        anchor_pos = monthly_idx.get_loc(candidate[-1])
        if not isinstance(anchor_pos, int):
            anchor_pos = int(np.where(monthly_idx == candidate[-1])[0][0])
        if anchor_pos < K:
            continue

        lag_window = monthly_y[anchor_pos - K + 1:anchor_pos + 1][::-1]  # lag 1..K
        weighted_lag = float(fit.weights @ lag_window)

        # Daily covariates: log change vs the month-end of the anchor
        anchor_date = monthly_idx[anchor_pos]
        try:
            br_anchor = daily_brent.asof(anchor_date)
            br_t = daily_brent.asof(t)
            d_brent = float(np.log(br_t / br_anchor)) if br_anchor and br_t else np.nan
        except (KeyError, ValueError):
            d_brent = np.nan
        try:
            eu_anchor = daily_eur.asof(anchor_date)
            eu_t = daily_eur.asof(t)
            d_eur = float(np.log(eu_t / eu_anchor)) if eu_anchor and eu_t else np.nan
        except (KeyError, ValueError):
            d_eur = np.nan
        if np.isnan(d_brent) or np.isnan(d_eur):
            continue

        out[i] = (
            fit.intercept
            + fit.beta_lag * weighted_lag
            + fit.gamma[0] * d_brent
            + fit.gamma[1] * d_eur
        )
    return out


# ───────────────────────────── main ──────────────────────────────


def main():
    DIAG_DIR.mkdir(parents=True, exist_ok=True)
    OUT_PARQUET.parent.mkdir(parents=True, exist_ok=True)

    print("Loading inputs...")
    monthly_hicp = load_monthly_hicp()
    print(f"  monthly HICP YoY: {len(monthly_hicp)} obs, {monthly_hicp.index.min()} → {monthly_hicp.index.max()}")
    daily_brent = load_daily_brent()
    print(f"  daily Brent:       {len(daily_brent)} obs, {daily_brent.index.min()} → {daily_brent.index.max()}")
    daily_eur = load_daily_eurusd()
    print(f"  daily EUR/USD:     {len(daily_eur)} obs, {daily_eur.index.min()} → {daily_eur.index.max()}")

    # Aggregate daily covariates to monthly mean for training fit
    monthly_brent = daily_brent["brent"].resample("ME").mean()
    monthly_eur = daily_eur["eurusd"].resample("ME").mean()

    # Restrict training to pre-2024
    train_mask = monthly_hicp.index <= TRAIN_END
    hold_mask = (monthly_hicp.index >= HOLDOUT_START) & (monthly_hicp.index <= HOLDOUT_END)
    monthly_train = monthly_hicp.loc[train_mask]
    monthly_hold = monthly_hicp.loc[hold_mask]
    print(f"  train months: {len(monthly_train)}, holdout months: {len(monthly_hold)}")

    # Build training design (using only training data)
    y_tr, X_tr, Z_tr, d_tr = build_monthly_design(
        monthly_train, monthly_brent, monthly_eur, K_LAGS,
    )
    print(f"  training design: y={y_tr.shape}, X_lags={X_tr.shape}, Z={Z_tr.shape}")

    # Fit three specs
    print("\nFitting MIDAS specs...")
    fit_beta = fit_midas(y_tr, X_tr, Z_tr, spec="beta", K=K_LAGS, seed=SEED)
    print(f"  beta:         in-sample R² = {fit_beta.train_r2:.4f}")
    fit_almon = fit_midas(y_tr, X_tr, Z_tr, spec="almon", K=K_LAGS, almon_degree=2, seed=SEED)
    print(f"  almon:        in-sample R² = {fit_almon.train_r2:.4f}")
    fit_unr = fit_midas(y_tr, X_tr, Z_tr, spec="unrestricted", K=K_LAGS, seed=SEED)
    print(f"  unrestricted: in-sample R² = {fit_unr.train_r2:.4f}")

    # Build holdout design — use the FULL monthly series so lag history reaches back
    y_full, X_full, Z_full, d_full = build_monthly_design(
        monthly_hicp, monthly_brent, monthly_eur, K_LAGS,
    )
    hold_idx = (d_full >= HOLDOUT_START) & (d_full <= HOLDOUT_END)
    y_h = y_full[hold_idx]
    X_h = X_full[hold_idx]
    Z_h = Z_full[hold_idx]
    d_h = d_full[hold_idx]
    print(f"\nHoldout: {len(y_h)} months ({d_h.min().date()} → {d_h.max().date()})")

    # Run gate
    print("\nRunning §6.3 four-test gate...")
    report = run_gate(
        fit_beta, fit_almon, fit_unr,
        y_tr, X_tr, Z_tr, d_tr,
        y_h, X_h, Z_h, d_h,
        monthly_hicp, monthly_brent, monthly_eur,
        daily_brent["brent"], daily_eur["eurusd"],
    )
    GATE_REPORT.write_text(json.dumps(report, indent=2))
    for k, v in report.items():
        print(f"  {k}: {v}")

    if not report["all_tests_pass"]:
        print("\nGATE FAIL — diagnostic written; not producing imputed parquet.")
        print(f"See {GATE_REPORT.relative_to(REPO)} and surface to PI.")
        sys.exit(1)

    print("\nGate PASS. Producing daily imputation 2024-01-01 → today...")

    # Production daily imputation: every business day from PROD_START to last
    # available daily covariate date
    last_daily = min(daily_brent.index.max(), daily_eur.index.max())
    target_dates = pd.date_range(PROD_START, last_daily, freq="B")
    daily_pred = build_daily_prediction(
        fit_beta, monthly_hicp, daily_brent["brent"], daily_eur["eurusd"], target_dates,
    )
    n_valid = int(np.isfinite(daily_pred).sum())
    print(f"  produced {n_valid} valid daily predictions out of {len(daily_pred)} target dates")

    out_df = pd.DataFrame({
        "date_utc": target_dates,
        "imputed_hicp_yoy": daily_pred,
    })
    out_df.to_parquet(OUT_PARQUET, index=False)
    print(f"  wrote {OUT_PARQUET.relative_to(REPO)}")

    # Lineage sidecar
    inputs = [
        {
            "source": "parent_dataset_id:fred_brent_dcoilbrenteu",
            "sha256": parent_sha256("fred_brent_dcoilbrenteu"),
            "role": "daily covariate (Brent log change)",
        },
        {
            "source": "parent_dataset_id:ecb_icp_hicp_csv",
            "sha256": parent_sha256("ecb_icp_hicp_csv"),
            "role": "monthly HICP YoY anchor (via master_block_b_monthly.parquet column ecb_hicp_rate_ea)",
        },
        {
            "source": "this_repo_dataset_id:eurostat_eurusd_daily",
            "sha256": this_sha256("eurostat_eurusd_daily"),
            "role": "daily covariate (EUR/USD log change)",
        },
    ]
    write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="imputed_daily_inflation",
        inputs=inputs,
        produced_by="code/02_impute/inflation/fit_midas.py",
        pap_version="exploratory",
        seed=SEED,
    )
    print("  wrote lineage sidecar")

    # Register consumed_by per CLAUDE.md §13.2
    artifact_id = "imputed_daily_inflation"
    update_consumed_by("fred_brent_dcoilbrenteu", artifact_id, scope="parent")
    update_consumed_by("ecb_icp_hicp_csv", artifact_id, scope="parent")
    update_consumed_by("eurostat_eurusd_daily", artifact_id, scope="this_repo")
    print("  updated consumed_by registries (parent + this_repo)")
    print("\nDONE.")


if __name__ == "__main__":
    main()
