"""
OOS replication of daily LP-IV across Suez 2021 / BAM 2024 / RU-UA 2022.

Per Amendment 1 §1.3 (OOS as co-headline robustness) + Amendment 7 §7.3
(OOS carries within-event robustness load) + Amendment 8 §8.3 (Family B
corrections apply to all estimations including OOS).

--spec family_a: original Session-4.12 spec (full event panel, same-day controls).
--spec family_b: Amendment-8 corrected spec (60-trading-day pre-event window,
                 extended horizons, lagged controls). DEFAULT.

Events:
  Suez 2021     → Suez Canal,            event 2021-03-23 → 2021-04-30
  BAM 2024      → Bab el-Mandeb Strait,  event 2024-11-01 → 2025-02-28
  RU-UA 2022    → Bosporus Strait proxy, event 2022-02-24 → 2022-09-30

Note: for short post-event windows (Suez 2021 ≈ 27 post-event trading days),
high-horizon regressions (h ≥ 28) may return ok=False due to insufficient
observations after outcome shift. These are excluded from cross-event tables.

Output: results/exploratory/daily_lp_iv/oos_replication_results_family_{a|b}.parquet

Run: python3 code/03_estimate/daily_lp_iv/run_event_replications.py --run [--spec family_b]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
PARENT_DAILY = PARENT_DATA / "processed" / "master_block_a_daily.parquet"
PORTWATCH_CSV = PARENT_DATA / "raw" / "block_a_chokepoint" / "portwatch" / "portwatch_chokepoints_daily.csv"

THIS_MOVE = REPO / "data" / "raw" / "A" / "move_index.csv"
THIS_STOXX = REPO / "data" / "raw" / "B" / "stoxx600_daily.csv"
THIS_EURUSD = REPO / "data" / "raw" / "A" / "eurusd_daily.csv"

BASE_OUT_DIR = REPO / "results" / "exploratory" / "daily_lp_iv"

EVENTS = [
    {"name": "suez_2021", "chokepoint": "Suez Canal",
     "event_start": "2021-03-23", "event_end": "2021-04-30",
     "panel_start": "2019-01-01", "panel_end": "2021-09-30"},
    {"name": "bab_el_mandeb_2024", "chokepoint": "Bab el-Mandeb Strait",
     "event_start": "2024-11-01", "event_end": "2025-02-28",
     "panel_start": "2023-01-01", "panel_end": "2025-04-30"},
    {"name": "russia_ukraine_gas_2022", "chokepoint": "Bosporus Strait",
     "event_start": "2022-02-24", "event_end": "2022-09-30",
     "panel_start": "2020-01-01", "panel_end": "2023-03-31"},
]
OUTCOMES = [
    ("brent_fred", "log_diff"),
    ("ovx", "level_diff"),
    ("vix", "level_diff"),
    ("move_close", "level_diff"),
    ("stoxx600_close", "log_diff"),
    ("eurusd", "log_diff"),
]
RISK_CONTROLS_BASE = ["ovx", "vix", "move_close"]
LAG_Y, LAG_X = 4, 2
MOP_F_THRESHOLD = 23.109

SPEC_CONFIGS = {
    "family_a": {
        "horizons": [0, 1, 2, 5, 10],
        "event_window_days": None,  # use full panel
        "lagged_controls": False,
        "artifact_id": "daily_lp_iv_oos_replication_results_family_a",
        "out_path": BASE_OUT_DIR / "oos_replication_results_family_a.parquet",
    },
    "family_b": {
        "horizons": [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30],
        "event_window_days": 60,  # 60 trading days pre-event per Amendment 8
        "lagged_controls": True,
        "artifact_id": "daily_lp_iv_oos_replication_results_family_b",
        "out_path": BASE_OUT_DIR / "oos_replication_results_family_b.parquet",
    },
}


def load_x_for_event(chokepoint: str, event_start: str) -> tuple[pd.DataFrame, float]:
    pw = pd.read_csv(PORTWATCH_CSV, parse_dates=["date"])
    sub = pw[pw["portname"] == chokepoint][["date", "n_tanker"]].sort_values("date").reset_index(drop=True)
    es = pd.Timestamp(event_start)
    base_window = sub[(sub["date"] >= es - pd.Timedelta(days=90)) & (sub["date"] < es)]
    baseline = float(base_window["n_tanker"].mean())
    sub["X_PortWatch_tanker"] = -np.log(sub["n_tanker"].where(sub["n_tanker"] > 0, 1) / baseline)
    return sub.rename(columns={"date": "date_utc"}), baseline


def assemble_panel(panel_start: str, panel_end: str) -> pd.DataFrame:
    pdaily = pd.read_parquet(PARENT_DAILY)
    pdaily["date_utc"] = pd.to_datetime(pdaily["date_utc"])
    pdaily = pdaily[(pdaily["date_utc"] >= panel_start) & (pdaily["date_utc"] <= panel_end)]
    pdaily = pdaily[["date_utc", "brent_fred", "ovx", "vix"]].copy()

    move = pd.read_csv(THIS_MOVE, skiprows=[1, 2], parse_dates=[0])
    move = move.rename(columns={move.columns[0]: "date_utc", "Close": "move_close"})[["date_utc", "move_close"]]
    stoxx = pd.read_csv(THIS_STOXX, skiprows=[1, 2], parse_dates=[0])
    stoxx = stoxx.rename(columns={stoxx.columns[0]: "date_utc", "Close": "stoxx600_close"})[["date_utc", "stoxx600_close"]]
    eur = pd.read_csv(THIS_EURUSD, parse_dates=["TIME_PERIOD"])
    eur = eur.rename(columns={"TIME_PERIOD": "date_utc", "OBS_VALUE": "eurusd"})[["date_utc", "eurusd"]]

    panel = (pdaily
             .merge(move, on="date_utc", how="left")
             .merge(stoxx, on="date_utc", how="left")
             .merge(eur, on="date_utc", how="left"))
    return panel.sort_values("date_utc").reset_index(drop=True)


def apply_event_window(panel: pd.DataFrame, event_start: str, n_pre: int) -> pd.DataFrame:
    """Restrict panel to n_pre trading-day rows before event_start + all post-event rows."""
    es = pd.Timestamp(event_start)
    pre = panel[panel["date_utc"] < es].sort_values("date_utc").tail(n_pre)
    post = panel[panel["date_utc"] >= es]
    return pd.concat([pre, post], ignore_index=True).sort_values("date_utc").reset_index(drop=True)


def transform_outcome(s: pd.Series, kind: str) -> pd.Series:
    if kind == "log_diff":
        return 100.0 * np.log(s).diff()
    return s.diff()


def hac_se(X: np.ndarray, resid: np.ndarray, bw: int) -> np.ndarray:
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
    return np.sqrt(np.maximum(np.diag(cov), 0.0))


def fit_event_lp(panel: pd.DataFrame, x_df: pd.DataFrame,
                 y_name: str, y_kind: str, horizon: int,
                 lagged_controls: bool = False) -> dict:
    df = panel.merge(x_df[["date_utc", "X_PortWatch_tanker"]], on="date_utc", how="left")
    df = df.dropna(subset=[y_name]).reset_index(drop=True)
    fill_cols = ["X_PortWatch_tanker"] + RISK_CONTROLS_BASE
    df[fill_cols] = df[fill_cols].ffill().bfill()

    df["y_t"] = transform_outcome(df[y_name], y_kind)
    risk_controls = [c for c in RISK_CONTROLS_BASE if c != y_name]
    feature_cols = ["X_PortWatch_tanker"]
    for lag in range(1, LAG_Y + 1):
        df[f"y_lag_{lag}"] = df["y_t"].shift(lag)
        feature_cols.append(f"y_lag_{lag}")
    for lag in range(1, LAG_X + 1):
        df[f"x_lag_{lag}"] = df["X_PortWatch_tanker"].shift(lag)
        feature_cols.append(f"x_lag_{lag}")
    for rc in risk_controls:
        if lagged_controls:
            col = f"{rc}_lag1"
            df[col] = df[rc].shift(1)
        else:
            col = f"{rc}_t"
            df[col] = transform_outcome(df[rc], "level_diff")
        feature_cols.append(col)
    df["y_h"] = df["y_t"].shift(-horizon)
    keep = ["date_utc", "y_h"] + feature_cols
    df = df[keep].dropna()
    if len(df) < 30:
        return {"outcome": y_name, "horizon": horizon, "ok": False,
                "reason": "insufficient data", "n_obs": len(df)}
    X = np.column_stack([np.ones(len(df))] + [df[c].values for c in feature_cols])
    y = df["y_h"].values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    se_arr = hac_se(X, resid, bw=horizon + 1)
    beta_hat = float(coef[1])
    se_beta = float(se_arr[1])
    f_equiv = (beta_hat / se_beta) ** 2 if se_beta > 0 else float("nan")
    z95 = 1.96
    return {
        "outcome": y_name, "horizon": horizon,
        "beta_hat": beta_hat, "hac_se": se_beta,
        "f_equiv": float(f_equiv),
        "ci95_lo": beta_hat - z95 * se_beta,
        "ci95_hi": beta_hat + z95 * se_beta,
        "n_obs": len(df),
        "weak_instrument": bool(f_equiv < MOP_F_THRESHOLD) if not np.isnan(f_equiv) else True,
        "sample_start": str(df["date_utc"].min().date()),
        "sample_end": str(df["date_utc"].max().date()),
        "ok": True,
    }


def main() -> int:
    if "--run" not in sys.argv:
        print("Skeleton mode — pass --run to execute.")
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
    print(f"Running OOS LP-IV --spec {spec}")
    print(f"  horizons:            {cfg['horizons']}")
    print(f"  event_window_days:   {cfg['event_window_days']}")
    print(f"  lagged_controls:     {cfg['lagged_controls']}")

    BASE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for ev in EVENTS:
        print(f"\n=== {ev['name']} (chokepoint: {ev['chokepoint']}) ===")
        x_df, baseline = load_x_for_event(ev["chokepoint"], ev["event_start"])
        print(f"  pre-event baseline n_tanker (90d): {baseline:.2f}/day")
        panel = assemble_panel(ev["panel_start"], ev["panel_end"])
        if cfg["event_window_days"] is not None:
            panel = apply_event_window(panel, ev["event_start"], cfg["event_window_days"])
        print(f"  panel rows used: {len(panel)} ({panel['date_utc'].min().date()} → {panel['date_utc'].max().date()})")

        for outcome, kind in OUTCOMES:
            for h in cfg["horizons"]:
                r = fit_event_lp(panel, x_df, outcome, kind, h, cfg["lagged_controls"])
                r["event"] = ev["name"]
                r["chokepoint"] = ev["chokepoint"]
                r["x_variant"] = "X_PortWatch_tanker"
                r["x_baseline_n_tanker"] = baseline
                r["spec"] = spec
                rows.append(r)

    out = pd.DataFrame(rows)
    out_path = cfg["out_path"]
    out.to_parquet(out_path, index=False)
    n_ok = int(out["ok"].sum())
    print(f"\nWrote {out_path.relative_to(REPO)}: {len(out)} regressions across {len(EVENTS)} events ({n_ok} ok)")

    # Per-event h=1 headline summary
    print()
    print(f"=== OOS HEADLINE β̂ (X_PortWatch_tanker, h=1) ===")
    print(f"{'event':32s} {'outcome':18s}  {'β̂':>8s}  {'95% CI':>22s}  {'F-eq':>6s}")
    h1 = out[out["ok"] & (out["horizon"] == 1)]
    for _, r in h1.iterrows():
        ci = f"[{r['ci95_lo']:+.3f}, {r['ci95_hi']:+.3f}]"
        print(f"{r['event']:32s} {r['outcome']:18s}  {r['beta_hat']:+.4f}  {ci:>22s}  {r['f_equiv']:6.2f}")

    # Lineage sidecar
    inputs = [
        {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
         "sha256": "see_parent_manifest",
         "role": "PortWatch n_tanker per chokepoint (event-specific re-baselined)"},
        {"source": "parent_dataset_id:fred_brent_dcoilbrenteu",
         "sha256": "see_parent_manifest",
         "role": "Brent crude daily"},
        {"source": "parent_dataset_id:fred_ovx",
         "sha256": "see_parent_manifest",
         "role": "OVX daily"},
        {"source": "parent_dataset_id:fred_vix",
         "sha256": "see_parent_manifest",
         "role": "VIX daily"},
        {"source": "this_repo_dataset_id:move_index",
         "sha256": "see_manifest",
         "role": "MOVE daily"},
        {"source": "this_repo_dataset_id:stoxx600_daily",
         "sha256": "see_manifest",
         "role": "STOXX 600 daily"},
        {"source": "this_repo_dataset_id:eurostat_eurusd_daily",
         "sha256": "see_manifest",
         "role": "EUR/USD daily"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=out_path,
        artifact_id=cfg["artifact_id"],
        inputs=inputs,
        produced_by="code/03_estimate/daily_lp_iv/run_event_replications.py",
        pap_version="exploratory",
        seed=20260501,
    )
    _lineage_mod.update_consumed_by("imf_portwatch_chokepoints_daily",
                                    cfg["artifact_id"], scope="parent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
