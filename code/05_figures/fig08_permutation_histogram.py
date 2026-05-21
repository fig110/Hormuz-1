"""
Figure 8 — Permutation test: null distribution of Brent h=1 beta.

Histogram of 400 placebo-date beta_hat values with real beta marked.
Annotations: parametric t/p, permutation percentile/p.

Input:  results/exploratory/readiness/exp6_permutation.parquet
Output: results/exploratory/figures/fig8_permutation_histogram.pdf
"""
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO    = Path(__file__).resolve().parents[2]
INPUT   = REPO / "results" / "exploratory" / "readiness" / "exp6_permutation.parquet"
OUT     = REPO / "results" / "exploratory" / "figures" / "fig8_permutation_histogram.pdf"
LINEAGE = OUT.with_suffix(".pdf.lineage.yaml")

REAL_BETA    = 2.067
REAL_T       = 2.44
REAL_P_PAR   = 0.015
REAL_PCT     = 92.75
REAL_P_PERM  = 0.0725
NULL_MEAN    = 0.2237
NULL_STD     = 1.4367


def main():
    df = pd.read_parquet(INPUT)
    placebos = df[df["placebo_date"] != "REAL_RESULT"]["beta_hat"].values

    fig, ax = plt.subplots(figsize=(7, 4))

    ax.hist(placebos, bins=30, color="#4393c3", alpha=0.75, edgecolor="white",
            linewidth=0.4, label=f"Placebo null ($N={len(placebos)}$)")

    ax.axvline(REAL_BETA, color="#d6604d", lw=2.0,
               label=rf"Real $\hat{{\beta}}_1 = +{REAL_BETA}$ ({REAL_PCT:.1f}th pct)")

    # Shade right tail
    tail_vals = placebos[placebos >= REAL_BETA]
    if len(tail_vals):
        ax.hist(tail_vals, bins=30, color="#d6604d", alpha=0.35, edgecolor="white",
                linewidth=0.4)

    # Annotation box — positioned upper-left to avoid overlap with the
    # right-tail real-β line and tail-shading bars.
    ann = (
        f"Parametric: $t={REAL_T}$, $p={REAL_P_PAR}$\n"
        f"Permutation: {REAL_PCT:.1f}th pct, $p={REAL_P_PERM}$\n"
        f"Null: mean ${NULL_MEAN:+.3f}$, SD ${NULL_STD:.3f}$"
    )
    ax.annotate(ann, xy=(0.03, 0.72), xycoords="axes fraction",
                fontsize=8.5, va="top", ha="left",
                bbox=dict(boxstyle="round,pad=0.3", fc="white", alpha=0.92))

    ax.set_xlabel(r"Placebo $\hat{\beta}_{h=1}$ (Brent, % per unit $X_t$)", fontsize=9)
    ax.set_ylabel("Count", fontsize=9)
    ax.set_title("Permutation test: Brent $h=1$ under 400 placebo event dates\n"
                 "(seed 20260501; placebo window 2024-03-20 to 2025-12-01)",
                 fontsize=9)
    ax.legend(fontsize=8.5)
    ax.tick_params(labelsize=8)
    ax.axvline(0, color="gray", lw=0.6, ls="--", zorder=0)

    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {OUT}")

    LINEAGE.write_text(f"""artifact_id: fig8_permutation_histogram
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/05_figures/fig08_permutation_histogram.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "upstream_artifact_id:exp6_permutation"
    sha256: "see results/exploratory/readiness/exp6_permutation.parquet.lineage.yaml"
    role: "permutation null distribution and real beta result"
seed: 20260501
description: >
  Histogram of 400 placebo-date LP Brent h=1 beta_hat values.
  Real beta = +2.067 marked at 92.75th percentile (permutation p=0.073).
  Parametric p=0.015 from HAC t-statistic. Both inference methods shown.
""")
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
