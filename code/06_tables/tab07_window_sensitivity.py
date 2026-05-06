"""
Table 7 (Appendix) — Pre-event window sensitivity, Brent h=1.

Rows: window lengths (30, 45, 60, 90, 120 trading days).
Columns: β̂, SE, t-statistic, 95% CI, N obs.
Input:  results/exploratory/readiness/exp3_window_sensitivity.parquet
Output: results/exploratory/tables/tab7_window_sensitivity.tex
"""
import sys
from pathlib import Path
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

IN  = REPO / "results" / "exploratory" / "readiness" / "exp3_window_sensitivity.parquet"
OUT = REPO / "results" / "exploratory" / "tables" / "tab7_window_sensitivity.tex"

WINDOWS = [30, 45, 60, 90, 120]


def main() -> int:
    df = pd.read_parquet(IN)
    sub = df[(df["ok"] == True) & (df["outcome"] == "brent_fred") &
             (df["horizon"] == 1)].copy()

    lines = []
    lines.append(r"\begin{table}[htbp]")
    lines.append(r"\centering\small")
    lines.append(r"\begin{tabular}{lrrrrr}")
    lines.append(r"\toprule")
    lines.append(r"Pre-event window & $\hat{\beta}$ & SE & $t$ & 95\% CI & $N$ \\")
    lines.append(r"\midrule")

    for w in WINDOWS:
        row = sub[sub["window_days"] == w]
        if len(row) == 0:
            continue
        r = row.iloc[0]
        b, se, t = float(r["beta_hat"]), float(r["hac_se"]), float(r["t_stat"])
        lo, hi = float(r["ci95_lo"]), float(r["ci95_hi"])
        n = int(r["n_obs"])
        sig = "**" if abs(t) >= 1.96 else ""
        baseline_tag = r"$^{\dagger}$" if bool(r["is_baseline"]) else ""
        lines.append(
            f"{w} days{baseline_tag} & ${b:+.3f}${sig} & ${se:.3f}$ & "
            f"${t:+.2f}$ & $[{lo:+.3f},\\;{hi:+.3f}]$ & {n} \\\\"
        )

    lines.append(r"\bottomrule")
    lines.append(r"\end{tabular}")
    lines.append(r"\caption{Pre-event window sensitivity for Brent $h=1$ coefficient.")
    lines.append(r"Each row uses the last $W$ trading days before 2026-02-28 plus")
    lines.append(r"all post-event trading days through 2026-05-04.")
    lines.append(r"$^{\dagger}$ Baseline specification (Amendment~8: 60-day pre-event window).")
    lines.append(r"** $p < 0.05$ (HAC Newey-West, bandwidth $h+1$).}")
    lines.append(r"\label{tab:window_sensitivity}")
    lines.append(r"\end{table}")

    tex = "\n".join(lines)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(tex)
    print(f"Wrote {OUT.relative_to(REPO)}")

    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="tab7_window_sensitivity",
        inputs=[{"source": "upstream_artifact_id:exp3_window_sensitivity",
                 "sha256": "see_lineage_sidecar",
                 "role": "Brent h=1 β̂ across pre-event window lengths 30/45/60/90/120d"}],
        produced_by="code/06_tables/tab07_window_sensitivity.py",
        pap_version="exploratory",
        seed=None,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
