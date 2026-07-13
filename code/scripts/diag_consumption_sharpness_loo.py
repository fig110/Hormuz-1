"""REVIEWER GATE III, Task 4 — is the consumption-share sharpness LOO-robust?

One concern: on the full 9-panel the continuous s_consumption RI p (0.0013) is
~6x sharper than the binary split (0.0079). Leave-one-out: drop each single
commodity, recompute BOTH the continuous s_consumption RI p and the binary RI p on
the remaining 8, and check whether the continuous test stays meaningfully sharper
than binary — or whether the extra sharpness is driven by one point (e.g. WTI).

Reads the committed panel; writes NEW exploratory diagnostics only.

Run: python3 code/scripts/diag_consumption_sharpness_loo.py
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
PANEL = (REPO / "papers" / "flagship" / "replication" / "code" /
         "08_cross_commodity" / "outputs" / "table_real_cross_section.csv")
OUT = REPO / "results" / "exploratory" / "flagship_reviewer_gate" / "headline_8panel"
OUT.mkdir(parents=True, exist_ok=True)

EXPOSED = {"brent", "wti", "diesel", "ttf_jun26", "jkm"}
TOL = 1e-12


def continuous_ri(s: np.ndarray, y: np.ndarray, X_t: float) -> tuple[float, float]:
    def beta(reg):
        xc = reg - reg.mean(); sxx = float((xc ** 2).sum())
        return 0.0 if sxx == 0 else float((xc * (y - y.mean())).sum() / sxx)
    b_obs = beta(s * X_t)
    perms = np.array(list(itertools.permutations(range(len(s)))))
    sp = s[perms] * X_t
    xc = sp - sp.mean(axis=1, keepdims=True)
    sxx = (xc ** 2).sum(axis=1)
    betas = np.nan_to_num((xc * (y - y.mean())).sum(axis=1) / np.where(sxx == 0, np.nan, sxx), nan=0.0)
    return b_obs, float(np.mean(np.abs(betas) >= abs(b_obs) - TOL))


def binary_ri(y: np.ndarray, mask: np.ndarray) -> tuple[float, float]:
    n, k = len(y), int(mask.sum())
    b_obs = y[mask].mean() - y[~mask].mean()
    betas = []
    for combo in itertools.combinations(range(n), k):
        m = np.zeros(n, bool); m[list(combo)] = True
        betas.append(y[m].mean() - y[~m].mean())
    betas = np.array(betas)
    return float(b_obs), float(np.mean(np.abs(betas) >= abs(b_obs) - TOL))


def main() -> None:
    panel = pd.read_csv(PANEL)
    row0 = panel[panel["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])

    # baseline full-9
    y9 = panel["dlog"].values.astype(float)
    s9 = panel["s_consumption"].values.astype(float)
    m9 = np.array([c in EXPOSED for c in panel["commodity"]])
    _, cont9 = continuous_ri(s9, y9, X_t)
    _, bin9 = binary_ri(y9, m9)

    lines = ["REVIEWER GATE III — Task 4: consumption-share sharpness, leave-one-out",
             "=" * 70,
             f"BASELINE full-9: continuous s_consumption RI p = {cont9:.4f}, "
             f"binary RI p = {bin9:.4f}, ratio = {bin9/cont9:.2f}x sharper", ""]
    rows = [{"dropped": "(none) full-9", "n": 9, "continuous_ri_p": cont9,
             "binary_ri_p": bin9, "continuous_sharper": cont9 < bin9,
             "sharper_ratio_binary_over_cont": bin9 / cont9 if cont9 > 0 else np.inf}]

    for c in panel["commodity"]:
        sub = panel[panel["commodity"] != c].reset_index(drop=True)
        y = sub["dlog"].values.astype(float)
        s = sub["s_consumption"].values.astype(float)
        mask = np.array([cc in EXPOSED for cc in sub["commodity"]])
        _, cont = continuous_ri(s, y, X_t)
        _, binp = binary_ri(y, mask)
        rows.append({"dropped": c, "n": 8, "continuous_ri_p": cont, "binary_ri_p": binp,
                     "continuous_sharper": cont < binp - 1e-9,
                     "sharper_ratio_binary_over_cont": binp / cont if cont > 0 else np.inf})

    df = pd.DataFrame(rows)
    df.to_csv(OUT / "consumption_sharpness_loo.csv", index=False)
    lines.append(df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    lines.append("")
    loo = df[df["dropped"] != "(none) full-9"]
    n_sharper = int(loo["continuous_sharper"].sum())
    lines.append("=" * 70)
    lines.append(f"Continuous stays strictly sharper than binary under {n_sharper}/9 "
                 f"leave-one-out drops.")
    # identify the single most damaging drop
    worst = loo.loc[loo["continuous_ri_p"].idxmax()]
    lines.append(f"Largest continuous RI p (least sharp) when dropping: {worst['dropped']} "
                 f"(continuous p = {worst['continuous_ri_p']:.4f} vs binary {worst['binary_ri_p']:.4f}).")
    if n_sharper >= 8:
        lines.append("READ: sharpness is LOO-robust -> the rewrite may mention mild gradient "
                     "evidence (with the within-energy-null caveat).")
    else:
        lines.append("READ: sharpness is FRAGILE (driven by one point) -> the rewrite should "
                     "NOT claim gradient evidence; report binary contrast only.")
    text = "\n".join(lines)
    (OUT / "consumption_sharpness_loo.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
