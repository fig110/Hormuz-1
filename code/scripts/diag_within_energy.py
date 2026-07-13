"""REVIEWER GATE, Task 1 — the within-energy dose-response.

One concern: re-estimate Δlog P_c = α + β(s_c·X_t) on the FIVE non-zero-exposure
(energy) commodities only — Brent, WTI, diesel, TTF, JKM — dropping the four
s_c=0 rows (Henry Hub, wheat, iron ore, gold). Reports β, R², the within-energy
exposure-return correlation, an analytic OLS p-value, and an EXACT randomization-
inference p-value (5! = 120 permutations of the shares among the 5), under all
three share definitions.

Reads the COMMITTED panel; writes NEW exploratory diagnostics only. Changes no
committed number.

Run: python3 code/scripts/diag_within_energy.py
"""
from __future__ import annotations

import itertools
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
# committed full-panel baseline (table_real_definition_sensitivity.csv)
FULL = {
    "s_consumption": {"beta": 0.40736974533546677, "r2": 0.8063474774430196, "p_wild": 0.0},
    "s_seaborne":    {"beta": 0.27186285945829547, "r2": 0.7063565091692156, "p_wild": 0.0375},
    "s_central":     {"beta": 0.33237406730086266, "r2": 0.760739169130074,  "p_wild": 0.0},
}


def ols_beta_r2(s: np.ndarray, y: np.ndarray, X_t: float) -> tuple[float, float, float]:
    """Return (beta_on_reg, r2, analytic_two_sided_p) for y ~ a + b(s*X_t)."""
    reg = s * X_t
    X = np.column_stack([np.ones(len(s)), reg])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    ss_res = float((resid ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
    n, k = len(s), 2
    dof = n - k
    # analytic SE of slope
    xc = reg - reg.mean()
    sxx = float((xc ** 2).sum())
    sigma2 = ss_res / dof if dof > 0 else np.nan
    se_b = np.sqrt(sigma2 / sxx) if (dof > 0 and sxx > 0) else np.nan
    t = coef[1] / se_b if se_b and np.isfinite(se_b) else np.nan
    p = 2 * stats.t.sf(abs(t), dof) if np.isfinite(t) else np.nan
    return float(coef[1]), r2, float(p)


def ri_pvalue(s: np.ndarray, y: np.ndarray, X_t: float, beta_obs: float) -> tuple[float, int]:
    """Exact RI over all permutations of the share vector among these units."""
    perms = list(itertools.permutations(range(len(s))))
    betas = []
    for pm in perms:
        sp = s[list(pm)]
        reg = sp * X_t
        xc = reg - reg.mean()
        sxx = float((xc ** 2).sum())
        if sxx == 0:
            betas.append(0.0)
            continue
        betas.append(float((xc * (y - y.mean())).sum() / sxx))
    betas = np.array(betas)
    # two-sided exact p: fraction of permuted |beta| >= observed |beta|
    p_two = float(np.mean(np.abs(betas) >= abs(beta_obs) - 1e-12))
    return p_two, len(perms)


def main() -> None:
    panel = pd.read_csv(PANEL)
    # X_t recovered exactly from the committed reg column (reg = s * X_t)
    row0 = panel[panel["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])

    en = panel[panel["commodity"].isin(ENERGY)].set_index("commodity").loc[ENERGY].reset_index()
    y = en["dlog"].values.astype(float)

    lines = []
    lines.append("REVIEWER GATE — Task 1: within-energy dose-response (N=5)")
    lines.append("=" * 64)
    lines.append(f"X_t (event-window mean) = {X_t:.6f}")
    lines.append(f"Energy set (s_c>0): {ENERGY}")
    lines.append("Δlog P_c ~ α + β·(s_c·X_t), estimated on the 5 energy commodities only.\n")
    lines.append("Panel (energy only):")
    lines.append(en[["commodity", "dlog"] + DEFS].to_string(index=False,
                 float_format=lambda x: f"{x:.4f}"))
    lines.append("")

    rows = []
    for d in DEFS:
        s = en[d].values.astype(float)
        beta, r2, p_analytic = ols_beta_r2(s, y, X_t)
        r_pear = float(np.corrcoef(s, y)[0, 1])
        r_spear = float(stats.spearmanr(s, y).statistic)
        p_ri, n_perm = ri_pvalue(s, y, X_t, beta)
        full = FULL[d]
        # verdict for this definition
        distinguishable = (p_ri <= 0.10) and (p_analytic <= 0.10) and (beta > 0)
        rows.append({
            "definition": d,
            "within_beta": beta, "within_r2": r2,
            "within_pearson_s_y": r_pear, "within_spearman_s_y": r_spear,
            "within_p_analytic": p_analytic, "within_p_ri_exact": p_ri, "n_perm": n_perm,
            "full_beta": full["beta"], "full_r2": full["r2"], "full_p_wild": full["p_wild"],
            "within_distinguishable_from_zero_at_10pct": distinguishable,
        })
        lines.append(f"--- {d} ---")
        lines.append(f"  within-energy  β = {beta:+.4f}   R² = {r2:.4f}   "
                     f"(full-panel β = {full['beta']:+.4f}, R² = {full['r2']:.4f})")
        lines.append(f"  exposure-return corr: Pearson r(s,y) = {r_pear:+.4f}, "
                     f"Spearman = {r_spear:+.4f}")
        lines.append(f"  β distinguishable from 0?  analytic OLS two-sided p = {p_analytic:.4f}; "
                     f"exact RI (n={n_perm}) two-sided p = {p_ri:.4f}")
        lines.append(f"  -> distinguishable from zero at 10%: {distinguishable}")
        lines.append("")

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "within_energy_regression.csv", index=False)

    n_survive = int(df["within_distinguishable_from_zero_at_10pct"].sum())
    lines.append("=" * 64)
    lines.append(f"VERDICT: within-energy slope distinguishable from zero (10%) under "
                 f"{n_survive}/3 definitions.")
    if n_survive == 0:
        lines.append("  => COLLAPSE: no within-energy definition shows β distinguishable from")
        lines.append("     zero. The full-panel R² is consistent with a two-cluster contrast")
        lines.append("     (energy up, non-energy flat), NOT a routing-specific gradient WITHIN energy.")
    elif n_survive == 3:
        lines.append("  => SURVIVES: returns sort by exposure within energy under all 3 definitions.")
    else:
        lines.append(f"  => PARTIAL: survives under {n_survive}/3 definitions; scope is definition-sensitive.")
    text = "\n".join(lines)
    (OUT / "within_energy_regression.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
