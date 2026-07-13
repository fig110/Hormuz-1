"""REVIEWER GATE, Task 2 — exact randomization inference for the full-panel β.

One concern: the correct exact small-N test at N=9. Permute the exposure shares
s_c across the 9 commodities (ALL 9! = 362,880 permutations), re-estimate β under
each, and locate the observed β in the permutation distribution. Reports the exact
RI p-value for the full-panel β under each share definition, alongside (not
replacing) the committed wild-cluster-bootstrap p-values.

Reads the COMMITTED panel; writes NEW exploratory diagnostics only. Changes no
committed number.

Run: python3 code/scripts/diag_randomization_inference.py
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
PANEL = (REPO / "papers" / "flagship" / "replication" / "code" /
         "08_cross_commodity" / "outputs" / "table_real_cross_section.csv")
OUT = REPO / "results" / "exploratory" / "flagship_reviewer_gate"
OUT.mkdir(parents=True, exist_ok=True)

DEFS = ["s_consumption", "s_seaborne", "s_central"]
# committed inference baselines: WCB (unrestricted) from definition_sensitivity,
# and the WCR restricted-null audit p the paper headlines (audit_wild_cluster_real).
WCB = {"s_consumption": 0.0, "s_seaborne": 0.0375, "s_central": 0.0}
WCR_AUDIT = {"s_consumption": 0.0087, "s_seaborne": 0.0078, "s_central": 0.0075}


def beta_of(reg: np.ndarray, y: np.ndarray) -> float:
    xc = reg - reg.mean()
    sxx = float((xc ** 2).sum())
    if sxx == 0:
        return 0.0
    return float((xc * (y - y.mean())).sum() / sxx)


def main() -> None:
    panel = pd.read_csv(PANEL)
    row0 = panel[panel["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])
    y = panel["dlog"].values.astype(float)

    all_perms = np.array(list(itertools.permutations(range(len(y)))))  # (362880, 9)

    lines = []
    lines.append("REVIEWER GATE — Task 2: exact randomization inference, full panel (N=9)")
    lines.append("=" * 70)
    lines.append(f"X_t = {X_t:.6f};  permutations enumerated = {len(all_perms):,} (= 9!)")
    lines.append("RI: permute s_c across the 9 commodities, re-estimate β, locate observed β.\n")

    rows = []
    for d in DEFS:
        s = panel[d].values.astype(float)
        beta_obs = beta_of(s * X_t, y)
        # vectorized permutation betas: reg = s[perm]*X_t; var(reg) constant across perms
        sp = s[all_perms] * X_t                      # (P, 9)
        xc = sp - sp.mean(axis=1, keepdims=True)
        yc = y - y.mean()
        sxx = (xc ** 2).sum(axis=1)                  # constant, but computed per-perm for safety
        betas = (xc * yc).sum(axis=1) / np.where(sxx == 0, np.nan, sxx)
        betas = np.nan_to_num(betas, nan=0.0)
        p_two = float(np.mean(np.abs(betas) >= abs(beta_obs) - 1e-12))
        p_one = float(np.mean(betas >= beta_obs - 1e-12))
        rows.append({
            "definition": d, "beta_obs": beta_obs,
            "ri_p_two_sided": p_two, "ri_p_one_sided": p_one,
            "wcb_p_committed": WCB[d], "wcr_audit_p_committed": WCR_AUDIT[d],
            "n_perm": len(all_perms),
        })
        lines.append(f"--- {d} ---")
        lines.append(f"  β_obs = {beta_obs:+.4f}")
        lines.append(f"  exact RI p (two-sided) = {p_two:.4f}   RI p (one-sided) = {p_one:.4f}")
        lines.append(f"  committed WCB p = {WCB[d]:.4f}   committed WCR-audit p = {WCR_AUDIT[d]:.4f}")
        agree = "agree" if (p_two <= 0.10) == (WCR_AUDIT[d] <= 0.10) else "DISAGREE"
        lines.append(f"  RI vs WCR at 10%: {agree}")
        lines.append("")

    pd.DataFrame(rows).to_csv(OUT / "randomization_inference.csv", index=False)

    n_sig = sum(1 for r in rows if r["ri_p_two_sided"] <= 0.10)
    lines.append("=" * 70)
    lines.append(f"SUMMARY: full-panel β has RI two-sided p <= 0.10 under {n_sig}/3 definitions.")
    lines.append("Note: at N=9 the finest achievable two-sided p is bounded by the number of")
    lines.append("distinct permutation outcomes; ties in s_c (four zeros) coarsen the grid.")
    text = "\n".join(lines)
    (OUT / "randomization_inference.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
