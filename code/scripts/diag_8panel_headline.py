"""REVIEWER GATE III, Task 2 — the JKM-free 8-commodity headline numeric base.

One concern: compute the full statistic set for the 8-commodity panel (drop JKM;
the 8 = Brent, WTI, diesel, Henry Hub, TTF, wheat, iron ore, gold) that becomes
the descriptive-scope headline: cross-section β + R² (3 share defs), share-based
exact RI p (3 defs), binary exposed/unexposed RI (4 vs 4, C(8,4)=70), and the
unrestricted wild-cluster bootstrap p (3 defs) for corroboration.

Reuses the COMMITTED estimation machinery (wild_cluster_bootstrap, SEED, N_BOOT)
so the numbers are on the same footing as the 9-panel. Reads the committed panel;
writes NEW exploratory outputs (the frozen headline base for the rewrite). Changes
no committed number. The 9-panel remains the appendix (JKM) version.

Run: python3 code/scripts/diag_8panel_headline.py
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / "papers" / "flagship" / "replication"
sys.path.insert(0, str(PKG / "code" / "07_readiness"))
from wild_cluster import wild_cluster_bootstrap  # noqa: E402

PANEL = PKG / "code" / "08_cross_commodity" / "outputs" / "table_real_cross_section.csv"
OUT = REPO / "results" / "exploratory" / "flagship_reviewer_gate" / "headline_8panel"
OUT.mkdir(parents=True, exist_ok=True)

SEED = 20260501
N_BOOT = 10_000
DEFS = ["s_consumption", "s_seaborne", "s_central"]
DROP = "jkm"
EXPOSED = {"brent", "wti", "diesel", "ttf_jun26"}   # s_c>0 in the 8-panel


def fit(panel: pd.DataFrame, d: str, X_t: float) -> dict:
    s = panel[d].values.astype(float)
    reg = s * X_t
    X = np.column_stack([np.ones(len(panel)), reg])
    y = panel["dlog"].values.astype(float)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    r2 = 1.0 - float((resid ** 2).sum()) / max(float(((y - y.mean()) ** 2).sum()), 1e-12)
    rng = np.random.default_rng(SEED)          # same convention as estimate_real.py
    clusters = np.arange(len(panel))
    wcb = wild_cluster_bootstrap(X, y, coef, resid, clusters, x_col_idx=1,
                                 n_boot=N_BOOT, rng=rng)
    return {"beta": float(coef[1]), "r2": r2, "p_wild": wcb["p_wild"],
            "se_wild": wcb["se_wild"], "t_wild": wcb["t_wild"],
            "ci_lo_wild": wcb["ci_lo_wild"], "ci_hi_wild": wcb["ci_hi_wild"]}


def share_ri(s: np.ndarray, y: np.ndarray, X_t: float, beta_obs: float) -> float:
    perms = np.array(list(itertools.permutations(range(len(s)))))
    sp = s[perms] * X_t
    xc = sp - sp.mean(axis=1, keepdims=True)
    sxx = (xc ** 2).sum(axis=1)
    betas = (xc * (y - y.mean())).sum(axis=1) / np.where(sxx == 0, np.nan, sxx)
    betas = np.nan_to_num(betas, nan=0.0)
    return float(np.mean(np.abs(betas) >= abs(beta_obs) - 1e-12))


def binary_ri(y: np.ndarray, exposed_mask: np.ndarray) -> dict:
    n, k = len(y), int(exposed_mask.sum())
    beta_obs = y[exposed_mask].mean() - y[~exposed_mask].mean()
    betas = []
    for combo in itertools.combinations(range(n), k):
        m = np.zeros(n, bool); m[list(combo)] = True
        betas.append(y[m].mean() - y[~m].mean())
    betas = np.array(betas)
    absb = np.abs(betas)
    max_abs = absb.max()
    p_two = float(np.mean(absb >= abs(beta_obs) - 1e-12))
    floor = float(np.mean(absb >= max_abs - 1e-12))
    return {"beta": float(beta_obs), "p_two": p_two, "n_partitions": len(betas),
            "floor_p": floor, "observed_is_most_extreme": bool(abs(beta_obs) >= max_abs - 1e-12)}


def main() -> None:
    full = pd.read_csv(PANEL)
    row0 = full[full["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])
    panel = full[full["commodity"] != DROP].reset_index(drop=True)
    y = panel["dlog"].values.astype(float)

    panel.to_csv(OUT / "table_8panel_cross_section.csv", index=False)

    rows = []
    for d in DEFS:
        f = fit(panel, d, X_t)
        s = panel[d].values.astype(float)
        ri = share_ri(s, y, X_t, f["beta"])
        rows.append({"definition": d, "beta": f["beta"], "r2": f["r2"],
                     "share_ri_p_two_sided": ri, "p_wild": f["p_wild"],
                     "se_wild": f["se_wild"], "t_wild": f["t_wild"],
                     "ci_lo_wild": f["ci_lo_wild"], "ci_hi_wild": f["ci_hi_wild"], "n": len(panel)})
    sens = pd.DataFrame(rows)
    sens.to_csv(OUT / "table_8panel_definition_sensitivity.csv", index=False)

    exposed_mask = np.array([c in EXPOSED for c in panel["commodity"]])
    b = binary_ri(y, exposed_mask)
    pd.DataFrame([{"panel": "no_jkm_8", "n": 8, "n_exposed": int(exposed_mask.sum()),
                   **b}]).to_csv(OUT / "binary_8panel.csv", index=False)

    lines = ["REVIEWER GATE III — Task 2: JKM-free 8-commodity headline numeric base",
             "=" * 70, f"X_t = {X_t:.6f};  panel (n=8, JKM dropped): "
             f"{list(panel['commodity'])}", ""]
    lines.append("Cross-section + share-RI + WCB, per definition:")
    lines.append(sens.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    lines.append("")
    lines.append("Binary exposed/unexposed RI (4 exposed = Brent/WTI/diesel/TTF, 4 unexposed):")
    lines.append(f"  β(mean-diff) = {b['beta']:+.4f}   exact two-sided p = {b['p_two']:.4f}"
                 f"   partitions = {b['n_partitions']} (C(8,4))")
    lines.append(f"  floor p = {b['floor_p']:.4f} (= {round(b['floor_p']*b['n_partitions'])}/"
                 f"{b['n_partitions']});  observed is most-extreme partition: "
                 f"{b['observed_is_most_extreme']};  observed==floor: "
                 f"{abs(b['p_two']-b['floor_p'])<1e-9}")
    text = "\n".join(lines)
    (OUT / "headline_8panel_summary.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
