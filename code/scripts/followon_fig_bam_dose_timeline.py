"""Follow-on manuscript figure — BAM Cape-of-Good-Hope dose timeline (S5).

Reads the COMMITTED cape_daily_ramp.csv (gate artifact, commit 9bb2d73) and
renders the 30-day rolling transit-count ramp against its fixed 2023-06-2023-10
baseline, marking the onset crossing (2024-02-21) and the TTF onset window vs
the (rejected-for-inference, descriptive-only) peak plateau -- the timeline that
motivated the two-object A1/A2 redesign. No committed number changes.

Run: python3 code/scripts/followon_fig_bam_dose_timeline.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
SCOPING = REPO / "results" / "exploratory" / "followon_scoping"
OUT = REPO / "papers" / "followon" / "latex" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#1f4e79"
ROSE = "#c44569"
GOLD = "#d98c00"
GRAY = "#b0b0b0"

ONSET = pd.Timestamp("2024-02-21")
ONSET_WIN_END = pd.Timestamp("2024-02-28")
PLATEAU_START = pd.Timestamp("2024-07-31")
PLATEAU_END = pd.Timestamp("2024-08-14")


def main() -> None:
    df = pd.read_csv(SCOPING / "cape_daily_ramp.csv", parse_dates=["date"])

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(df["date"], df["pct_vs_fixed_baseline"] * 100, color=NAVY, lw=1.4)
    ax.axhline(0, color=GRAY, lw=0.8, ls=":")
    ax.axvspan(ONSET, ONSET_WIN_END, color=ROSE, alpha=0.25,
              label="Object 1: onset window (Fisher-eligible)")
    ax.axvspan(PLATEAU_START, PLATEAU_END, color=GOLD, alpha=0.25,
              label="Object 2: peak plateau (H5-only, descriptive)")
    ax.axvline(ONSET, color=ROSE, lw=1.0, ls="--")

    ax.set_ylabel("Cape of Good Hope transits,\n% vs. fixed 2023-06/10 baseline")
    ax.set_title("Bab-el-Mandeb rerouting dose: the 30-day rolling Cape ramp\n"
                 "(onset window and peak plateau are 161 days apart)", fontsize=10.5)
    ax.legend(loc="upper left", fontsize=8, frameon=True)
    ax.grid(True, alpha=0.25)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(OUT / "fig_bam_dose_timeline.pdf")
    fig.savefig(OUT / "fig_bam_dose_timeline.png", dpi=150)
    print(f"wrote {OUT/'fig_bam_dose_timeline.pdf'}")


if __name__ == "__main__":
    main()
