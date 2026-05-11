"""
Experiment 10 — Pooled cross-event LP-IV regression with event fixed effects.

Adds quantitative cross-event evidence beyond the existing sign-unanimity
reporting (Amendment 1 §1.3 / RB1): a single pooled slope coefficient
β_pooled per (outcome, horizon) cell, estimated on the four-event stacked
panel (Hormuz 2026, Suez 2021, Bab-el-Mandeb 2024, Russia-Ukraine 2022)
with event fixed effects (Hormuz dropped as the FE-baseline).

Per-event design matrices are constructed via
`code/07_readiness/regmat.py::build_design_matrix`, replicating Family B's
lag construction (4 own-y lags, 2 own-x lags, lagged risk controls,
horizon-shifted outcome) exactly. The four event blocks are concatenated
and three event-FE dummies (suez_2021, bab_el_mandeb_2024,
russia_ukraine_gas_2022) appended. OLS is fit by np.linalg.lstsq.

Inference. Two SE methods are reported:
  Primary:   wild-cluster bootstrap with Webb's six-point weights
             (Webb 2014; CGM 2008 framework). G=4 clusters (events);
             1000 replicates with weights drawn iid per cluster from
             {±√(3/2), ±1, ±√(0.5)} each with prob 1/6. Bootstrap-T
             p-value, percentile-bootstrap β CI.
  Secondary: Driscoll-Kraay HAC SE (Driscoll-Kraay 1998), HAC kernel
             of bandwidth h+1 on the cross-sectional sum h_t. Since
             the four event panels are disjoint in time, the cross-
             sectional dimension at each date t collapses to a single
             event's residuals, which the DK formulation handles
             mechanically.

Cross-validation. The script's self-check compares β_pooled at (brent, h=1)
against the simple unweighted average of the four event-specific β̂
estimates from the production parquets; assertion bound is
|β_pooled - β_avg| < 0.5 × |β_avg|. Failure surfaces (pooled spec bug).

Output: results/exploratory/readiness/exp10_pooled_cross_event.parquet
Schema (66 rows = 6 outcomes × 11 horizons):
  outcome, horizon, x_variant,
  beta_pooled, se_wild_cluster_bootstrap, se_driscoll_kraay,
  t_wild_cluster, t_dk, p_wild_cluster, p_dk,
  ci95_lo_wild, ci95_hi_wild, ci95_lo_dk, ci95_hi_dk,
  n_pooled, n_obs_hormuz, n_obs_suez, n_obs_bam, n_obs_ruua,
  weights_method, bootstrap_b

Run: python3 code/07_readiness/exp10_pooled_cross_event.py
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
import regmat

sys.path.insert(0, str(REPO / "code" / "03_estimate" / "daily_lp_iv"))
from run_event_replications import (
    EVENTS as OOS_EVENTS,
    load_x_for_event,
    assemble_panel,
    apply_event_window,
)

sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

OUT = REPO / "results" / "exploratory" / "readiness" / "exp10_pooled_cross_event.parquet"
HORMUZ_PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"

SEED = 20260501
N_BOOT = 1000
HORIZONS = [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30]
OUTCOMES_SPEC = [
    ("brent_fred", "log_diff"),
    ("ovx", "level_diff"),
    ("vix", "level_diff"),
    ("move_close", "level_diff"),
    ("stoxx600_close", "log_diff"),
    ("eurusd", "log_diff"),
]
X_VARIANT = "X_PortWatch_tanker"
EVENT_NAMES = ["hormuz_2026", "suez_2021", "bab_el_mandeb_2024", "russia_ukraine_gas_2022"]

# Hormuz event-window definition matches the Family B headline spec:
# 60 trading days pre-event + post-event.
HORMUZ_EVENT_START = pd.Timestamp("2026-02-28")
HORMUZ_PRE_TRADING_DAYS = 60

WEBB_WEIGHTS = np.array([
    -np.sqrt(1.5), -1.0, -np.sqrt(0.5),
    np.sqrt(0.5), 1.0, np.sqrt(1.5),
])

Z975 = 1.96


def build_hormuz_event_panel() -> pd.DataFrame:
    """Load Hormuz-event panel; restrict to event window."""
    p = pd.read_parquet(HORMUZ_PANEL)
    p["date_utc"] = pd.to_datetime(p["date_utc"])
    pre = p[p["date_utc"] < HORMUZ_EVENT_START].sort_values("date_utc").tail(HORMUZ_PRE_TRADING_DAYS)
    post = p[p["date_utc"] >= HORMUZ_EVENT_START]
    return pd.concat([pre, post], ignore_index=True).sort_values("date_utc").reset_index(drop=True)


def build_oos_event_panel(event: dict) -> pd.DataFrame:
    """Load OOS-event panel; merge with event-specific X."""
    x_df, _ = load_x_for_event(event["chokepoint"], event["event_start"])
    panel = assemble_panel(event["panel_start"], event["panel_end"])
    panel = apply_event_window(panel, event["event_start"], 60)
    merged = panel.merge(
        x_df[["date_utc", "X_PortWatch_tanker"]], on="date_utc", how="left"
    )
    return merged


def build_event_panels() -> dict[str, pd.DataFrame]:
    """Return {event_name: panel} for all four events."""
    panels = {"hormuz_2026": build_hormuz_event_panel()}
    for ev in OOS_EVENTS:
        panels[ev["name"]] = build_oos_event_panel(ev)
    return panels


def cluster_robust_se(X: np.ndarray, resid: np.ndarray,
                      clusters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """CR1 cluster-robust covariance matrix and SE vector."""
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    unique_clusters = np.unique(clusters)
    G = len(unique_clusters)
    S = np.zeros((k, k))
    for c in unique_clusters:
        mask = clusters == c
        u = X[mask].T @ resid[mask]
        S += np.outer(u, u)
    adj = G / max(G - 1, 1) * (n - 1) / max(n - k, 1)
    cov = adj * (XtX_inv @ S @ XtX_inv)
    return np.sqrt(np.maximum(np.diag(cov), 0.0)), cov


def driscoll_kraay_se(X: np.ndarray, resid: np.ndarray,
                      dates: np.ndarray, bw: int) -> np.ndarray:
    """Driscoll-Kraay HAC SE.

    Build h_t = Σ_e X_{e,t} resid_{e,t} (cross-sectional sum at each date)
    and apply Newey-West HAC of bandwidth `bw` to the time series h_t.
    """
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    weighted = X * resid[:, None]
    df = pd.DataFrame(weighted)
    df["date"] = pd.to_datetime(dates)
    h = df.groupby("date")[df.columns[:-1].tolist()].sum().sort_index().to_numpy()
    T = len(h)
    S = h.T @ h
    for lag in range(1, bw + 1):
        if lag >= T:
            break
        w = 1.0 - lag / (bw + 1)
        Gamma = h[lag:].T @ h[: T - lag]
        S = S + w * (Gamma + Gamma.T)
    cov = XtX_inv @ S @ XtX_inv
    return np.sqrt(np.maximum(np.diag(cov), 0.0))


def fit_pooled(panels: dict[str, pd.DataFrame], outcome: str, kind: str,
               horizon: int) -> dict | None:
    """Fit pooled OLS with event FE; return all coefficients and residuals."""
    blocks = []
    for ev_name in EVENT_NAMES:
        X_e, y_e, idx_e = regmat.build_design_matrix(
            panels[ev_name], outcome, kind, horizon, X_VARIANT,
            lagged_controls=True,
        )
        if X_e is None:
            return None
        # Pull date_utc for DK SE (one date per row after regmat dropna)
        sub = panels[ev_name].iloc[idx_e]
        dates_e = pd.to_datetime(sub["date_utc"]).to_numpy()
        blocks.append({"event": ev_name, "X": X_e, "y": y_e, "dates": dates_e,
                       "n": len(y_e)})

    # Stack X, y; per-block FE dummies for events other than hormuz.
    Xs = np.vstack([b["X"] for b in blocks])
    ys = np.concatenate([b["y"] for b in blocks])
    clusters = np.concatenate([np.repeat(b["event"], b["n"]) for b in blocks])
    dates = np.concatenate([b["dates"] for b in blocks])

    # Add three event-FE dummies (hormuz baseline).
    n_total = len(ys)
    fe_cols = []
    for ev_name in EVENT_NAMES[1:]:  # skip hormuz
        d = (clusters == ev_name).astype(float)
        fe_cols.append(d.reshape(-1, 1))
    X_pooled = np.hstack([Xs] + fe_cols)
    k_pooled = X_pooled.shape[1]
    # Slope column index unchanged: 1 (intercept, X_PortWatch_tanker, ...)

    coef, *_ = np.linalg.lstsq(X_pooled, ys, rcond=None)
    beta_x = float(coef[1])
    resid = ys - X_pooled @ coef

    return {
        "X_pooled": X_pooled,
        "y_pooled": ys,
        "coef": coef,
        "resid": resid,
        "clusters": clusters,
        "dates": dates,
        "n_blocks": {b["event"]: b["n"] for b in blocks},
        "n_pooled": n_total,
        "beta_x": beta_x,
        "x_col_idx": 1,
    }


def wild_cluster_bootstrap(X: np.ndarray, y: np.ndarray, beta_hat: np.ndarray,
                           resid_obs: np.ndarray, clusters: np.ndarray,
                           x_col_idx: int, n_boot: int,
                           rng: np.random.Generator) -> dict:
    """CGM unrestricted wild cluster bootstrap with Webb 6-point weights."""
    unique_clusters = list(np.unique(clusters))
    G = len(unique_clusters)
    n, k = X.shape

    se_obs_full, _ = cluster_robust_se(X, resid_obs, clusters)
    se_obs = float(se_obs_full[x_col_idx])
    beta_obs = float(beta_hat[x_col_idx])
    t_obs = beta_obs / se_obs if se_obs > 0 else float("nan")

    beta_b_arr = np.empty(n_boot)
    t_b_arr = np.empty(n_boot)
    XtX_inv = np.linalg.pinv(X.T @ X)

    for b in range(n_boot):
        weights = rng.choice(WEBB_WEIGHTS, size=G, replace=True)
        eps_b = np.empty(n)
        for c_idx, c in enumerate(unique_clusters):
            eps_b[clusters == c] = resid_obs[clusters == c] * weights[c_idx]
        y_b = X @ beta_hat + eps_b
        coef_b = XtX_inv @ (X.T @ y_b)
        resid_b = y_b - X @ coef_b
        se_b_full, _ = cluster_robust_se(X, resid_b, clusters)
        se_b = float(se_b_full[x_col_idx])
        beta_b = float(coef_b[x_col_idx])
        t_b = (beta_b - beta_obs) / se_b if se_b > 0 else 0.0
        beta_b_arr[b] = beta_b
        t_b_arr[b] = t_b

    se_wild = float(np.std(beta_b_arr, ddof=1))
    p_wild = float(np.mean(np.abs(t_b_arr) >= abs(t_obs)))
    ci_lo_wild = float(np.percentile(beta_b_arr, 2.5))
    ci_hi_wild = float(np.percentile(beta_b_arr, 97.5))

    return {
        "se_wild": se_wild,
        "t_wild": t_obs,
        "p_wild": p_wild,
        "ci_lo_wild": ci_lo_wild,
        "ci_hi_wild": ci_hi_wild,
        "se_cluster_obs": se_obs,
    }


def main() -> int:
    t_start = time.time()
    rng = np.random.default_rng(SEED)

    print("Building event panels ...")
    panels = build_event_panels()
    for ev, p in panels.items():
        print(f"  {ev:25s}: {len(p)} rows, {p['date_utc'].min().date()} → {p['date_utc'].max().date()}")

    print(f"\nRunning pooled regressions for {len(OUTCOMES_SPEC)} outcomes × {len(HORIZONS)} horizons "
          f"= {len(OUTCOMES_SPEC) * len(HORIZONS)} cells")
    print(f"  Wild-cluster bootstrap: G=4, B={N_BOOT}, Webb 6-point weights, seed={SEED}")

    rows = []
    for outcome, kind in OUTCOMES_SPEC:
        for h in HORIZONS:
            t_cell = time.time()
            fit = fit_pooled(panels, outcome, kind, h)
            if fit is None:
                print(f"  {outcome:18s} h={h:2d}  SKIP (insufficient data)")
                continue
            X, y = fit["X_pooled"], fit["y_pooled"]
            beta_hat = fit["coef"]
            resid = fit["resid"]
            clusters = fit["clusters"]
            dates = fit["dates"]
            beta_x = fit["beta_x"]
            x_col_idx = fit["x_col_idx"]

            wcb = wild_cluster_bootstrap(X, y, beta_hat, resid, clusters,
                                          x_col_idx, N_BOOT, rng)

            dk_se_full = driscoll_kraay_se(X, resid, dates, bw=h + 1)
            se_dk = float(dk_se_full[x_col_idx])
            t_dk = beta_x / se_dk if se_dk > 0 else float("nan")
            from math import erf, sqrt
            p_dk = 2.0 * (1.0 - 0.5 * (1.0 + erf(abs(t_dk) / sqrt(2.0)))) if not np.isnan(t_dk) else float("nan")
            ci_lo_dk = beta_x - Z975 * se_dk
            ci_hi_dk = beta_x + Z975 * se_dk

            rows.append({
                "outcome": outcome,
                "horizon": h,
                "x_variant": X_VARIANT,
                "beta_pooled": beta_x,
                "se_wild_cluster_bootstrap": wcb["se_wild"],
                "se_driscoll_kraay": se_dk,
                "se_cluster_obs": wcb["se_cluster_obs"],
                "t_wild_cluster": wcb["t_wild"],
                "t_dk": t_dk,
                "p_wild_cluster": wcb["p_wild"],
                "p_dk": p_dk,
                "ci95_lo_wild": wcb["ci_lo_wild"],
                "ci95_hi_wild": wcb["ci_hi_wild"],
                "ci95_lo_dk": ci_lo_dk,
                "ci95_hi_dk": ci_hi_dk,
                "n_pooled": fit["n_pooled"],
                "n_obs_hormuz": fit["n_blocks"].get("hormuz_2026", 0),
                "n_obs_suez": fit["n_blocks"].get("suez_2021", 0),
                "n_obs_bam": fit["n_blocks"].get("bab_el_mandeb_2024", 0),
                "n_obs_ruua": fit["n_blocks"].get("russia_ukraine_gas_2022", 0),
                "weights_method": "Webb_6pt",
                "bootstrap_b": N_BOOT,
            })
            elapsed = time.time() - t_cell
            if outcome == "brent_fred":
                print(f"  {outcome:18s} h={h:2d}  β_pooled={beta_x:+.4f}  "
                      f"SE_wild={wcb['se_wild']:.4f}  p_wild={wcb['p_wild']:.4f}  "
                      f"SE_DK={se_dk:.4f}  p_DK={p_dk:.4f}  "
                      f"({elapsed:.1f}s)")

    out = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}: {len(out)} rows")

    # ── Smoke check: β_pooled at Brent h=1 vs unweighted event-avg β ──
    print("\n=== Self-verification (Brent h=1) ===")
    hormuz_par = pd.read_parquet(REPO / "results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet")
    oos_par = pd.read_parquet(REPO / "results/exploratory/daily_lp_iv/oos_replication_results_family_b.parquet")
    b_h = hormuz_par[(hormuz_par["outcome"] == "brent_fred") &
                      (hormuz_par["horizon"] == 1) &
                      (hormuz_par["x_variant"] == X_VARIANT)].iloc[0]["beta_hat"]
    b_oos = oos_par[(oos_par["outcome"] == "brent_fred") &
                     (oos_par["horizon"] == 1) &
                     (oos_par["x_variant"] == X_VARIANT)][["event", "beta_hat"]]
    print(f"  Per-event β̂ (production parquets):")
    print(f"    hormuz_2026:              {b_h:+.4f}")
    for _, r in b_oos.iterrows():
        print(f"    {r['event']:25s}: {r['beta_hat']:+.4f}")
    beta_avg = np.mean([b_h] + list(b_oos["beta_hat"]))
    beta_p = out[(out["outcome"] == "brent_fred") & (out["horizon"] == 1)].iloc[0]["beta_pooled"]
    print(f"  unweighted average:         {beta_avg:+.4f}")
    print(f"  pooled (FE-adjusted):       {beta_p:+.4f}")
    ratio = abs(beta_p - beta_avg) / max(abs(beta_avg), 1e-9)
    print(f"  |β_pooled - β_avg| / |β_avg| = {ratio:.3f}  (assertion bar 0.5)")
    if ratio >= 0.5:
        raise AssertionError(
            f"Smoke check FAIL: |β_pooled - β_avg| = {abs(beta_p - beta_avg):.4f} "
            f"≥ 0.5 × |β_avg| = {0.5 * abs(beta_avg):.4f}"
        )
    print("  Smoke check: PASS")

    # ── Headline summary (h=1, all six outcomes) ──
    print("\n=== Headline: pooled cross-event β̂ at h=1 ===")
    h1 = out[out["horizon"] == 1]
    for _, r in h1.iterrows():
        sig_w = "**" if r["p_wild_cluster"] < 0.05 else ("*" if r["p_wild_cluster"] < 0.10 else "")
        sig_d = "**" if r["p_dk"] < 0.05 else ("*" if r["p_dk"] < 0.10 else "")
        print(f"  {r['outcome']:18s}  β={r['beta_pooled']:+.3f}  "
              f"SE_wild={r['se_wild_cluster_bootstrap']:.3f}{sig_w}  "
              f"p_wild={r['p_wild_cluster']:.4f}  "
              f"SE_DK={r['se_driscoll_kraay']:.3f}{sig_d}  "
              f"p_DK={r['p_dk']:.4f}  n={int(r['n_pooled'])}")

    elapsed_total = time.time() - t_start
    print(f"\nTotal wall-clock: {elapsed_total:.1f}s ({elapsed_total/60:.2f}min)")
    print(f"Parquet size: {OUT.stat().st_size/1024:.1f} KiB")

    # Lineage sidecar
    inputs = [
        {"source": "this_repo_dataset_id:daily_lp_iv_panel",
         "sha256": "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml",
         "role": "Hormuz event-window panel (regmat input)"},
        {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
         "sha256": "see results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet.lineage.yaml",
         "role": "Per-event β̂ (Hormuz) for self-verification smoke check"},
        {"source": "upstream_artifact_id:daily_lp_iv_oos_replication_results_family_b",
         "sha256": "see results/exploratory/daily_lp_iv/oos_replication_results_family_b.parquet.lineage.yaml",
         "role": "Per-event β̂ (Suez/BAM/RU-UA) for self-verification smoke check"},
        {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
         "sha256": "see ../../Data/manifest.json",
         "role": "PortWatch n_tanker per chokepoint (OOS event-specific X construction)"},
        {"source": "parent_dataset_id:master_block_a_daily",
         "sha256": "see ../../Data/manifest.json",
         "role": "Brent / OVX / VIX daily series for OOS panel assembly"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="exp10_pooled_cross_event",
        inputs=inputs,
        produced_by="code/07_readiness/exp10_pooled_cross_event.py",
        pap_version="exploratory",
        seed=SEED,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
