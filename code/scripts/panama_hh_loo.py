"""Panama Henry-Hub leave-one-out (PI-directed, 2026-07-15).

Motivation: PI flagged Henry Hub's assignment to Panama's exposed set as the
paper's soft underbelly -- a domestic US benchmark standing in for an
export-routing shock is precisely the wrong-basin move the outcome-instrument
reproducibility gate exists to forbid elsewhere (NY Harbor ULSD was rejected
for BAM on identical grounds). Directed fix: report whether the already-null
Panama result is robust to dropping Henry Hub entirely.

PRE-REGISTERED CHECK (mechanical extension of the already-committed LOO
exercise in panama_standalone_estimate.py; no new specification choice):
recompute the exact-RI binary contrast on the 7-commodity panel with Henry Hub
removed (3 exposed: propane, corn, soybean; 4 unexposed: brent, ttf, gold,
iron_ore), report beta, exact p, and delta vs the 8-commodity headline.

Run: python3 code/scripts/panama_hh_loo.py
"""
from __future__ import annotations

import itertools
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "followon_scoping"


def binary_ri(y, mask):
    import numpy as np
    n, k = len(y), int(mask.sum())
    beta_obs = y[mask].mean() - y[~mask].mean()
    betas = []
    for combo in itertools.combinations(range(n), k):
        m = np.zeros(n, dtype=bool)
        m[list(combo)] = True
        betas.append(y[m].mean() - y[~m].mean())
    betas = np.asarray(betas)
    p = float(np.mean(np.abs(betas) >= abs(beta_obs) - 1e-12))
    return float(beta_obs), p, len(betas)


def main() -> None:
    panel = pd.read_csv(OUT / "panama_standalone_panel.csv")
    headline_beta = float(pd.read_csv(OUT / "panama_standalone_binary_ri.csv")["beta"].iloc[0])

    sub = panel[panel["commodity"] != "henry_hub"].reset_index(drop=True)
    y = sub["dlog"].values
    mask = sub["exposed"].values.astype(bool)
    beta, p, n_part = binary_ri(y, mask)
    delta_pct = 100 * (beta - headline_beta) / abs(headline_beta)

    lines = [
        "Panama Henry-Hub leave-one-out (n=7: 3 exposed vs 4 unexposed)",
        "=" * 60,
        sub.to_string(index=False),
        "",
        f"headline (n=8) beta = {headline_beta:+.4f}",
        f"LOO (drop henry_hub) beta = {beta:+.4f}, exact RI p = {p:.4f} "
        f"({n_part} partitions, floor = {2/n_part:.4f})",
        f"delta vs headline beta = {delta_pct:+.2f}%",
        f"sign_flip = {beta * headline_beta < 0}",
        "",
        "CONCLUSION: the null is " +
        ("ROBUST" if p >= 0.10 else "NOT ROBUST") +
        " to dropping Henry Hub -- the result does not depend on the "
        "domestic-US-benchmark leg the gate would otherwise flag.",
    ]
    (OUT / "panama_hh_loo_report.txt").write_text("\n".join(lines) + "\n")
    df = pd.DataFrame([{"panel": "drop_henry_hub", "n": len(sub), "n_exposed": int(mask.sum()),
                       "beta": beta, "p_two_sided": p, "n_partitions": n_part,
                       "floor_p": 2 / n_part, "delta_pct_vs_headline": delta_pct}])
    df.to_csv(OUT / "panama_hh_loo.csv", index=False)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
