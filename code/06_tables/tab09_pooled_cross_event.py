"""
Table 9 (Appendix) — Pooled cross-event LP-IV at h=1.

Six outcome rows × four columns: β_pooled with significance stars,
SE_wild (Webb 6-point cluster bootstrap, primary), SE_DK
(Driscoll-Kraay, secondary), n_pooled.

Significance stars policy: ** = p<0.05, * = p<0.10. Two p-values per
cell — one per SE method. The β_pooled column displays stars based on
the WILD-CLUSTER BOOTSTRAP p (the primary inference); the SE_DK column
displays separate stars for the DK p. This makes the divergence between
the two methods visually obvious without burying the secondary
significance in a footnote.

Caption notes:
  - Pooled spec with event FE (Hormuz baseline); G=4 events.
  - Primary inference: wild-cluster bootstrap, Webb (2014) 6-point
    weights, CGM (2008) bootstrap-t.
  - Secondary inference: Driscoll-Kraay (1998) HAC SE bandwidth h+1.
  - G=4 caveat: small-cluster acknowledgement; both SE methods
    reported to allow readers to evaluate robustness.
  - Cross-reference to the per-event Table~\ref{tab:crossevent}.

Input:  results/exploratory/readiness/exp10_pooled_cross_event.parquet
Output: results/exploratory/tables/tab9_pooled_cross_event.tex
"""
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN = REPO / "results" / "exploratory" / "readiness" / "exp10_pooled_cross_event.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab9_pooled_cross_event.tex"

OUTCOMES_ORDER = [
    ("brent_fred",     "Brent (\\%)"),
    ("ovx",            "OVX (pts)"),
    ("vix",            "VIX (pts)"),
    ("move_close",     "MOVE (pts)"),
    ("stoxx600_close", "STOXX 600 (\\%)"),
    ("eurusd",         "EUR/USD (\\%)"),
]


def stars(p: float) -> str:
    if pd.isna(p):
        return ""
    if p < 0.05:
        return "**"
    if p < 0.10:
        return "*"
    return ""


def main() -> int:
    df = pd.read_parquet(IN)
    df = df[df["horizon"] == 1].copy()
    print(f"Read {IN.relative_to(REPO)}: {len(df)} rows at h=1")

    lines: list[str] = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering\small")
    lines.append(r"\begin{tabular}{lrrrrr}")
    lines.append(r"\toprule")
    lines.append(r"Outcome & $\hat{\beta}_{\text{pooled}}$ & SE$_{\text{wild}}$ & "
                 r"SE$_{\text{DK}}$ & $n_{\text{pooled}}$ \\")
    lines.append(r"        &                 & (Webb, $B$=1000)   & "
                 r"($h+1$)        &              \\")
    lines.append(r"\midrule")

    for outcome, label in OUTCOMES_ORDER:
        sub = df[df["outcome"] == outcome]
        if len(sub) == 0:
            continue
        r = sub.iloc[0]
        b = float(r["beta_pooled"])
        se_w = float(r["se_wild_cluster_bootstrap"])
        se_d = float(r["se_driscoll_kraay"])
        p_w = float(r["p_wild_cluster"])
        p_d = float(r["p_dk"])
        n = int(r["n_pooled"])
        s_w = stars(p_w)
        s_d = stars(p_d)
        lines.append(f"{label} & ${b:+.3f}${s_w} & ${se_w:.3f}$ & ${se_d:.3f}${s_d} & ${n}$ \\\\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{Pooled cross-event Family~B regression at $h = 1$.")
    lines.append(r"Per-outcome rows pool the four chokepoint event panels (Hormuz~2026,")
    lines.append(r"Suez~2021, Bab-el-Mandeb~2024, Russia-Ukraine~2022) with event fixed")
    lines.append(r"effects (Hormuz baseline; Suez/BAM/RU-UA as FE dummies). Stars on the")
    lines.append(r"$\hat{\beta}$ column reflect the primary inference (wild-cluster")
    lines.append(r"bootstrap); stars on SE$_{\text{DK}}$ reflect the secondary inference.")
    lines.append(r"Primary inference: wild-cluster bootstrap with Webb~(2014) six-point")
    lines.append(r"weights \citep{webb_2023}, 1{,}000 replicates, Cameron-Gelbach-Miller")
    lines.append(r"\citep{cameron_gelbach_miller_2008} bootstrap-t $p$-value. Secondary")
    lines.append(r"inference: Driscoll-Kraay HAC SE \citep{driscoll_kraay_1998} with")
    lines.append(r"bandwidth $h+1$. With only $G = 4$ clusters, both methods carry")
    lines.append(r"small-cluster caveats; we report both to allow readers to evaluate")
    lines.append(r"robustness to the inference choice. Per-event coefficients are reported")
    lines.append(r"in Table~\ref{tab:crossevent}; the pooled specification complements that")
    lines.append(r"decomposition by providing a single-coefficient summary. ** $p<0.05$, "
                 r"* $p<0.10$.}")
    lines.append(r"\label{tab:pooled_cross_event}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab9_pooled_cross_event",
        inputs=[
            {"source": "upstream_artifact_id:exp10_pooled_cross_event",
             "sha256": "see results/exploratory/readiness/exp10_pooled_cross_event.parquet.lineage.yaml",
             "role": "Pooled cross-event β̂, wild-cluster SE, DK SE, n_pooled at h=1"},
        ],
        produced_by="code/06_tables/tab09_pooled_cross_event.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
