"""
Table 6 (Appendix) — HAC bandwidth sensitivity, Brent h=1.

Rows: three BW rules (h+1 baseline, h+2, ⌈2√T⌉=25).
Columns: β̂, SE, t-statistic, 95% CI.
Input:  results/exploratory/readiness/exp4_hac_bandwidth.parquet
Output: results/exploratory/tables/tab6_hac_bandwidth.tex
"""
import sys
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN  = REPO / "results" / "exploratory" / "readiness" / "exp4_hac_bandwidth.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab6_hac_bandwidth.tex"

BW_RULES = [
    ("h_plus_1",   r"$h+1$ (baseline)"),
    ("h_plus_2",   r"$h+2$"),
    ("two_sqrt_T", r"$\lceil 2\sqrt{T}\rceil = 25$"),
]


def main() -> int:
    df = pd.read_parquet(IN)
    sub = df[(df["ok"] == True) & (df["outcome"] == "brent_fred") &
             (df["horizon"] == 1)].copy()

    lines = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering\small")
    lines.append(r"\begin{tabular}{lrrrr}")
    lines.append(r"\toprule")
    lines.append(r"BW rule & $\hat{\beta}$ & SE & $t$ & 95\% CI \\")
    lines.append(r"\midrule")

    for rule_key, rule_label in BW_RULES:
        row = sub[sub["bw_rule"] == rule_key]
        if len(row) == 0:
            continue
        r = row.iloc[0]
        b, se, t = float(r["beta_hat"]), float(r["hac_se"]), float(r["t_stat"])
        lo, hi = float(r["ci95_lo"]), float(r["ci95_hi"])
        sig = "**" if abs(t) >= 1.96 else ""
        lines.append(
            f"{rule_label} & ${b:+.3f}${sig} & ${se:.3f}$ & ${t:+.2f}$ & "
            f"$[{lo:+.3f},\\;{hi:+.3f}]$ \\\\"
        )

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{HAC bandwidth sensitivity for Brent $h=1$ coefficient.")
    lines.append(r"$\hat{\beta}$ is the LP-OLS estimate; only the standard error changes across")
    lines.append(r"bandwidth rules. Baseline BW $= h+1$ delivers the most conservative SE.")
    lines.append(r"$T \approx 76$ observations (Family B event-window sample).")
    lines.append(r"** $p < 0.05$.}")
    lines.append(r"\label{tab:hac_bw}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab6_hac_bandwidth",
        inputs=[{"source": "upstream_artifact_id:exp4_hac_bandwidth",
                 "sha256": "see_lineage_sidecar",
                 "role": "Brent h=1 β̂ and SE under three HAC bandwidth rules"}],
        produced_by="code/06_tables/tab06_hac_bandwidth.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
