"""
Audit: cross-check wild_cluster.py against (a) wildboottest package
(MacKinnon-Webb-Roodman implementation), (b) a null-DGP simulation, and
(c) a from-scratch restricted variant (CGM 2008 WCR).

Context. In the prior session, code/07_readiness/wild_cluster.py produced
wild-cluster t-stats that nearly match HC1 t-stats for the real Phase 3
cross-section. For J=9 this is mechanically expected (J=N collapses
cluster-robust SE to HC1, and Webb-6 sign-flip with J=N approximates
HC1 inference) — but the result deserves verification before becoming
the headline inference of the paper.

This script does NOT modify wild_cluster.py or the Phase 3 artifacts; it
appends an audit appendix to PHASE3_REAL.md via a separate writer.

Outputs (stdout for the session log; CSV summary for the report):
    code/08_cross_commodity/outputs/audit_wild_cluster_real.csv
    code/08_cross_commodity/outputs/audit_wild_cluster_null_sim.csv
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
sys.path.insert(0, str(REPO / "code" / "08_cross_commodity"))
sys.path.insert(0, str(REPO / "code" / "utils"))

from wild_cluster import (  # noqa: E402
    WEBB_WEIGHTS,
    cluster_robust_se,
    wild_cluster_bootstrap,
)
from lineage import write_lineage_header  # noqa: E402
from exposure_shares_real import build_shares_real  # noqa: E402
from estimate_real import (  # noqa: E402
    event_window_dlog, load_X_t_event_mean, commodity_path, DEF_COLS,
)

OUT = REPO / "code" / "08_cross_commodity" / "outputs"
SEED = 20260501
B = 10_000      # bootstrap draws on the real panel (matches Phase 3)
B_SIM = 999     # inner-bootstrap draws inside the null simulation (B=999 standard for size sims)
N_SIM = 1_000   # null-DGP simulation reps


def fit_ols(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    return coef, resid


def hc1_se(X: np.ndarray, resid: np.ndarray) -> np.ndarray:
    """White-Eicker HC1 SE."""
    n, k = X.shape
    XtX_inv = np.linalg.pinv(X.T @ X)
    S = X.T @ np.diag(resid**2) @ X
    cov = (n / max(n - k, 1)) * XtX_inv @ S @ XtX_inv
    return np.sqrt(np.maximum(np.diag(cov), 0.0))


def wild_cluster_restricted(X: np.ndarray, y: np.ndarray, x_col_idx: int,
                            clusters: np.ndarray, n_boot: int,
                            rng: np.random.Generator) -> dict:
    """CGM 2008 WCR — restricted wild cluster bootstrap, Webb-6 weights.

    Impose H0: β_{x_col_idx} = 0, refit the restricted model, then
    bootstrap from the restricted residuals. The null-DGP form is
    y* = X_restricted · β_restricted + w · ê_restricted.
    """
    n, k = X.shape
    keep = [i for i in range(k) if i != x_col_idx]
    X_r = X[:, keep]
    coef_r, *_ = np.linalg.lstsq(X_r, y, rcond=None)
    resid_r = y - X_r @ coef_r
    fitted_r = X_r @ coef_r

    # Observed (unrestricted) statistic
    coef_u, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid_u = y - X @ coef_u
    se_u_full, _ = cluster_robust_se(X, resid_u, clusters)
    se_obs = float(se_u_full[x_col_idx])
    beta_obs = float(coef_u[x_col_idx])
    t_obs = beta_obs / se_obs if se_obs > 0 else float("nan")

    unique_clusters = list(np.unique(clusters))
    G = len(unique_clusters)
    XtX_inv = np.linalg.pinv(X.T @ X)
    t_b_arr = np.empty(n_boot)
    beta_b_arr = np.empty(n_boot)

    for b in range(n_boot):
        weights = rng.choice(WEBB_WEIGHTS, size=G, replace=True)
        eps_b = np.empty(n)
        for c_idx, c in enumerate(unique_clusters):
            eps_b[clusters == c] = resid_r[clusters == c] * weights[c_idx]
        y_b = fitted_r + eps_b
        coef_b = XtX_inv @ (X.T @ y_b)
        beta_b = float(coef_b[x_col_idx])
        resid_b = y_b - X @ coef_b
        se_b_full, _ = cluster_robust_se(X, resid_b, clusters)
        se_b = float(se_b_full[x_col_idx])
        t_b = beta_b / se_b if se_b > 0 else 0.0   # null-centred (β = 0 imposed)
        beta_b_arr[b] = beta_b
        t_b_arr[b] = t_b

    p_wild = float(np.mean(np.abs(t_b_arr) >= abs(t_obs)))
    # WCR doesn't naturally give a percentile CI on β; report the bootstrap-t inverted CI
    t_lo = float(np.percentile(t_b_arr, 2.5))
    t_hi = float(np.percentile(t_b_arr, 97.5))
    se_wild_t = float(np.std(t_b_arr, ddof=1))
    return {
        "beta_obs": beta_obs,
        "t_obs": t_obs,
        "se_clusterRobust_obs": se_obs,
        "p_wild_restricted": p_wild,
        "t_b_pctile_lo": t_lo,
        "t_b_pctile_hi": t_hi,
        "se_wild_t_restricted": se_wild_t,
        "n_boot": n_boot,
        "G": G,
    }


def wildboottest_external(X: np.ndarray, y: np.ndarray, x_col_idx: int,
                          clusters: np.ndarray, n_boot: int, seed: int) -> dict | None:
    """External cross-check via wildboottest package (Roodman 2019; MacKinnon-Webb)."""
    try:
        import statsmodels.api as sm
        from wildboottest.wildboottest import wildboottest as wbt
    except Exception as e:
        return {"error": f"wildboottest unavailable: {e}"}

    # wildboottest needs an unfit OLS model object
    ols = sm.OLS(y, X)
    df = wbt(model=ols, B=n_boot, cluster=clusters,
             param=f"x{x_col_idx}", weights_type="webb",
             impose_null=True, bootstrap_type="11",
             seed=seed, show=False, parallel=False)
    return {"df": df}


def run_real_panel() -> None:
    """Apply WCU (agent), WCR (audit), HC1, wildboottest-external to the real panel."""
    rng = np.random.default_rng(SEED)
    shares = build_shares_real()
    X_t = load_X_t_event_mean()
    rows = []
    for _, r in shares.iterrows():
        pre, ev, dl = event_window_dlog(commodity_path(r["dataset_id"]))
        rows.append({"commodity": r["commodity"], "dlog": dl,
                     **{c: r[c] for c in DEF_COLS}})
    panel = pd.DataFrame(rows)
    y = panel["dlog"].values.astype(float)
    clusters = np.arange(len(panel))

    summary = []
    for c in DEF_COLS:
        s = panel[c].values.astype(float)
        reg = s * X_t
        X = np.column_stack([np.ones(len(panel)), reg])

        coef, resid = fit_ols(X, y)
        beta = float(coef[1])

        # HC1
        se_hc1 = float(hc1_se(X, resid)[1])
        t_hc1 = beta / se_hc1

        # CR1 (= HC1 with G=N small-G adj)
        se_cr1 = float(cluster_robust_se(X, resid, clusters)[0][1])
        t_cr1 = beta / se_cr1

        # WCU (agent's implementation)
        rng_wcu = np.random.default_rng(SEED)
        wcu = wild_cluster_bootstrap(X, y, coef, resid, clusters, 1, B, rng_wcu)

        # WCR (restricted, written for this audit)
        rng_wcr = np.random.default_rng(SEED)
        wcr = wild_cluster_restricted(X, y, 1, clusters, B, rng_wcr)

        # External
        ext = wildboottest_external(X, y, 1, clusters, B, SEED)
        if ext and "df" in ext:
            df = ext["df"]
            try:
                ext_t = float(df["statistic"].iloc[0])
                ext_p = float(df["p-value"].iloc[0])
            except Exception:
                ext_t = float("nan"); ext_p = float("nan")
        else:
            ext_t = float("nan"); ext_p = float("nan")

        summary.append({
            "definition": c,
            "beta": beta,
            "se_hc1": se_hc1, "t_hc1": t_hc1,
            "se_cr1": se_cr1, "t_cr1": t_cr1,
            "se_wcu_agent": wcu["se_wild"], "t_wcu_agent": wcu["t_wild"], "p_wcu_agent": wcu["p_wild"],
            "p_wcr_audit": wcr["p_wild_restricted"],
            "t_wildboottest": ext_t, "p_wildboottest": ext_p,
        })
        print(f"\n=== {c} ===")
        print(f"  β = {beta:+.4f}")
        print(f"  HC1                  SE={se_hc1:.4f}  t={t_hc1:+.3f}")
        print(f"  CR1 (cluster=N)      SE={se_cr1:.4f}  t={t_cr1:+.3f}")
        print(f"  WCU (agent)          SE={wcu['se_wild']:.4f}  t={wcu['t_wild']:+.3f}  p={wcu['p_wild']:.4f}")
        print(f"  WCR (restricted)     p={wcr['p_wild_restricted']:.4f}  (t_b 95%CI [{wcr['t_b_pctile_lo']:+.3f},{wcr['t_b_pctile_hi']:+.3f}])")
        print(f"  wildboottest extern  t={ext_t:+.3f}  p={ext_p:.4f}")

    df = pd.DataFrame(summary)
    out_csv = OUT / "audit_wild_cluster_real.csv"
    df.to_csv(out_csv, index=False)
    write_lineage_header(
        artifact_path=out_csv,
        artifact_id="flagship_audit_wild_cluster_real",
        inputs=[
            {"source": "upstream_artifact_id:flagship_real_cross_section_table",
             "sha256": "see manifest (committed caa933f)",
             "role": "panel (β/s/X) used in 4-way SE comparison"},
            {"source": "upstream_artifact_id:flagship_exposure_shares_real",
             "sha256": "see manifest (committed bc19974)",
             "role": "s_c for each of 3 definitions"},
        ],
        produced_by="code/scripts/audit_wild_cluster.py",
        pap_version="exploratory",
        seed=SEED,
    )
    print(f"\nwrote {out_csv}")


def run_null_simulation() -> None:
    """Calibrate residual scale to the real Phase 3 panel; simulate β=0 datasets; report agent's WCU rejection rate."""
    rng = np.random.default_rng(SEED + 1)
    shares = build_shares_real()
    X_t = load_X_t_event_mean()
    rows = []
    for _, r in shares.iterrows():
        _, _, dl = event_window_dlog(commodity_path(r["dataset_id"]))
        rows.append({"commodity": r["commodity"], "dlog": dl,
                     **{c: r[c] for c in DEF_COLS}})
    panel = pd.DataFrame(rows)
    y_real = panel["dlog"].values.astype(float)
    s = panel["s_consumption"].values.astype(float)
    reg = s * X_t
    X = np.column_stack([np.ones(len(panel)), reg])

    # Calibrate residual scale to the real null-residuals (β=0 imposed):
    # use residuals from regressing y on the intercept only as the null DGP residual scale.
    resid_null = y_real - y_real.mean()
    sigma = float(np.std(resid_null, ddof=1))
    clusters = np.arange(len(panel))

    rej_hc1 = 0
    rej_wcu = 0
    rej_wcr = 0
    t_obs_list = []
    print(f"\nNull simulation: N_SIM={N_SIM}, N=9, β=0, σ={sigma:.4f}, B={B}")
    t0 = time.time()
    for s_idx in range(N_SIM):
        y_b = y_real.mean() + rng.normal(0, sigma, size=9)
        coef_b, *_ = np.linalg.lstsq(X, y_b, rcond=None)
        beta_b = float(coef_b[1])
        resid_b = y_b - X @ coef_b
        se_hc1_b = float(hc1_se(X, resid_b)[1])
        t_hc1_b = beta_b / se_hc1_b
        t_obs_list.append(t_hc1_b)
        # 5% two-sided rejection on |t| > z_{0.975} ≈ 1.96 (asymptotic)
        if abs(t_hc1_b) > 1.96:
            rej_hc1 += 1
        # WCU rejection: agent bootstrap p < 0.05
        rng_b = np.random.default_rng(SEED + 100 + s_idx)
        wcu = wild_cluster_bootstrap(X, y_b, coef_b, resid_b, clusters, 1, B_SIM, rng_b)
        if wcu["p_wild"] < 0.05:
            rej_wcu += 1
        # WCR rejection
        rng_b2 = np.random.default_rng(SEED + 200 + s_idx)
        wcr = wild_cluster_restricted(X, y_b, 1, clusters, B_SIM, rng_b2)
        if wcr["p_wild_restricted"] < 0.05:
            rej_wcr += 1
        if (s_idx + 1) % 100 == 0:
            print(f"  sim {s_idx+1}/{N_SIM}  elapsed={time.time()-t0:.0f}s  "
                  f"running: HC1={rej_hc1/(s_idx+1):.3f}  WCU={rej_wcu/(s_idx+1):.3f}  WCR={rej_wcr/(s_idx+1):.3f}")

    out = pd.DataFrame([{
        "method": "HC1 (|t|>1.96)", "n_sim": N_SIM, "rej_rate": rej_hc1 / N_SIM, "nominal": 0.05,
    }, {
        "method": "WCU agent (p<0.05)", "n_sim": N_SIM, "rej_rate": rej_wcu / N_SIM, "nominal": 0.05,
    }, {
        "method": "WCR restricted (p<0.05)", "n_sim": N_SIM, "rej_rate": rej_wcr / N_SIM, "nominal": 0.05,
    }])
    out_csv = OUT / "audit_wild_cluster_null_sim.csv"
    out.to_csv(out_csv, index=False)
    write_lineage_header(
        artifact_path=out_csv,
        artifact_id="flagship_audit_wild_cluster_null_sim",
        inputs=[
            {"source": "upstream_artifact_id:flagship_real_cross_section_table",
             "sha256": "see manifest (committed caa933f)",
             "role": "y-mean and residual scale calibration for null DGP"},
        ],
        produced_by="code/scripts/audit_wild_cluster.py",
        pap_version="exploratory",
        seed=SEED,
    )
    print(f"\nNull simulation complete in {time.time()-t0:.0f}s")
    print(out.to_string(index=False))
    print(f"\nwrote {out_csv}")


def main() -> int:
    print("=" * 72)
    print("Wild-cluster bootstrap audit — code/scripts/audit_wild_cluster.py")
    print("=" * 72)
    print(f"Bootstrap draws B = {B}; null simulation reps = {N_SIM}; seed = {SEED}")
    run_real_panel()
    run_null_simulation()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
