"""
Figure 4 — Hormuz event timeline overlaid on daily Brent price.

Daily Brent crude USD/bbl, Feb 1 – Apr 30 2026, with event markers.
Event dates from blueprint §4.1 calendar (PI-provided, 2026-05-06).

Mechanical caption: "Daily Brent crude USD/bbl and key event dates,
February–April 2026."

Input:  ../../Data/processed/master_block_a_daily.parquet
Output: results/exploratory/figures/fig4_hormuz_event_timeline.pdf
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "05_figures"))
from shared.style import apply_style, COLORS, write_fig_lineage, REPO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

PARENT_DAILY = REPO / ".." / ".." / "Data" / "processed" / "master_block_a_daily.parquet"
OUT = REPO / "results" / "exploratory" / "figures" / "fig4_hormuz_event_timeline.pdf"

# Event dates from blueprint §4.1 calendar (PI-provided, Session 4.15)
EVENTS = [
    ("2026-02-28", "Strikes",          "above"),
    ("2026-03-02", "IRGC declaration", "below"),
    ("2026-03-03", "JWLA-033",         "above"),
    ("2026-03-05", "P&I withdrawn",    "below"),
    ("2026-03-11", "SPR/IEA announced","above"),
    ("2026-03-21", "Bryan Mound",      "below"),
    ("2026-04-22", "Vessel seizures",  "above"),
]

WINDOW_START = "2026-02-01"
WINDOW_END   = "2026-04-30"


def main() -> int:
    apply_style()

    daily = pd.read_parquet(PARENT_DAILY)
    daily["date_utc"] = pd.to_datetime(daily["date_utc"])
    sub = daily[(daily["date_utc"] >= WINDOW_START) &
                (daily["date_utc"] <= WINDOW_END)].dropna(subset=["brent_fred"])

    fig, ax = plt.subplots(figsize=(8.0, 3.5))

    ax.plot(sub["date_utc"], sub["brent_fred"],
            color=COLORS["primary"], linewidth=1.5, label="Brent (USD/bbl)")

    # Alternating y-positions for event labels to avoid overlap
    brent_min = float(sub["brent_fred"].min())
    brent_max = float(sub["brent_fred"].max())
    span = brent_max - brent_min
    offset_above = brent_max + span * 0.07
    offset_below = brent_min - span * 0.10

    for date_str, label, pos in EVENTS:
        dt = pd.Timestamp(date_str)
        ax.axvline(dt, color=COLORS["secondary"], linewidth=0.9,
                   linestyle=":", alpha=0.8)
        y_pos = offset_above if pos == "above" else offset_below
        ax.text(dt, y_pos, label,
                ha="center", va="bottom" if pos == "above" else "top",
                fontsize=6.5, color=COLORS["secondary"], rotation=45,
                rotation_mode="anchor")

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")

    ax.set_ylabel("Brent crude (USD/bbl)")
    ax.set_title("Brent crude and Hormuz event timeline, Feb–Apr 2026", fontsize=9)
    ax.legend(loc="upper left", fontsize=8)

    # Shade event period
    ax.axvspan(pd.Timestamp("2026-02-28"), sub["date_utc"].max(),
               color=COLORS["gray_band"], alpha=0.35, zorder=0)

    fig.savefig(OUT)
    plt.close(fig)
    print(f"Saved {OUT.relative_to(REPO)}")

    write_fig_lineage(
        artifact_path=OUT,
        artifact_id="fig4_hormuz_event_timeline",
        inputs=[
            {"source": "parent_dataset_id:fred_brent_dcoilbrenteu",
             "sha256": "see_parent_manifest",
             "role": "Daily Brent crude USD/bbl"},
        ],
        produced_by="code/05_figures/fig04_event_timeline.py",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
