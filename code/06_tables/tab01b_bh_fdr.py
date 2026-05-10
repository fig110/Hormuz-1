"""
Table 1b — Benjamini-Hochberg FDR companion to Table 1, K=24 visible family.

Layout: 6 outcome rows × 4 horizon columns {h=0, 1, 3, 5}. Each cell
shows `p_unadj / p_bh_adj`. Cells where the BH-FDR conclusion at
α=0.05 differs from the unadjusted parametric conclusion are bolded
(unadj rejects but BH does not, in this dataset).

Caption acknowledges the FWER attempts (RW step-down K=66 and K=24
both reject 0 at α=0.10; Bonferroni-Holm rejects 0 at α=0.10) and
reports BH-FDR as the most informative correction available in this
T_eff regime.

References:
  Benjamini & Hochberg (1995), JRSS-B 57(1), 289-300 — BH-FDR.
  Romano & Wolf (2005), Econometrica 73(4), 1237-1282 — bootstrap RW.

Input:  results/exploratory/readiness/exp9d_bh_fdr.parquet
Output: results/exploratory/tables/tab1b_lp_iv_family_b_bh_fdr.tex
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN = REPO / "results" / "exploratory" / "readiness" / "exp9d_bh_fdr.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab1b_lp_iv_family_b_bh_fdr.tex"

OUTCOMES_ORDER = [
    ("brent_fred",     "Brent (\\%)"),
    ("ovx",            "OVX (pts)"),
    ("vix",            "VIX (pts)"),
    ("move_close",     "MOVE (pts)"),
    ("stoxx600_close", "STOXX 600 (\\%)"),
    ("eurusd",         "EUR/USD (\\%)"),
]
DISPLAY_HORIZONS = [0, 1, 3, 5]


def fmt_p(p: float) -> str:
    if pd.isna(p):
        return "---"
    if p < 0.001:
        return r"$<$0.001"
    return f"{p:.3f}"


def fmt_cell(p_unadj: float, p_bh: float, conclusion_changed: bool) -> str:
    text = f"{fmt_p(p_unadj)} / {fmt_p(p_bh)}"
    if conclusion_changed:
        return r"\textbf{" + text + "}"
    return text


def main() -> int:
    df = pd.read_parquet(IN)
    print(f"Read {IN.relative_to(REPO)}: {len(df)} rows")

    n_total = len(df)
    n_unadj_05 = int(df["rejected_unadj_05"].sum())
    n_unadj_10 = int(df["rejected_unadj_10"].sum())
    n_holm_05 = int(df["rejected_holm_05"].sum())
    n_holm_10 = int(df["rejected_holm_10"].sum())
    n_bh_05 = int(df["rejected_bh_05"].sum())
    n_bh_10 = int(df["rejected_bh_10"].sum())
    df["changed_05"] = df["rejected_unadj_05"] != df["rejected_bh_05"]

    lines: list[str] = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering")
    lines.append(r"\small")
    ncols = len(DISPLAY_HORIZONS)
    col_spec = "l" + "r" * ncols
    lines.append(r"\begin{tabular}{" + col_spec + r"}")
    lines.append(r"\toprule")
    horizon_strs = [f"$h={h}$" for h in DISPLAY_HORIZONS]
    lines.append("Outcome & " + " & ".join(horizon_strs) + r" \\")
    lines.append(r"\midrule")

    for outcome, label in OUTCOMES_ORDER:
        sub = df[df["outcome"] == outcome]
        cells = [label]
        for h in DISPLAY_HORIZONS:
            r = sub[sub["horizon"] == h]
            if len(r) == 0:
                cells.append("---")
            else:
                row = r.iloc[0]
                cells.append(fmt_cell(
                    float(row["p_unadj"]),
                    float(row["p_bh_adj"]),
                    bool(row["changed_05"]),
                ))
        lines.append(" & ".join(cells) + r" \\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{Multiple-testing-corrected $p$-values for the displayed Family~B")
    lines.append(r"coefficients of Table~\ref{tab:lp_short}. Each cell shows the parametric")
    lines.append(r"two-sided $p$-value (unadjusted, left) and the Benjamini-Hochberg FDR-adjusted")
    lines.append(r"$p$-value (right) for the family of $K = 24$ cells (six outcomes $\times$ four")
    lines.append(r"displayed horizons $h \in \{0,1,3,5\}$).")
    lines.append(rf"At $\alpha = 0.05$, BH-FDR rejects {n_bh_05} of {n_total} cells "
                 rf"(versus {n_unadj_05} unadjusted); at $\alpha = 0.10$, "
                 rf"{n_bh_10} of {n_total} (versus {n_unadj_10}).")
    lines.append(rf"Cells where the BH-FDR $\alpha = 0.05$ conclusion differs from the unadjusted")
    lines.append(rf"parametric conclusion are bolded.")
    lines.append(r"Family-wise error rate corrections (Romano-Wolf step-down with bootstrap, "
                 r"see \citet{romano_wolf_2005}; Bonferroni-Holm) reject zero hypotheses at "
                 rf"$\alpha = 0.10$ in this sample regime ({n_holm_10}/{n_total} for Holm; "
                 r"see Sessions~2.5--2.6 methodological record); we report BH-FDR adjusted "
                 r"$p$-values \citep{benjamini_hochberg_1995} as the most informative")
    lines.append(r"multiple-testing correction available.}")
    lines.append(r"\label{tab:lp_iv_bh_fdr_companion}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab1b_lp_iv_family_b_bh_fdr",
        inputs=[
            {"source": "upstream_artifact_id:exp9d_bh_fdr_visible_family",
             "sha256": "see results/exploratory/readiness/exp9d_bh_fdr.parquet.lineage.yaml",
             "role": "Per-cell unadj, Holm, and BH-FDR p-values + rejection booleans"},
        ],
        produced_by="code/06_tables/tab01b_bh_fdr.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
