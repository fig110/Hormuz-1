"""REVIEWER GATE II — binary exposed/unexposed contrast inference (Tasks 1, 2, 4).

One concern: exact randomization-inference for the exposed-vs-unexposed contrast
using a BINARY dummy (1 = Hormuz-exposed, s_c>0; 0 = unexposed, s_c=0) across
three panels:
  - FULL 9        (Task 1): all commodities; exposed = 5 energy, unexposed = 4.
  - NO-JKM 8      (Task 4): drop JKM; exposed = 4, unexposed = 4  -> JKM-free headline.
  - SPOT-ONLY 7   (Task 2): drop TTF (M3 futures) + JKM (roll-dirty); all FRED-spot;
                            exposed = Brent/WTI/diesel, unexposed = HH/wheat/iron/gold.
For each panel: binary β (= mean-difference), exact RI p over all C(n,k) label
assignments; and the continuous-share β with its exact RI p, for comparison.

Reads the COMMITTED panel; writes NEW exploratory diagnostics only. No committed
number changes.

Run: python3 code/scripts/diag_binary_contrasts.py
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

EXPOSED = {"brent", "wti", "diesel", "ttf_jun26", "jkm"}   # s_c > 0
# share-based full-panel RI p from Task-2 (diag_randomization_inference.py)
SHARE_RI_FULL = {"s_consumption": 0.0013, "s_seaborne": 0.0085, "s_central": 0.0033}

PANELS = {
    "full_9":    ["brent", "wti", "diesel", "ttf_jun26", "jkm",
                  "henry_hub", "cbot_wheat", "iron_ore", "gold"],
    "no_jkm_8":  ["brent", "wti", "diesel", "ttf_jun26",
                  "henry_hub", "cbot_wheat", "iron_ore", "gold"],
    "spot_7":    ["brent", "wti", "diesel",
                  "henry_hub", "cbot_wheat", "iron_ore", "gold"],
}


def binary_ri(y: np.ndarray, exposed_mask: np.ndarray) -> tuple[float, float, int]:
    """β = mean(exposed)-mean(unexposed); exact RI p over all C(n,k) assignments."""
    n = len(y)
    k = int(exposed_mask.sum())
    beta_obs = y[exposed_mask].mean() - y[~exposed_mask].mean()
    betas = []
    for combo in itertools.combinations(range(n), k):
        m = np.zeros(n, dtype=bool)
        m[list(combo)] = True
        betas.append(y[m].mean() - y[~m].mean())
    betas = np.array(betas)
    p_two = float(np.mean(np.abs(betas) >= abs(beta_obs) - 1e-12))
    return float(beta_obs), p_two, len(betas)


def continuous_ri(s: np.ndarray, y: np.ndarray, X_t: float) -> tuple[float, float, int]:
    """OLS slope on s*X_t; exact RI p over all permutations of s within the panel."""
    def beta(reg):
        xc = reg - reg.mean()
        sxx = float((xc ** 2).sum())
        return 0.0 if sxx == 0 else float((xc * (y - y.mean())).sum() / sxx)
    beta_obs = beta(s * X_t)
    perms = np.array(list(itertools.permutations(range(len(s)))))
    sp = s[perms] * X_t
    xc = sp - sp.mean(axis=1, keepdims=True)
    sxx = (xc ** 2).sum(axis=1)
    betas = (xc * (y - y.mean())).sum(axis=1) / np.where(sxx == 0, np.nan, sxx)
    betas = np.nan_to_num(betas, nan=0.0)
    p_two = float(np.mean(np.abs(betas) >= abs(beta_obs) - 1e-12))
    return beta_obs, p_two, len(perms)


def main() -> None:
    panel = pd.read_csv(PANEL).set_index("commodity")
    row0 = panel[panel["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])

    lines = ["REVIEWER GATE II — binary exposed/unexposed contrast (exact RI)",
             "=" * 66, f"X_t = {X_t:.6f}",
             "Binary dummy: 1 = Hormuz-exposed (s_c>0), 0 = unexposed (s_c=0).\n"]
    rows = []
    for name, members in PANELS.items():
        sub = panel.loc[members]
        y = sub["dlog"].values.astype(float)
        exposed_mask = np.array([m in EXPOSED for m in members])
        b_bin, p_bin, n_bin = binary_ri(y, exposed_mask)
        s = sub["s_consumption"].values.astype(float)
        b_con, p_con, n_con = continuous_ri(s, y, X_t)
        rows.append({
            "panel": name, "n": len(members),
            "n_exposed": int(exposed_mask.sum()), "n_unexposed": int((~exposed_mask).sum()),
            "binary_beta_meandiff": b_bin, "binary_ri_p_two_sided": p_bin, "binary_n_assign": n_bin,
            "continuous_beta_s_consumption": b_con, "continuous_ri_p_two_sided": p_con,
            "continuous_n_perm": n_con,
        })
        lines.append(f"--- {name}  (n={len(members)}, exposed={int(exposed_mask.sum())}, "
                     f"unexposed={int((~exposed_mask).sum())}) ---")
        lines.append(f"  exposed   = {[m for m in members if m in EXPOSED]}")
        lines.append(f"  unexposed = {[m for m in members if m not in EXPOSED]}")
        lines.append(f"  BINARY   β(mean-diff) = {b_bin:+.4f}   exact RI p (2-sided) = "
                     f"{p_bin:.4f}  over {n_bin} assignments (C(n,k))")
        lines.append(f"  CONTINUOUS β(s_cons)  = {b_con:+.4f}   exact RI p (2-sided) = "
                     f"{p_con:.4f}  over {n_con} perms")
        lines.append("")

    lines.append("=" * 66)
    lines.append("Task 1 read — binary vs continuous share RI, FULL 9 panel:")
    full = next(r for r in rows if r["panel"] == "full_9")
    lines.append(f"  binary RI p = {full['binary_ri_p_two_sided']:.4f}")
    lines.append(f"  share  RI p = {SHARE_RI_FULL['s_consumption']:.4f} / "
                 f"{SHARE_RI_FULL['s_seaborne']:.4f} / {SHARE_RI_FULL['s_central']:.4f} "
                 f"(s_consumption/seaborne/central)")
    sharper = SHARE_RI_FULL['s_consumption'] < full['binary_ri_p_two_sided']
    lines.append("  read: " + (
        "s_consumption continuous RI is sharper than the binary split -> mild gradient "
        "evidence beyond the exposed/unexposed dichotomy."
        if sharper else
        "continuous shares add little beyond the binary exposed/unexposed split."))
    lines.append("")
    lines.append("Task 2 read — spot-only (FRED-spot; drop TTF+JKM): "
                 + ("contrast SURVIVES; instrument heterogeneity not load-bearing."
                    if next(r for r in rows if r['panel'] == 'spot_7')['binary_ri_p_two_sided'] <= 0.10
                    else "contrast does NOT survive spot-only."))
    lines.append("Task 4 read — JKM-free headline is the no_jkm_8 panel above; "
                 "9-commodity version retained for the appendix.")

    pd.DataFrame(rows).to_csv(OUT / "binary_contrasts.csv", index=False)
    text = "\n".join(lines)
    (OUT / "binary_contrasts.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
