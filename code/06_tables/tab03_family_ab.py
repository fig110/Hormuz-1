"""
Table 3 — Family A vs Family B LP-IV comparison, LaTeX fragment.

Rows: Brent h=1, OVX h=1, Brent h=3, OVX h=3 (most diagnostically informative).
Columns: Family A β̂ (SE), Family B β̂ (SE), Improvement factor |β̂_B|/|β̂_A|.

Mechanical caption: "Comparison of Family A (full-panel, same-day controls)
and Family B (event-window, lagged controls) LP-IV specifications. Improvement
factor = |β̂_B| / |β̂_A|."

Inputs:
  results/exploratory/daily_lp_iv/hormuz_results_family_a.parquet
  results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet
Output: results/exploratory/tables/tab3_family_a_vs_b.tex
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

FA = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_a.parquet"
FB = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab3_family_a_vs_b.tex"

ROWS = [
    ("brent_fred",  1, "Brent, $h=1$"),
    ("ovx",         1, "OVX, $h=1$"),
    ("brent_fred",  3, "Brent, $h=3$"),
    ("ovx",         3, "OVX, $h=3$"),
]
Z95 = 1.960
X_VAR = "X_PortWatch_tanker"


def fmt_beta(beta, se):
    if se > 0 and abs(beta / se) >= Z95:
        return f"{beta:+.3f}** ({se:.3f})"
    return f"{beta:+.3f} ({se:.3f})"


def main() -> int:
    fa = pd.read_parquet(FA)
    fb = pd.read_parquet(FB)
    fa = fa[(fa["x_variant"] == X_VAR) & fa["ok"]]
    fb = fb[(fb["x_variant"] == X_VAR) & fb["ok"]]

    lines = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering")
    lines.append(r"\small")
    lines.append(r"\begin{tabular}{lrrr}")
    lines.append(r"\toprule")
    lines.append(r"Cell & Family A $\hat{\beta}$ (SE) & Family B $\hat{\beta}$ (SE) & Improvement factor \\")
    lines.append(r"\midrule")

    for outcome, h, label in ROWS:
        ra = fa[(fa["outcome"] == outcome) & (fa["horizon"] == h)]
        rb = fb[(fb["outcome"] == outcome) & (fb["horizon"] == h)]
        if len(rb) == 0:
            lines.append(f"{label} & n/a & --- & --- \\\\")
            continue
        if len(ra) == 0:
            # h=3 is Family B-only (not in Family A horizon set {0,1,2,5,10})
            bb = float(rb.iloc[0]["beta_hat"])
            sb = float(rb.iloc[0]["hac_se"])
            lines.append(f"{label} & n/a$^*$ & {fmt_beta(bb, sb)} & --- \\\\")
            continue
        ba = float(ra.iloc[0]["beta_hat"])
        sa = float(ra.iloc[0]["hac_se"])
        bb = float(rb.iloc[0]["beta_hat"])
        sb = float(rb.iloc[0]["hac_se"])
        imp = abs(bb) / max(abs(ba), 1e-9)
        lines.append(f"{label} & {fmt_beta(ba, sa)} & {fmt_beta(bb, sb)} & {imp:.2f}$\\times$ \\\\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{Comparison of Family A (full-panel 2024-01-01+, same-day risk controls)")
    lines.append(r"and Family B (event-window 2025-12-04+, lagged risk controls) LP-IV specifications,")
    lines.append(r"Hormuz 2026, X$_t$ = PortWatch tanker collapse intensity.")
    lines.append(r"Improvement factor $= |\hat{\beta}_B| / |\hat{\beta}_A|$.")
    lines.append(r"n/a$^*$ = horizon $h=3$ added in Family B (Amendment 8 §8.3); not in Family A horizon set \{0,1,2,5,10\}.")
    lines.append(r"** $p < 0.05$ (HAC Newey-West, bandwidth $h+1$).}")
    lines.append(r"\label{tab:family_ab_comparison}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")
    print(tex)

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab3_family_a_vs_b",
        inputs=[
            {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_a",
             "sha256": "see_lineage_sidecar",
             "role": "Family A LP-IV β̂ and SE"},
            {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
             "sha256": "see_lineage_sidecar",
             "role": "Family B LP-IV β̂ and SE"},
        ],
        produced_by="code/06_tables/tab03_family_ab.py",
        pap_version="exploratory",
        seed=20260501,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
