"""
Table 6 (Appendix) — HAC bandwidth and block-bootstrap inference, Brent h=1.

Six rows for Brent h=1:
  Top group  — three HAC bandwidth rules (h+1 baseline, h+2, ⌈2√T⌉=25).
  Bottom group — three moving-block pair-bootstrap rules (L=5, L=10, L=20).
The point estimate $\\hat{\\beta}$ is identical across all rows by construction;
only the standard error and 95% CI columns differ.

Bootstrap CIs are reported as percentile intervals
[β̂_b^{2.5%}, β̂_b^{97.5%}] (not the normal approximation).
Reference: Politis & White (2004), Econometric Reviews 23(1), 53-70.

Inputs:
  results/exploratory/readiness/exp4_hac_bandwidth.parquet (HAC rows)
  results/exploratory/readiness/exp8b_block_bootstrap_regmat.parquet (bootstrap rows,
      filtered to outcome=brent_fred, horizon=1, x_variant=X_PortWatch_tanker)
Output:
  results/exploratory/tables/tab6_hac_bandwidth.tex
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN_HAC  = REPO / "results" / "exploratory" / "readiness" / "exp4_hac_bandwidth.parquet"
IN_BOOT = REPO / "results" / "exploratory" / "readiness" / "exp8b_block_bootstrap_regmat.parquet"
OUT     = REPO / "results" / "exploratory" / "tables" / "tab6_hac_bandwidth.tex"

HAC_RULES = [
    ("h_plus_1",   r"HAC, $h+1$ (baseline)"),
    ("h_plus_2",   r"HAC, $h+2$"),
    ("two_sqrt_T", r"HAC, $\lceil 2\sqrt{T}\rceil = 25$"),
]
BOOT_LENGTHS = [
    (5,  r"Block bootstrap, $L = 5$"),
    (10, r"Block bootstrap, $L = 10$ (headline)"),
    (20, r"Block bootstrap, $L = 20$"),
]


def fmt_row(label: str, beta: float, se: float, t: float,
            lo: float, hi: float, sig_at_05: bool) -> str:
    sig = "**" if sig_at_05 else ""
    return (f"{label} & ${beta:+.3f}${sig} & ${se:.3f}$ & ${t:+.2f}$ & "
            f"$[{lo:+.3f},\\;{hi:+.3f}]$ \\\\")


def main() -> int:
    hac = pd.read_parquet(IN_HAC)
    hac = hac[(hac["ok"] == True) & (hac["outcome"] == "brent_fred") &
              (hac["horizon"] == 1)].copy()

    boot = pd.read_parquet(IN_BOOT)
    boot = boot[(boot["outcome"] == "brent_fred") & (boot["horizon"] == 1) &
                (boot["x_variant"] == "X_PortWatch_tanker")].copy()

    # Point estimate from the HAC h+1 row (identical across all bootstrap and
    # HAC rows by construction; the bootstrap only affects SE / CI columns).
    beta_obs = float(hac[hac["bw_rule"] == "h_plus_1"].iloc[0]["beta_hat"])

    lines: list[str] = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering\small")
    lines.append(r"\begin{tabular}{lrrrr}")
    lines.append(r"\toprule")
    lines.append(r"Inference rule & $\hat{\beta}$ & SE & $t$ & 95\% CI \\")
    lines.append(r"\midrule")

    # HAC rows (top group)
    for rule_key, rule_label in HAC_RULES:
        row = hac[hac["bw_rule"] == rule_key]
        if len(row) == 0:
            continue
        r = row.iloc[0]
        b, se, t = float(r["beta_hat"]), float(r["hac_se"]), float(r["t_stat"])
        lo, hi = float(r["ci95_lo"]), float(r["ci95_hi"])
        sig = abs(t) >= 1.96
        lines.append(fmt_row(rule_label, b, se, t, lo, hi, sig))

    # Bootstrap rows (bottom group, after midrule)
    lines.append(r"\midrule")
    for L, L_label in BOOT_LENGTHS:
        sub = boot[boot["block_length"] == L]
        if len(sub) == 0:
            continue
        b_vals = sub["beta_hat_b"].dropna().values
        if len(b_vals) < 100:
            continue
        se_boot = float(np.std(b_vals, ddof=1))
        t_boot = beta_obs / se_boot if se_boot > 0 else float("nan")
        lo_pct = float(np.percentile(b_vals, 2.5))
        hi_pct = float(np.percentile(b_vals, 97.5))
        # Significance flag: percentile 95% CI excludes zero.
        sig = (lo_pct > 0.0) or (hi_pct < 0.0)
        lines.append(fmt_row(L_label, beta_obs, se_boot, t_boot, lo_pct, hi_pct, sig))

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{HAC bandwidth and block-bootstrap inference for the Brent $h=1$ coefficient.")
    lines.append(r"$\hat{\beta}$ is the LP-OLS estimate; only the standard error and 95\% CI")
    lines.append(r"columns change across inference rules.")
    lines.append(r"HAC rows use the parametric Newey-West sandwich at three bandwidth rules.")
    lines.append(r"Block-bootstrap rows resample blocks of post-feature-construction regression-matrix")
    lines.append(r"rows \citep{politis_white_2004} with 1{,}000 replicates per block length;")
    lines.append(r"the SE is the standard deviation of $\hat{\beta}_b$ across replicates and")
    lines.append(r"the 95\% CI is the percentile interval $[\hat{\beta}_b^{2.5\%},\;\hat{\beta}_b^{97.5\%}]$")
    lines.append(r"(not a normal-approximation interval).")
    lines.append(r"$T \approx 76$ HAC observations; $T_{\text{eff}} = 92$ regression-matrix rows for the bootstrap.")
    lines.append(r"** $p < 0.05$ (HAC rows) or 95\% percentile CI excludes zero (bootstrap rows).}")
    lines.append(r"\label{tab:hac_bw}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")
    print(tex)

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab6_hac_bandwidth",
        inputs=[
            {"source": "upstream_artifact_id:exp4_hac_bandwidth",
             "sha256": "see results/exploratory/readiness/exp4_hac_bandwidth.parquet.lineage.yaml",
             "role": "Brent h=1 β̂ and SE under three HAC bandwidth rules"},
            {"source": "upstream_artifact_id:exp8b_block_bootstrap_regmat_distribution",
             "sha256": "see results/exploratory/readiness/exp8b_block_bootstrap_regmat.parquet.lineage.yaml",
             "role": "Brent h=1 X_PortWatch_tanker bootstrap β̂ distribution at L=5, 10, 20"},
        ],
        produced_by="code/06_tables/tab06_hac_bandwidth.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
