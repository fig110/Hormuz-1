"""REVIEWER GATE III, Task 3 — exact-test specification & p-value floors.

One concern: pin down, for each binary exposed/unexposed randomization test
(9-panel, 8-panel, spot-only 7-panel), the full specification a referee scrutinizes:
  - test statistic (mean-difference of Δlog between exposed and unexposed groups)
  - sidedness (two-sided: |β_perm| >= |β_obs|)
  - tie-handling (>= with 1e-12 absolute tolerance; exact ties count as "as extreme")
  - total number of partitions C(n,k)
  - minimum ATTAINABLE two-sided p (fraction of partitions achieving the maximum |β|)
  - whether the observed p EQUALS that floor (i.e. the observed split is the most
    extreme partition).
Explicitly verifies the "two-sided p = 1/126" claim for the 9-panel.

Reads the committed panel; writes NEW exploratory diagnostics only.

Run: python3 code/scripts/diag_test_floors.py
"""
from __future__ import annotations

import itertools
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
PANEL = (REPO / "papers" / "flagship" / "replication" / "code" /
         "08_cross_commodity" / "outputs" / "table_real_cross_section.csv")
OUT = REPO / "results" / "exploratory" / "flagship_reviewer_gate" / "headline_8panel"
OUT.mkdir(parents=True, exist_ok=True)

EXPOSED = {"brent", "wti", "diesel", "ttf_jun26", "jkm"}   # s_c>0 (JKM exposed too)
TESTS = {
    "binary_9panel": ["brent", "wti", "diesel", "ttf_jun26", "jkm",
                      "henry_hub", "cbot_wheat", "iron_ore", "gold"],
    "binary_8panel_no_jkm": ["brent", "wti", "diesel", "ttf_jun26",
                             "henry_hub", "cbot_wheat", "iron_ore", "gold"],
    "binary_spot7": ["brent", "wti", "diesel",
                     "henry_hub", "cbot_wheat", "iron_ore", "gold"],
}
TOL = 1e-12


def analyze(y: np.ndarray, exposed_mask: np.ndarray) -> dict:
    n, k = len(y), int(exposed_mask.sum())
    beta_obs = y[exposed_mask].mean() - y[~exposed_mask].mean()
    betas = np.array([
        (lambda m: y[m].mean() - y[~m].mean())(_mask(n, combo))
        for combo in itertools.combinations(range(n), k)
    ])
    absb = np.abs(betas)
    max_abs = absb.max()
    n_part = len(betas)
    n_at_obs = int(np.sum(absb >= abs(beta_obs) - TOL))
    n_at_max = int(np.sum(absb >= max_abs - TOL))
    return {
        "statistic": "mean-difference (exposed - unexposed Δlog)",
        "sidedness": "two-sided (|beta_perm| >= |beta_obs|)",
        "tie_rule": ">= with 1e-12 abs tol; exact ties counted as-extreme",
        "n": n, "k_exposed": k, "n_partitions": n_part, "comb_check": comb(n, k),
        "beta_obs": float(beta_obs),
        "n_at_least_as_extreme": n_at_obs,
        "observed_p_two_sided": n_at_obs / n_part,
        "min_attainable_p": n_at_max / n_part,
        "floor_fraction": f"{n_at_max}/{n_part}",
        "observed_equals_floor": abs(n_at_obs - n_at_max) == 0,
        "observed_is_most_extreme": bool(abs(beta_obs) >= max_abs - TOL),
    }


def _mask(n: int, combo) -> np.ndarray:
    m = np.zeros(n, bool)
    m[list(combo)] = True
    return m


def main() -> None:
    panel = pd.read_csv(PANEL).set_index("commodity")
    rows, lines = [], ["REVIEWER GATE III — Task 3: exact-test spec & p-value floors",
                       "=" * 66, ""]
    for name, members in TESTS.items():
        y = panel.loc[members, "dlog"].values.astype(float)
        mask = np.array([m in EXPOSED for m in members])
        a = analyze(y, mask)
        a = {"test": name, **a}
        rows.append(a)
        lines.append(f"--- {name} ---")
        lines.append(f"  statistic        : {a['statistic']}")
        lines.append(f"  sidedness        : {a['sidedness']}")
        lines.append(f"  tie-handling     : {a['tie_rule']}")
        lines.append(f"  partitions       : C({a['n']},{a['k_exposed']}) = {a['n_partitions']} "
                     f"(check {a['comb_check']})")
        lines.append(f"  β_obs            : {a['beta_obs']:+.5f}")
        lines.append(f"  # >= as extreme  : {a['n_at_least_as_extreme']}")
        lines.append(f"  observed p (2s)  : {a['observed_p_two_sided']:.5f} "
                     f"(= {a['n_at_least_as_extreme']}/{a['n_partitions']})")
        lines.append(f"  min attainable p : {a['min_attainable_p']:.5f} (= {a['floor_fraction']})")
        lines.append(f"  observed==floor  : {a['observed_equals_floor']}   "
                     f"most-extreme split: {a['observed_is_most_extreme']}")
        lines.append("")

    # explicit verification of the 1/126 claim
    nine = next(r for r in rows if r["test"] == "binary_9panel")
    claim_ok = (nine["n_partitions"] == 126 and nine["n_at_least_as_extreme"] == 1
                and abs(nine["observed_p_two_sided"] - 1/126) < 1e-9)
    lines.append("=" * 66)
    lines.append(f"CLAIM CHECK — 9-panel binary two-sided p = 1/126: "
                 f"{'VERIFIED' if claim_ok else 'FAILED'}")
    lines.append(f"  1/126 = {1/126:.6f}; observed = {nine['observed_p_two_sided']:.6f}; "
                 f"exactly one partition (the observed) is as extreme "
                 f"(asymmetric 5-vs-4 split, so the mirror is strictly less extreme).")
    lines.append("Note on floors: balanced splits (8-panel 4v4) have complementation "
                 "symmetry -> every |β| occurs in pairs -> floor = 2/70. Unbalanced "
                 "splits (9-panel 5v4, spot 3v4) can reach 1/C when the observed is "
                 "uniquely most extreme.")
    pd.DataFrame(rows).to_csv(OUT / "test_floors.csv", index=False)
    text = "\n".join(lines)
    (OUT / "test_floors.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
