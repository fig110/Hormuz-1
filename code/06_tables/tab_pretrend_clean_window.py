"""
Pre-trend clean-window table — six-outcome h=1 LP coefficients on the clean
pre-shock window 2024-09-01 to 2024-11-30.

Input:  results/exploratory/readiness/exp1b_pretrends_clean_window.parquet
Output: results/exploratory/tables/tab_pretrend_clean_window.tex

Fixes Phase 1 Finding 1: the paper's hand-coded table reported β values
that did not match the underlying artifact for OVX, VIX, MOVE, STOXX, and
EUR/USD. This generator regenerates the table directly from the artifact.
"""
import sys
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN  = REPO / "results" / "exploratory" / "readiness" / "exp1b_pretrends_clean_window.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab_pretrend_clean_window.tex"

DISPLAY = [
    ("brent_fred",     r"Brent"),
    ("ovx",            r"OVX"),
    ("vix",            r"VIX"),
    ("move_close",     r"MOVE"),
    ("stoxx600_close", r"STOXX~600"),
    ("eurusd",         r"EUR/USD"),
]


def main() -> int:
    df = pd.read_parquet(IN)
    sub = df[(df["ok"] == True) & (df["horizon"] == 1)].set_index("outcome")

    lines = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering\small")
    lines.append(r"\begin{tabular}{lrr}")
    lines.append(r"\toprule")
    lines.append(r"Outcome & $\hat{\beta}_1$ & $t$-statistic \\")
    lines.append(r"\midrule")

    for key, label in DISPLAY:
        r = sub.loc[key]
        b, t = float(r["beta_hat"]), float(r["t_stat"])
        lines.append(f"{label} & ${b:+.3f}$ & ${t:+.2f}$ \\\\")

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{Clean-window pre-trend test, $h=1$. Sample: 2024-09-01")
    lines.append(r"to 2024-11-30 (approximately 14 months before any transit")
    lines.append(r"deterioration). LP specification matches the Family~B headline")
    lines.append(r"(lagged-level risk controls, 4 own-$y$ lags, 2 own-$X$ lags).")
    lines.append(r"Five of six outcomes are non-significant at the 5\% level;")
    lines.append(r"Brent is a partial exception with $t = +1.73$, discussed in")
    lines.append(r"\S\ref{sec:robust:pretrends}.}")
    lines.append(r"\label{tab:pretrend_clean_window}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines) + "\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab_pretrend_clean_window",
        inputs=[{"source": "upstream_artifact_id:exp1b_pretrends_clean_window",
                 "sha256": "see_lineage_sidecar",
                 "role": "Six-outcome h=1 LP coefficients on clean pre-shock window"}],
        produced_by="code/06_tables/tab_pretrend_clean_window.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
