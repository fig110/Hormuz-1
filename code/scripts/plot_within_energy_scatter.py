"""REVIEWER GATE II, Task 5 (plotting) — the within-energy N=5 scatter.

One concern: render the within-energy scatter readers should see — the five
energy commodities' event-window Δlog against s_c·X_t, with the (weak) OLS fit,
so the Brent-below-fit / TTF-above-fit tension at s_c=0.20 is visible. Reads the
COMMITTED panel and the CI CSV produced by diag_within_energy_ci.py; renders a PDF.
No committed number changes.

Run: python3 code/scripts/plot_within_energy_scatter.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[2]
PANEL = (REPO / "papers" / "flagship" / "replication" / "code" /
         "08_cross_commodity" / "outputs" / "table_real_cross_section.csv")
OUT = REPO / "results" / "exploratory" / "flagship_reviewer_gate"

ENERGY = ["brent", "wti", "diesel", "ttf_jun26", "jkm"]
LABELS = {"brent": "Brent", "wti": "WTI", "diesel": "Diesel",
          "ttf_jun26": "TTF (M3)", "jkm": "JKM"}


def main() -> None:
    panel = pd.read_csv(PANEL)
    row0 = panel[panel["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])
    en = panel[panel["commodity"].isin(ENERGY)].set_index("commodity").loc[ENERGY].reset_index()
    x = (en["s_consumption"].values * X_t).astype(float)
    y = en["dlog"].values.astype(float)

    coef = np.polyfit(x, y, 1)
    xs = np.linspace(x.min() - 0.05, x.max() + 0.05, 50)
    r2 = 1 - ((y - np.polyval(coef, x)) ** 2).sum() / ((y - y.mean()) ** 2).sum()

    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    ax.plot(xs, np.polyval(coef, xs), color="#b0b0b0", lw=1.6, ls="--",
            label=f"within-energy OLS (β={coef[0]:+.2f}, R²={r2:.2f}; not sig.)")
    ax.scatter(x, y, s=70, color="#1f4e79", zorder=3)
    for xi, yi, c in zip(x, y, en["commodity"]):
        dy = 0.018 if c not in ("brent",) else -0.028
        ax.annotate(LABELS[c], (xi, yi), textcoords="offset points",
                    xytext=(6, 6 if c != "brent" else -14), fontsize=9)
    # highlight the same-share tension: Brent vs TTF both at s_c=0.20
    same = en[en["s_consumption"] == 0.20]
    if len(same) == 2:
        xv = 0.20 * X_t
        ax.axvline(xv, color="#d98c00", lw=0.8, ls=":", alpha=0.7)
        ax.annotate("same s_c=0.20:\nTTF above, Brent below", (xv, 0.30),
                    fontsize=8, color="#d98c00", ha="center")
    ax.set_xlabel(r"$s_c \cdot X_t$ (exposure $\times$ shock intensity)")
    ax.set_ylabel(r"Event-window $\Delta\log P_c$")
    ax.set_title("Within-energy dose-response (N=5):\npositive, not distinguishable from zero", fontsize=11)
    ax.legend(loc="lower right", fontsize=8, frameon=True)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "fig_within_energy_scatter.pdf")
    fig.savefig(OUT / "fig_within_energy_scatter.png", dpi=150)
    print(f"wrote {OUT/'fig_within_energy_scatter.pdf'}")
    print(f"  within-energy β={coef[0]:+.4f}, R²={r2:.4f}, N={len(x)}")


if __name__ == "__main__":
    main()
