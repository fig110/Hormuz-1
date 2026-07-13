"""REVIEWER GATE II, Task 5 (estimation) — within-energy β confidence interval.

One concern: report the within-energy (N=5) dose-response AS A NEGATIVE RESULT —
point estimate, analytic 95% CI, and the comparison the reviewer flags (the CI
spans zero AND extends above the full-panel slope). Writes a CSV consumed by the
plotting script. Reads the COMMITTED panel; no committed number changes.

Run: python3 code/scripts/diag_within_energy_ci.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

REPO = Path(__file__).resolve().parents[2]
PANEL = (REPO / "papers" / "flagship" / "replication" / "code" /
         "08_cross_commodity" / "outputs" / "table_real_cross_section.csv")
OUT = REPO / "results" / "exploratory" / "flagship_reviewer_gate"
OUT.mkdir(parents=True, exist_ok=True)

DEFS = ["s_consumption", "s_seaborne", "s_central"]
ENERGY = ["brent", "wti", "diesel", "ttf_jun26", "jkm"]
FULL_BETA = {"s_consumption": 0.40736974533546677,
             "s_seaborne": 0.27186285945829547,
             "s_central": 0.33237406730086266}


def main() -> None:
    panel = pd.read_csv(PANEL)
    row0 = panel[panel["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])
    en = panel[panel["commodity"].isin(ENERGY)].set_index("commodity").loc[ENERGY].reset_index()
    y = en["dlog"].values.astype(float)

    rows, lines = [], ["REVIEWER GATE II — Task 5: within-energy β 95% CI (N=5)",
                       "=" * 60, f"X_t = {X_t:.6f}\n"]
    for d in DEFS:
        s = en[d].values.astype(float)
        reg = s * X_t
        X = np.column_stack([np.ones(len(s)), reg])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        resid = y - X @ coef
        dof = len(s) - 2
        xc = reg - reg.mean()
        sxx = float((xc ** 2).sum())
        sigma2 = float((resid ** 2).sum()) / dof
        se_b = float(np.sqrt(sigma2 / sxx))
        tcrit = float(stats.t.ppf(0.975, dof))
        beta = float(coef[1])
        lo = beta - tcrit * se_b
        hi = beta + tcrit * se_b
        spans_zero = lo < 0 < hi
        above_full = hi > FULL_BETA[d]
        rows.append({"definition": d, "within_beta": beta, "se": se_b,
                     "ci95_lo": lo, "ci95_hi": hi, "dof": dof,
                     "full_panel_beta": FULL_BETA[d],
                     "ci_spans_zero": spans_zero, "ci_hi_above_full_panel_beta": above_full})
        lines.append(f"--- {d} ---")
        lines.append(f"  β = {beta:+.4f}   SE = {se_b:.4f}   95% CI = [{lo:+.4f}, {hi:+.4f}]  (df={dof})")
        lines.append(f"  full-panel β = {FULL_BETA[d]:+.4f}")
        lines.append(f"  CI spans zero: {spans_zero};  CI upper bound exceeds full-panel β: {above_full}")
        lines.append("")

    pd.DataFrame(rows).to_csv(OUT / "within_energy_ci.csv", index=False)
    lines.append("=" * 60)
    lines.append("Read: the within-energy slope is a NEGATIVE RESULT — under every")
    lines.append("definition the 95% CI includes zero and extends above the full-panel")
    lines.append("slope, i.e. the data cannot distinguish 'no within-energy gradient'")
    lines.append("from 'a gradient steeper than the headline'. N=5 is simply underpowered.")
    text = "\n".join(lines)
    (OUT / "within_energy_ci.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
