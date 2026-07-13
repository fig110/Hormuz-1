"""Item-4 check: within-energy result WITHOUT the roll-unverified JKM (N=4).

The headline panel excludes JKM, but the within-energy diagnostic (Section 4.2)
was computed on N=5 (incl. JKM). This confirms the within-energy null is unchanged
(if anything more null) at N=4. Reads the committed panel; prints beta, R2, and the
exact randomization p (4! = 24 permutations of the share vector) per definition.

Run: python3 code/scripts/diag_within_energy_n4.py
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
PANEL = (REPO / "papers" / "flagship" / "replication" / "code" /
         "08_cross_commodity" / "outputs" / "table_real_cross_section.csv")
DEFS = ["s_consumption", "s_seaborne", "s_central"]
ENERGY4 = ["brent", "wti", "diesel", "ttf_jun26"]   # JKM excluded


def beta_of(s, y, X_t):
    reg = s * X_t
    xc = reg - reg.mean()
    sxx = float((xc ** 2).sum())
    return 0.0 if sxx == 0 else float((xc * (y - y.mean())).sum() / sxx)


def main():
    p = pd.read_csv(PANEL)
    row0 = p[p["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])
    en = p[p["commodity"].isin(ENERGY4)].set_index("commodity").loc[ENERGY4].reset_index()
    y = en["dlog"].values.astype(float)
    perms = list(itertools.permutations(range(4)))
    print(f"Within-energy N=4 (JKM excluded): {ENERGY4}; X_t={X_t:.4f}")
    for d in DEFS:
        s = en[d].values.astype(float)
        b = beta_of(s, y, X_t)
        reg = s * X_t
        r2 = 1 - ((y - (np.polyval(np.polyfit(reg, y, 1), reg))) ** 2).sum() / max(((y - y.mean()) ** 2).sum(), 1e-12)
        betas = np.array([beta_of(s[list(pm)], y, X_t) for pm in perms])
        p_two = float(np.mean(np.abs(betas) >= abs(b) - 1e-12))
        print(f"  {d:14} beta={b:+.4f}  R2={r2:.3f}  exact-RI p(2-sided, n=24)={p_two:.4f}")


if __name__ == "__main__":
    main()
