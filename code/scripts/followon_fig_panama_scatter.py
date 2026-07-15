"""Follow-on manuscript figure — Panama exposed-vs-unexposed contrast (S4).

Reads the COMMITTED Panama standalone panel (panama_standalone_panel.csv,
commit 630a800) and binary RI result (panama_standalone_binary_ri.csv); renders
a two-group categorical scatter (Panama's design is a binary exposed/unexposed
contrast, not a continuous per-commodity dose loading, so unlike the flagship's
continuous s_c*X_t scatter this is a two-group plot) styled to match the
flagship's within-energy scatter convention (plot_within_energy_scatter.py):
navy markers, gray dashed group-mean reference, annotated commodity labels,
title states the verdict. No committed number changes -- read-only rendering.

Run: python3 code/scripts/followon_fig_panama_scatter.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
SCOPING = REPO / "results" / "exploratory" / "followon_scoping"
OUT = REPO / "papers" / "followon" / "latex" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

LABELS = {"henry_hub": "Henry Hub", "propane": "Propane", "corn": "Corn",
          "soybean": "Soybean", "brent": "Brent", "ttf": "TTF", "gold": "Gold",
          "iron_ore": "Iron ore"}

NAVY = "#1f4e79"
ROSE = "#c44569"
GRAY = "#b0b0b0"

SEED_JITTER = np.random.default_rng(20260501)


def main() -> None:
    panel = pd.read_csv(SCOPING / "panama_standalone_panel.csv")
    ri = pd.read_csv(SCOPING / "panama_standalone_binary_ri.csv")
    beta, p = float(ri["beta"].iloc[0]), float(ri["p_two_sided"].iloc[0])

    fig, ax = plt.subplots(figsize=(6.2, 4.6))

    for exposed_val, color, xpos, label in [
        (0, NAVY, 0.0, "Unexposed"), (1, ROSE, 1.0, "Exposed"),
    ]:
        sub = panel[panel["exposed"] == exposed_val]
        jitter = SEED_JITTER.uniform(-0.06, 0.06, size=len(sub))
        xs = xpos + jitter
        ax.scatter(xs, sub["dlog"].values, s=70, color=color, zorder=3,
                  label=f"{label} (n={len(sub)})")
        mean_y = sub["dlog"].mean()
        ax.hlines(mean_y, xpos - 0.15, xpos + 0.15, color=color, lw=2, zorder=2)
        for xi, (_, row) in zip(xs, sub.iterrows()):
            ax.annotate(LABELS[row["commodity"]], (xi, row["dlog"]),
                        textcoords="offset points", xytext=(7, 2), fontsize=8)

    ax.axhline(0, color=GRAY, lw=0.8, ls=":", alpha=0.7)
    ax.set_xlim(-0.35, 1.35)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Unexposed", "Exposed"])
    ax.set_ylabel(r"Event-window $\Delta\log P_c$")
    ax.set_title(
        f"Panama 2023--24 exposed-vs-unexposed contrast (N=8):\n"
        f"$\\hat\\delta={beta:+.4f}$, exact RI $p={p:.4f}$ (not significant)",
        fontsize=10.5)
    ax.legend(loc="upper left", fontsize=8, frameon=True)
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "fig_panama_scatter.pdf")
    fig.savefig(OUT / "fig_panama_scatter.png", dpi=150)
    print(f"wrote {OUT/'fig_panama_scatter.pdf'}")
    print(f"  beta={beta:+.4f}, p={p:.4f}, n={len(panel)}")


if __name__ == "__main__":
    main()
