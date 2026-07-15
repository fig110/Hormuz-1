"""Hormuz x Panama Fisher combination (PI-authorized, 2026-07-15).

Per PAP §9 (binding): this is an explicitly SECONDARY, under-powered addendum.
The paper's PRIMARY inferential claims are the two events' individual exact-RI
contrasts (Hormuz's frozen result; Panama's null standalone result, both
already reported). This combination is pre-registered, computed exactly once,
and reported with its floors -- never treated as a headline.

PRE-REGISTERED SPEC (written before running):
  p_hormuz = 0.028571... (2/70), the frozen flagship headline binary exact-RI
             p-value (results/frozen/flagship_headline_8panel/binary_8panel.csv,
             commit 216b001) -- same binary-contrast statistic family (n=8,
             4-vs-4) as Panama's, so the two p-values are comparable objects.
  p_panama = 0.7714285714..., Panama's standalone exact-RI p (this session's
             panama_standalone_binary_ri.csv, commit 630a800).
  Method: Fisher's combination, chi2(2K) = -2 * sum(ln(p_i)), K=2, df=4.
  No decision rule attaches -- this is a report-the-number step, not a gate.

Run: python3 code/scripts/fisher_hormuz_panama.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "followon_scoping"

P_HORMUZ = 2 / 70
P_PANAMA = 0.7714285714285715  # from panama_standalone_binary_ri.csv (this session)


def main() -> None:
    chi2_stat = -2 * (np.log(P_HORMUZ) + np.log(P_PANAMA))
    df = 4
    p_combined = 1 - stats.chi2.cdf(chi2_stat, df)

    lines = [
        "Hormuz x Panama Fisher combination (SECONDARY, under-powered addendum -- PAP S9)",
        "=" * 70,
        f"p_hormuz (frozen flagship headline binary RI) = {P_HORMUZ:.6f} (2/70)",
        f"p_panama (this session's standalone binary RI) = {P_PANAMA:.6f} (54/70)",
        f"Fisher chi2(2K=4) statistic = {chi2_stat:.4f}",
        f"Combined p-value = {p_combined:.4f}",
        "",
        "K=2 power floors (PAP S9, restated):",
        "  H2 (sign, one-sided binomial floor) = 0.25",
        "  H3 (ordering, K!=2 floor) = 0.50",
        "",
        "READING (per PAP S9, binding): this combination pools one significant "
        "event (Hormuz, at its exact-RI floor) with one null event (Panama, "
        "p=0.77). At K=2 this is minimally informative regardless of the "
        "combined p-value's numeric size -- it is reported once, as "
        "pre-registered, and is NOT the paper's headline result. The primary "
        "inferential claims are Hormuz's and Panama's INDIVIDUAL contrasts.",
    ]
    (OUT / "fisher_hormuz_panama.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
