"""
Figure 6 — Trapped vessel index vs transit intensity (dual-axis).

Left axis: X_t (PortWatch transit collapse intensity, Strait of Hormuz).
Right axis: SAR vessel detection count (Global Fishing Watch).
Period: Feb 2026 – Apr 2026.

Shows the divergence: gate-crossings collapsed ~96%, SAR detections fell ~44%.

Mechanical caption: "Daily transit collapse intensity X_t (PortWatch, left)
and SAR vessel detection count (Global Fishing Watch, right),
February–April 2026."

Inputs:
  data/processed/transit_collapse_intensity_daily.parquet
  data/processed/trapped_vessel_index_daily.parquet
Output: results/exploratory/figures/fig6_trapped_vessel_index.pdf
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

TVI     = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"
TRAPPED = REPO / "data" / "processed" / "trapped_vessel_index_daily.parquet"
OUT     = REPO / "results" / "exploratory" / "figures" / "fig6_trapped_vessel_index.pdf"

WINDOW_START = "2026-02-01"
WINDOW_END   = "2026-04-30"
EVENT_DATE   = "2026-02-28"


def main() -> int:
    apply_style()

    tvi_df = pd.read_parquet(TVI)
    tvi_df["date"] = pd.to_datetime(tvi_df["date"])
    hz = tvi_df[(tvi_df["chokepoint"] == "Strait of Hormuz") &
                (tvi_df["date"] >= WINDOW_START) &
                (tvi_df["date"] <= WINDOW_END)].sort_values("date")

    trap_df = pd.read_parquet(TRAPPED)
    trap_df["date_utc"] = pd.to_datetime(trap_df["date_utc"])
    trap = trap_df[(trap_df["date_utc"] >= WINDOW_START) &
                   (trap_df["date_utc"] <= WINDOW_END)].sort_values("date_utc")

    fig, ax1 = plt.subplots(figsize=(7.5, 3.5))
    ax2 = ax1.twinx()

    # Left axis: X_t
    ax1.plot(hz["date"], hz["X_PortWatch_tanker"],
             color=COLORS["primary"], linewidth=1.6,
             label="$X_t$ (PortWatch, left)")
    ax1.fill_between(hz["date"], hz["X_PortWatch_tanker"],
                     alpha=0.15, color=COLORS["primary"])
    ax1.axhline(0, color="#888888", linewidth=0.7, linestyle="--")

    # Right axis: SAR detections
    ax2.scatter(trap["date_utc"], trap["sar_detections_count"],
                color=COLORS["secondary"], s=25, alpha=0.8, zorder=5,
                label="SAR detections (right)")
    ax2.plot(trap["date_utc"], trap["sar_detections_count"],
             color=COLORS["secondary"], linewidth=0.9, alpha=0.5)

    # Event date
    ax1.axvline(pd.Timestamp(EVENT_DATE), color=COLORS["highlight"],
                linewidth=1.1, linestyle=":", alpha=0.8)
    ax1.text(pd.Timestamp(EVENT_DATE), ax1.get_ylim()[1] * 0.95,
             "Event start", ha="left", va="top", fontsize=7,
             color=COLORS["highlight"])

    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax1.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=30, ha="right")

    ax1.set_ylabel("$X_t$ (transit collapse intensity)", color=COLORS["primary"])
    ax2.set_ylabel("SAR vessel detections (count)", color=COLORS["secondary"])
    ax1.tick_params(axis="y", labelcolor=COLORS["primary"])
    ax2.tick_params(axis="y", labelcolor=COLORS["secondary"])

    ax1.set_title(
        "Transit collapse intensity vs SAR vessel detections — Hormuz 2026",
        fontsize=9)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=7.5)

    fig.savefig(OUT)
    plt.close(fig)
    print(f"Saved {OUT.relative_to(REPO)}")

    write_fig_lineage(
        artifact_path=OUT,
        artifact_id="fig6_trapped_vessel_index",
        inputs=[
            {"source": "upstream_artifact_id:transit_collapse_intensity_daily",
             "sha256": "see_lineage_sidecar",
             "role": "X_t (PortWatch tanker transit collapse, Hormuz)"},
            {"source": "upstream_artifact_id:trapped_vessel_index_daily",
             "sha256": "see_lineage_sidecar",
             "role": "SAR vessel detection count (GFW)"},
        ],
        produced_by="code/05_figures/fig06_trapped_vessel_index.py",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
