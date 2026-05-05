"""
Method (b) Bayesian LP with Minnesota priors per Amendment 1 §1.2(b).

Pure-Python implementation (no Stan; per Amendment 2 §2.3 Decision 4
reproducibility argument). Conjugate Normal-Inverse-Gamma prior on the
lag-coefficients, Minnesota-style shrinkage with three λ ∈ {0.05, 0.10,
0.20} per Session 3.95(d)#7 / Amendment 1 §1.2(b).

For each country and each horizon h ∈ {0, 1, 2, ..., H_max}, the
projection is:
    y_{c,t+h}  =  α^(h)_c + Σ_{k=1..P} φ^(h)_k · y_{c,t-k} + β^(h) · D_{post,t} + ε

where D_{post,t} = 1 if t ≥ 2026-02-28 (Hormuz event), 0 otherwise. β^(h)
is the post-event response at horizon h. Minnesota priors shrink φ^(h)_k
toward random-walk / persistence baseline; β^(h) gets a flat (or weakly
informative) prior so the data drive its posterior.

Pre-event sample requirement: ≥36 monthly obs per country (Session 3.95
d#3). Countries below the threshold are dropped with a log entry.

Synthetic recovery (Amendment 1 §1.6 implementation checkpoint):
  generate synthetic country panel with known IRF; fit Method (b);
  confirm posterior coverage of true IRF at 90% credible interval ≥ 80%
  across simulation draws.

Real-data: 12-EU IPI panel (1 post-event obs at 2026-03), HICP panel
(zero post-event obs — Eurostat unpublished).

Output: results/exploratory/method_b_bayes_lp/posterior_irfs.parquet
        Columns: geo, outcome, horizon, lambda, posterior_mean,
                 ci68_lo, ci68_hi, ci90_lo, ci90_hi

Run: python3 code/03_estimate/method_b_bayes_lp/run_method_b.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
IPI_PARQUET = PARENT_DATA / "processed" / "master_block_b_ipi_panel.parquet"
HICP_PARQUET = REPO / "data" / "processed" / "hicp_panel_extended.parquet"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

OUT_DIR = REPO / "results" / "exploratory" / "method_b_bayes_lp"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PARQUET = OUT_DIR / "posterior_irfs.parquet"

EVENT_MONTH = pd.Timestamp("2026-02-28") + pd.offsets.MonthEnd(0)
PRE_EVENT_MIN = 36  # Session 3.95(d)#3
P_LAGS = 6          # AR lag length for the local projection
H_MAX = 6           # horizons 0..6 months
LAMBDAS = [0.05, 0.10, 0.20]
SEED = 20260501


def parent_sha256(parent_id: str) -> str:
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256", "parent_no_sha")
    return "parent_id_not_found"


def minnesota_prior(P: int, lam: float, sigma2_y: float) -> tuple[np.ndarray, np.ndarray]:
    """Minnesota prior on (intercept, φ_1, …, φ_P, β):
    - φ_1 mean 1, φ_k mean 0 for k≥2 (random-walk baseline)
    - φ_k variance shrinks with lag: (lam/k)^2
    - intercept and β: weakly informative (large variance)

    Returns (mean_vec, prec_vec) where prec_vec is the prior precision
    (inverse variance) per coefficient.
    """
    mean = np.zeros(P + 2)  # [intercept, φ_1, …, φ_P, β]
    mean[1] = 1.0  # random-walk first lag
    prec = np.zeros(P + 2)
    prec[0] = 0.001              # intercept — diffuse
    for k in range(1, P + 1):
        prec[k] = (k / lam) ** 2 / sigma2_y
    prec[-1] = 0.001             # β — diffuse (data drives)
    return mean, prec


def fit_local_projection(y: np.ndarray, D_post: np.ndarray, h: int,
                          P: int, lam: float, rng: np.random.Generator) -> dict:
    """Fit a single horizon h Bayesian LP with Minnesota priors.

    y is the country's monthly outcome series; D_post is the event
    indicator. Returns posterior mean and 68/90 CI of β^(h).
    """
    n = len(y)
    if n < P + h + 1:
        return {"posterior_mean": np.nan, "ci68_lo": np.nan, "ci68_hi": np.nan,
                "ci90_lo": np.nan, "ci90_hi": np.nan, "n_obs": n, "ok": False}
    # Build design matrix
    rows = []
    yh = []
    for t in range(P, n - h):
        x = [1.0] + [y[t - k] for k in range(1, P + 1)] + [D_post[t]]
        rows.append(x)
        yh.append(y[t + h])
    X = np.array(rows)
    yh = np.array(yh)
    if len(yh) < P + 4:
        return {"posterior_mean": np.nan, "ci68_lo": np.nan, "ci68_hi": np.nan,
                "ci90_lo": np.nan, "ci90_hi": np.nan, "n_obs": n, "ok": False}

    # Empirical-Bayes Minnesota
    sigma2_y = float(np.var(y))
    prior_mean, prior_prec = minnesota_prior(P, lam, sigma2_y)
    # Posterior under conjugate normal-IG with known noise variance σ²_post
    sigma2_post = sigma2_y  # plug-in
    XtX = X.T @ X / sigma2_post
    Xty = X.T @ yh / sigma2_post
    post_prec = XtX + np.diag(prior_prec)
    post_cov = np.linalg.inv(post_prec)
    post_mean = post_cov @ (Xty + prior_prec * prior_mean)

    # β^(h) is the last coefficient
    beta_post_mean = float(post_mean[-1])
    beta_post_var = float(post_cov[-1, -1])
    beta_post_se = float(np.sqrt(max(beta_post_var, 0.0)))

    # 68% / 90% credible intervals (normal approximation)
    z68 = 0.9944579  # ~Phi^{-1}(0.84) for 68% interval
    z90 = 1.6448536  # 90% interval
    return {
        "posterior_mean": beta_post_mean,
        "ci68_lo": beta_post_mean - z68 * beta_post_se,
        "ci68_hi": beta_post_mean + z68 * beta_post_se,
        "ci90_lo": beta_post_mean - z90 * beta_post_se,
        "ci90_hi": beta_post_mean + z90 * beta_post_se,
        "n_obs": n, "ok": True,
    }


def synthetic_recovery_check(rng: np.random.Generator) -> dict:
    """Generate panel with known IRF; confirm 90% CI covers truth ≥80% of draws."""
    n_sims = 200
    n_months = 60
    P = P_LAGS
    h = 1
    beta_true = 0.5
    coverage_count = 0
    for _ in range(n_sims):
        # AR(1) y with persistence φ=0.5 + post-event jump
        y = np.zeros(n_months)
        for t in range(1, n_months):
            shock = rng.normal(0, 1.0)
            post_jump = beta_true if t >= n_months - 5 else 0.0
            y[t] = 0.5 * y[t - 1] + post_jump + shock
        D = np.where(np.arange(n_months) >= n_months - 5, 1.0, 0.0)
        r = fit_local_projection(y, D, h, P, lam=0.10, rng=rng)
        if not r["ok"]:
            continue
        if r["ci90_lo"] <= beta_true <= r["ci90_hi"]:
            coverage_count += 1
    coverage = coverage_count / n_sims
    return {
        "n_sims": n_sims, "beta_true": beta_true,
        "coverage_at_90": coverage, "pass": bool(coverage >= 0.80),
    }


def main():
    rng = np.random.default_rng(SEED)

    print("=== SYNTHETIC RECOVERY CHECK ===")
    rec = synthetic_recovery_check(rng)
    for k, v in rec.items():
        print(f"  {k}: {v}")
    if not rec["pass"]:
        diag = OUT_DIR / "diagnostic"
        diag.mkdir(exist_ok=True)
        (diag / "synthetic_recovery.json").write_text(json.dumps(rec, indent=2))
        print(f"\nSYNTHETIC RECOVERY FAIL — coverage {rec['coverage_at_90']:.3f} < 0.80.")
        sys.exit(1)
    print("PASS — proceeding to real-data application.\n")

    print("=== REAL DATA ===")
    # Load IPI
    ipi = pd.read_parquet(IPI_PARQUET)
    ipi["month_utc"] = pd.to_datetime(ipi["month_utc"]) + pd.offsets.MonthEnd(0)
    ipi_cm = ipi.groupby(["geo", "month_utc"])["ipi_yoy"].mean().reset_index()

    # Load HICP
    hicp = pd.read_parquet(HICP_PARQUET)
    hicp["month_utc"] = pd.to_datetime(hicp["month_utc"]) + pd.offsets.MonthEnd(0)

    rows = []
    for outcome_name, df_in, ycol in [
        ("ipi_yoy", ipi_cm, "ipi_yoy"),
        ("hicp_yoy", hicp, "hicp_yoy"),
    ]:
        for geo, g in df_in.groupby("geo"):
            g = g.set_index("month_utc")[ycol].dropna().sort_index()
            pre = g[g.index < EVENT_MONTH]
            if len(pre) < PRE_EVENT_MIN:
                print(f"  SKIP {geo} {outcome_name}: pre-event {len(pre)} < {PRE_EVENT_MIN}")
                continue
            D_post = (g.index >= EVENT_MONTH).astype(float)
            for lam in LAMBDAS:
                for h in range(H_MAX + 1):
                    r = fit_local_projection(g.values, D_post, h, P_LAGS, lam, rng)
                    rows.append({
                        "geo": geo, "outcome": outcome_name,
                        "horizon": h, "lambda": lam, **r,
                    })

    out_df = pd.DataFrame(rows)
    out_df.to_parquet(OUT_PARQUET, index=False)
    print(f"\nWrote {OUT_PARQUET.relative_to(REPO)}: {len(out_df)} rows")

    # Summary at λ=0.10 baseline, horizon 0
    summary = out_df[(out_df["lambda"] == 0.10) & (out_df["horizon"] == 0) & out_df["ok"]]
    if len(summary):
        print("\nλ=0.10, h=0 posterior_mean by outcome:")
        print(summary.groupby("outcome")["posterior_mean"].describe().round(4).to_string())

    # Lineage
    inputs = [
        {"source": "parent_dataset_id:eurostat_sts_inpr_m",
         "sha256": parent_sha256("eurostat_sts_inpr_m"),
         "role": "monthly IPI panel (sector-aggregated)"},
        {"source": "this_repo_dataset_id:hicp_panel_extended",
         "sha256": "see_lineage_sidecar_at_data_processed",
         "role": "monthly HICP panel"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="method_b_bayes_lp_posterior_irfs",
        inputs=inputs,
        produced_by="code/03_estimate/method_b_bayes_lp/run_method_b.py",
        pap_version="exploratory",
        seed=SEED,
    )
    _lineage_mod.update_consumed_by("eurostat_sts_inpr_m",
                                    "method_b_bayes_lp_posterior_irfs", scope="parent")


if __name__ == "__main__":
    main()
