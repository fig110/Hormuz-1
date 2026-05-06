"""
Table 1 — LP-IV results, Family B, Hormuz, LaTeX fragment.

6 outcome rows × 8 horizon columns (h=0,1,3,5,10,15,20,25).
Cells: β̂_h (SE_h) with * p<0.10, ** p<0.05.

Mechanical caption: "Family B LP-IV coefficients β̂_h (HAC standard errors)
across horizons. * p<0.10, ** p<0.05."

Input:  results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet
Output: results/exploratory/tables/tab1_lp_iv_family_b_hormuz.tex
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

RESULTS = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab1_lp_iv_family_b_hormuz.tex"

OUTCOMES_ORDER = [
    ("brent_fred",     "Brent (\\%)"),
    ("ovx",            "OVX (pts)"),
    ("vix",            "VIX (pts)"),
    ("move_close",     "MOVE (pts)"),
    ("stoxx600_close", "STOXX 600 (\\%)"),
    ("eurusd",         "EUR/USD (\\%)"),
]
HORIZONS = [0, 1, 3, 5, 10, 15, 20, 25]
Z90 = 1.645
Z95 = 1.960


def sig_stars(beta: float, se: float) -> str:
    if se <= 0:
        return ""
    t = abs(beta / se)
    if t >= Z95:
        return "**"
    if t >= Z90:
        return "*"
    return ""


def fmt_cell(beta: float, se: float) -> str:
    stars = sig_stars(beta, se)
    return f"{beta:+.3f}{stars} ({se:.3f})"


def main() -> int:
    df = pd.read_parquet(RESULTS)
    df = df[(df["x_variant"] == "X_PortWatch_tanker") & df["ok"]].copy()

    horizon_strs = [f"$h={h}$" for h in HORIZONS]

    lines = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering")
    lines.append(r"\small")
    ncols = len(HORIZONS)
    col_spec = "l" + "r" * ncols
    lines.append(r"\begin{tabular}{" + col_spec + r"}")
    lines.append(r"\toprule")
    lines.append("Outcome & " + " & ".join(horizon_strs) + r" \\")
    lines.append(r"\midrule")

    for outcome, label in OUTCOMES_ORDER:
        sub = df[df["outcome"] == outcome]
        cells = [label]
        for h in HORIZONS:
            r = sub[sub["horizon"] == h]
            if len(r) == 0:
                cells.append("---")
            else:
                row = r.iloc[0]
                cells.append(fmt_cell(float(row["beta_hat"]), float(row["hac_se"])))
        lines.append(" & ".join(cells) + r" \\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{Family B LP-IV coefficients $\hat{\beta}_h$ (HAC standard errors) across")
    lines.append(r"horizons. X$_t$ = PortWatch tanker transit collapse intensity, Hormuz 2026.")
    lines.append(r"Sample: 2025-12-04 to latest. Lagged controls: OVX$_{t-1}$, VIX$_{t-1}$, MOVE$_{t-1}$.")
    lines.append(r"* $p < 0.10$, ** $p < 0.05$ (HAC Newey-West, bandwidth $h+1$).}")
    lines.append(r"\label{tab:lp_iv_family_b}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")
    print(tex)

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab1_lp_iv_family_b_hormuz",
        inputs=[
            {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
             "sha256": "see_lineage_sidecar",
             "role": "Family B LP-IV β̂_h and HAC SE"},
        ],
        produced_by="code/06_tables/tab01_lp_iv_family_b.py",
        pap_version="exploratory",
        seed=20260501,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
