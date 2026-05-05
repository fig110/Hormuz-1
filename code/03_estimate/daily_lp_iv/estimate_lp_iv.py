"""
Daily LP-IV estimation — Hormuz event.

Spec per code/03_estimate/daily_lp_iv/MODEL.md (PAP §3 + Amendments 1-8).
--spec family_a: original Session-4.12 spec (PAP §3.4 literal reading, full panel).
--spec family_b: Amendment-8 corrected spec (event-window sample + extended
                 horizons + lagged controls). DEFAULT.

Horizon set (Family B): Amendment 8 §8.2 explicitly specifies
{0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30}. PI confirmed 2026-05-06 that this
diagnostic-motivated set captures all empirically-observed response peaks
(Brent ≈h30, VIX ≈h27, MOVE ≈h26) without filling intermediate horizons.

Control structure:
  Family A — contemporaneous first-differences of OVX/VIX/MOVE (same-day).
  Family B — lagged (t-1) levels of OVX/VIX/MOVE (predetermined relative to X_t
             per Montiel-Olea & Plagborg-Moller 2021 lag-augmentation).

Note on "LP-IV": per Amendment 3 §3.4, Z_t = X_t (JWC binary dropped).
Specification collapses to LP-OLS. First-stage F and Anderson-Rubin CIs
not invoked — documented as 0 AR-CI invocations per Amendment 3.

Input:  data/processed/daily_lp_iv_panel.parquet
Output: results/exploratory/daily_lp_iv/hormuz_results_family_{a|b}.parquet

Run: python3 code/03_estimate/daily_lp_iv/estimate_lp_iv.py --run [--spec family_b]
     python3 code/03_estimate/daily_lp_iv/estimate_lp_iv.py --run --spec family_a
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
BASE_OUT_DIR = REPO / "results" / "exploratory" / "daily_lp_iv"
BASELINE_412 = BASE_OUT_DIR / "hormuz_2026" / "lp_iv_estimates.parquet"

OUTCOMES = [
    ("brent_fred", "log_diff", "Brent crude USD/bbl"),
    ("ovx", "level_diff", "CBOE OVX (already %-units)"),
    ("vix", "level_diff", "CBOE VIX (already %-units)"),
    ("move_close", "level_diff", "MOVE Treasury Volatility"),
    ("stoxx600_close", "log_diff", "STOXX 600 broad equity index"),
    ("eurusd", "log_diff", "EUR/USD reference rate"),
]
X_VARIANTS = ["X_PortWatch_tanker", "X_PortWatch_total"]
RISK_CONTROLS_BASE = ["ovx", "vix", "move_close"]
MOP_F_THRESHOLD = 23.109
LAG_Y = 4
LAG_X = 2

SPEC_CONFIGS = {
    "family_a": {
        "horizons": [0, 1, 2, 5, 10],
        "pre_event_start": pd.Timestamp("2024-01-01"),
        "lagged_controls": False,
        "artifact_id": "daily_lp_iv_estimates_hormuz_family_a",
        "out_path": BASE_OUT_DIR / "hormuz_results_family_a.parquet",
    },
    "family_b": {
        "horizons": [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30],
        "pre_event_start": pd.Timestamp("2025-12-04"),
        "lagged_controls": True,
        "artifact_id": "daily_lp_iv_estimates_hormuz_family_b",
        "out_path": BASE_OUT_DIR / "hormuz_results_family_b.parquet",
    },
}


def transform_outcome(s: pd.Series, kind: str) -> pd.Series:
    if kind == "log_diff":
        return 100.0 * np.log(s).diff()
    if kind == "level_diff":
        return s.diff()
    raise ValueError(kind)


def hac_se(X: np.ndarray, resid: np.ndarray, bw: int) -> tuple[np.ndarray, np.ndarray]:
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
           horizon: int, x_variant: str, lagged_controls: bool = False) -> dict:
    df = panel.copy()
    df = df.dropna(subset=[y_name]).reset_index(drop=True)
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
        if lagged_controls:
            # Family B: yesterday's level — predetermined relative to X_t
            col = f"{rc}_lag1"
            df[col] = df[rc].shift(1)
        else:
            # Family A: same-day first-difference
            col = f"{rc}_t"
            df[col] = transform_outcome(df[rc], "level_diff")
        feature_cols.append(col)
    df["y_h"] = df["y_t"].shift(-horizon)
    keep_cols = ["date_utc", "y_h"] + feature_cols
    df = df[keep_cols].dropna()
    if len(df) < 30:
        return {"outcome": y_name, "horizon": horizon, "x_variant": x_variant,
                "ok": False, "reason": "insufficient data", "n_obs": len(df)}
    X = np.column_stack([np.ones(len(df))] + [df[c].values for c in feature_cols])
    y = df["y_h"].values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    se_arr, _ = hac_se(X, resid, bw=horizon + 1)
    beta_hat = float(coef[1])
    se_beta = float(se_arr[1])
    t_stat = beta_hat / se_beta if se_beta > 0 else float("nan")
    f_equiv = t_stat ** 2 if not np.isnan(t_stat) else float("nan")
    ss_res = float((resid ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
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


def main() -> int:
    if "--run" not in sys.argv:
        print("Skeleton mode — pass --run to execute estimation.")
        return 0

    spec = "family_b"
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--spec" and i + 1 < len(args):
            spec = args[i + 1]
            i += 2
        elif args[i].startswith("--spec="):
            spec = args[i].split("=", 1)[1]
            i += 1
        else:
            i += 1

    if spec not in SPEC_CONFIGS:
        print(f"ERROR: unknown spec '{spec}'. Use --spec family_a or --spec family_b")
        return 1

    cfg = SPEC_CONFIGS[spec]
    print(f"Running LP-IV --spec {spec}")
    print(f"  horizons:          {cfg['horizons']}")
    print(f"  pre_event_start:   {cfg['pre_event_start'].date()}")
    print(f"  lagged_controls:   {cfg['lagged_controls']}")

    if not PANEL.exists():
        print(f"ERROR: panel {PANEL.relative_to(REPO)} not found")
        return 1

    BASE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])
    panel = (panel[panel["date_utc"] >= cfg["pre_event_start"]]
             .sort_values("date_utc").reset_index(drop=True))
    print(f"  panel rows after date filter: {len(panel)}")

    rows = []
    for x_var in X_VARIANTS:
        for outcome, kind, _ in OUTCOMES:
            for h in cfg["horizons"]:
                r = fit_lp(panel, outcome, kind, h, x_var, cfg["lagged_controls"])
                r["spec"] = spec
                rows.append(r)

    out = pd.DataFrame(rows)
    out_path = cfg["out_path"]
    out.to_parquet(out_path, index=False)
    n_regressions = len(out)
    n_ok = int(out["ok"].sum())
    print(f"\nWrote {out_path.relative_to(REPO)}: {n_regressions} regressions ({n_ok} ok)")

    # Regression test for family_a against session 4.12 baseline
    if spec == "family_a" and BASELINE_412.exists():
        baseline = pd.read_parquet(BASELINE_412)
        merged = baseline.merge(out, on=["outcome", "horizon", "x_variant"],
                                suffixes=("_orig", "_new"))
        if len(merged) == 0:
            print("REGRESSION TEST: SKIP — no matching rows")
        else:
            max_diff = (merged["beta_hat_orig"] - merged["beta_hat_new"]).abs().max()
            n_matched = len(merged)
            if max_diff < 1e-9:
                print(f"REGRESSION TEST: PASS — {n_matched} rows matched, max |Δβ| = {max_diff:.2e}")
            else:
                print(f"REGRESSION TEST: FAIL — {n_matched} rows matched, max |Δβ| = {max_diff:.6f}")
                print("  Do not run family_b until root cause is resolved.")

    # Headline diagnostic table
    headline = out[(out["x_variant"] == "X_PortWatch_tanker") & out["ok"]]
    print()
    print(f"=== HEADLINE LP-IV (X_PortWatch_tanker, --spec {spec}) ===")
    report_horizons = [h for h in [0, 3, 5, 10, 15, 20, 25] if h in cfg["horizons"]]
    if not report_horizons:
        report_horizons = cfg["horizons"]
    for outcome in [o[0] for o in OUTCOMES]:
        sub = headline[headline["outcome"] == outcome]
        for h in report_horizons:
            r = sub[sub["horizon"] == h]
            if len(r) == 0:
                continue
            r = r.iloc[0]
            ci_tag = "" if (r["ci95_lo"] > 0 or r["ci95_hi"] < 0) else " [CI incl 0]"
            print(f"  {outcome:18s}  h={h:2d}  β={r['beta_hat']:+.4f}  "
                  f"95%CI [{r['ci95_lo']:+.4f}, {r['ci95_hi']:+.4f}]  "
                  f"F={r['f_equiv']:.2f}  n={int(r['n_obs'])}{ci_tag}")

    print()
    weak = headline[headline["weak_instrument"]]
    print(f"Weak-instrument rows (F-eq < {MOP_F_THRESHOLD}): {len(weak)} / {len(headline)}")
    print(f"AR-CI invocations: 0 (Z=X simplification per Amendment 3)")

    # Brent h=1 CI-excludes-zero flag
    brent_h1 = headline[(headline["outcome"] == "brent_fred") & (headline["horizon"] == 1)]
    if len(brent_h1) > 0:
        r = brent_h1.iloc[0]
        excl = r["ci95_lo"] > 0 or r["ci95_hi"] < 0
        print(f"\nBrent h=1 CI excludes zero: {excl}  "
              f"β={r['beta_hat']:+.4f} [{r['ci95_lo']:+.4f}, {r['ci95_hi']:+.4f}]")

    # OVX early-horizon sign check
    ovx_early = headline[(headline["outcome"] == "ovx") & (headline["horizon"].isin([0, 1, 2, 3]))]
    if len(ovx_early) > 0:
        ovx_pos = (ovx_early["beta_hat"] > 0).all()
        print(f"OVX positive β at early horizons (h=0-3): {ovx_pos}")

    # Lineage sidecar
    inputs = [
        {"source": "upstream_artifact_id:daily_lp_iv_panel",
         "sha256": "see_lineage_sidecar_at_data_processed",
         "role": "Daily LP-IV panel (X_t + 6 outcomes)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=out_path,
        artifact_id=cfg["artifact_id"],
        inputs=inputs,
        produced_by="code/03_estimate/daily_lp_iv/estimate_lp_iv.py",
        pap_version="exploratory",
        seed=20260501,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
