"""
Figure 5 — AIS transit collapse, Strait of Hormuz.

Daily PortWatch n_tanker for Strait of Hormuz, Dec 2025 – Apr 2026.
Pre-event baseline dashed line at 42.98/day (Dec 2025 – Feb 27 2026 mean).
Event date annotated.

Mechanical caption: "Daily tanker transit count through Strait of Hormuz
per IMF PortWatch. Dashed line indicates pre-event baseline mean
(Dec 2025 – Feb 2026)."

Input:  ../../Data/raw/block_a_chokepoint/portwatch/portwatch_chokepoints_daily.csv
Output: results/exploratory/figures/fig5_ais_transit_collapse.pdf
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

PORTWATCH = REPO / ".." / ".." / "Data" / "raw" / "block_a_chokepoint" / "portwatch" / "portwatch_chokepoints_daily.csv"
OUT = REPO / "results" / "exploratory" / "figures" / "fig5_ais_transit_collapse.pdf"

WINDOW_START  = "2025-12-01"
WINDOW_END    = "2026-04-30"
EVENT_DATE    = "2026-02-28"
BASELINE      = 42.98         # Dec 2025 – Feb 27 2026 mean per data (verified)
BASELINE_LABEL = "Pre-event baseline (42.98 tankers/day)"


def main() -> int:
    apply_style()

    pw = pd.read_csv(PORTWATCH, parse_dates=["date"])
    hz = pw[(pw["portname"] == "Strait of Hormuz") &
            (pw["date"] >= WINDOW_START) &
            (pw["date"] <= WINDOW_END)].sort_values("date")

    fig, ax = plt.subplots(figsize=(7.0, 3.2))

    ax.fill_between(hz["date"], hz["n_tanker"], alpha=0.25,
                    color=COLORS["primary"])
    ax.plot(hz["date"], hz["n_tanker"],
            color=COLORS["primary"], linewidth=1.4, label="Hormuz n_tanker/day")

    ax.axhline(BASELINE, color=COLORS["baseline"], linewidth=1.2,
               linestyle="--", label=BASELINE_LABEL)

    ax.axvline(pd.Timestamp(EVENT_DATE), color=COLORS["highlight"],
               linewidth=1.2, linestyle="-", alpha=0.8)
    ax.text(pd.Timestamp(EVENT_DATE), ax.get_ylim()[1] * 0.92,
            "Event start\n(Feb 28)",
            ha="left", va="top", fontsize=7.5, color=COLORS["highlight"])

    # Shade post-event
    ax.axvspan(pd.Timestamp(EVENT_DATE), hz["date"].max(),
               color=COLORS["gray_band"], alpha=0.4, zorder=0)

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")

    ax.set_ylabel("Tanker transits / day")
    ax.set_ylim(bottom=0)
    ax.set_title("Strait of Hormuz — daily tanker transit count (PortWatch)", fontsize=9)
    ax.legend(loc="upper right", fontsize=8)

    fig.savefig(OUT)
    plt.close(fig)
    print(f"Saved {OUT.relative_to(REPO)}")

    write_fig_lineage(
        artifact_path=OUT,
        artifact_id="fig5_ais_transit_collapse",
        inputs=[
            {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
             "sha256": "see_parent_manifest",
             "role": "PortWatch n_tanker Strait of Hormuz, Dec 2025 – Apr 2026"},
        ],
        produced_by="code/05_figures/fig05_ais_transit_collapse.py",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
