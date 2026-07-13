"""Plot the MEASURED daily annualized convenience yield (and front-deferred spread)
around the Hormuz closure, from the committed curve-gate daily series. Plotting
READS the committed artifact; it does not recompute. Renders into jcm/figures/.

Run: python3 code/scripts/plot_curve_convenience_yield.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
DAILY = REPO / "results" / "exploratory" / "flagship_curve_gate" / "curve_gate_daily.csv"
FIG = REPO / "papers" / "flagship" / "jcm" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

S, E = pd.Timestamp("2026-01-15"), pd.Timestamp("2026-03-20")
SERIES = [("Brent M1-M3", "#1f4e79"), ("Brent M1-M6", "#2e75b6"), ("WTI M1-M3", "#c0504d")]


def main():
    d = pd.read_csv(DAILY, parse_dates=["date"])
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7), sharex=True,
                                   gridspec_kw={"height_ratios": [1, 1]})
    for lab, c in SERIES:
        s = d[(d["benchmark"] == lab) & (d["date"] >= S) & (d["date"] <= E)]
        ax1.plot(s["date"], s["spread_front_minus_deferred"], color=c, lw=1.5, label=lab)
        ax2.plot(s["date"], s["conv_yield_annual_pp"], color=c, lw=1.5, label=lab)
    for ax in (ax1, ax2):
        ax.axvline(pd.Timestamp("2026-02-28"), color="#222", lw=0.7, ls="--", label="closure (02-28)")
        ax.axvline(pd.Timestamp("2026-03-11"), color="#444", lw=0.7, ls=":", label="IEA release (03-11)")
        ax.grid(True, alpha=0.25)
    ax1.axhline(0, color="#999", lw=0.5)
    ax1.set_ylabel("Front $-$ deferred spread (\\$/bbl)\n(positive = backwardation)")
    ax1.set_title("The futures curve: prompt scarcity priced against deferred normalization")
    ax1.legend(loc="upper left", fontsize=8, frameon=True, ncol=2)
    ax2.set_ylabel("Measured convenience yield\n(annualized, pp; Eq. 3)")
    ax2.set_xlabel("2026")
    ax2.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO, interval=2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(FIG / "fig_curve_convenience_yield.pdf")
    fig.savefig(FIG / "fig_curve_convenience_yield.png", dpi=140)
    plt.close(fig)
    print("wrote", FIG / "fig_curve_convenience_yield.pdf")


if __name__ == "__main__":
    main()
