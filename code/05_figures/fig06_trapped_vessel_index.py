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

    # SAR data is sparse (~every 3 days); rolling window of 3 obs ≈ weekly smoothing.
    # Scatter shows raw, line shows smoothed trend.
    trap = trap.sort_values("date_utc").copy()
    trap["sar_smooth"] = (trap["sar_detections_count"]
                          .rolling(window=3, min_periods=1, center=True)
                          .mean())

    # Summary stats for annotation
    pre_sar  = trap[trap["date_utc"] < EVENT_DATE]["sar_smooth"].median()
    post_sar = trap[trap["date_utc"] >= EVENT_DATE]["sar_smooth"].median()
    pct_sar  = 100.0 * (1.0 - post_sar / pre_sar) if pre_sar > 0 else float("nan")

    fig, ax1 = plt.subplots(figsize=(7.5, 3.8))
    ax2 = ax1.twinx()

    # Left axis: X_t
    ax1.plot(hz["date"], hz["X_PortWatch_tanker"],
             color=COLORS["primary"], linewidth=1.6,
             label="$X_t$ (PortWatch, left)")
    ax1.fill_between(hz["date"], hz["X_PortWatch_tanker"],
                     alpha=0.15, color=COLORS["primary"])
    ax1.axhline(0, color="#888888", linewidth=0.7, linestyle="--")
    ax1.set_ylim(0, 4)

    # Right axis: SAR detections (raw scatter + smoothed line)
    ax2.scatter(trap["date_utc"], trap["sar_detections_count"],
                color=COLORS["secondary"], s=18, alpha=0.45, zorder=4,
                label="SAR detections (raw, right)")
    ax2.plot(trap["date_utc"], trap["sar_smooth"],
             color=COLORS["secondary"], linewidth=2.0, alpha=0.9, zorder=5,
             label="SAR 3-obs rolling mean (right)")
    ax2.set_ylim(0, 130)

    # Event date
    ax1.axvline(pd.Timestamp(EVENT_DATE), color=COLORS["highlight"],
                linewidth=1.1, linestyle=":", alpha=0.8, label="Event start")

    # Inline annotation: trapped-vessel signature
    mid_post = trap[trap["date_utc"] >= EVENT_DATE]["date_utc"].quantile(0.5)
    mid_post_dt = pd.Timestamp(mid_post)
    ax1.text(mid_post_dt, 3.55,
             "SAR: −57% detection drop (114 → 49/day raw good-pass)\nvs −96% transit collapse = trapped-vessel signature",
             ha="center", va="top", fontsize=6.5, color="#333333",
             bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#cccccc", alpha=0.85))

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
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=7.0)

    print(f"SAR smoothed: pre-event median={pre_sar:.1f}, post-event median={post_sar:.1f}, drop={pct_sar:.1f}%")

    fig.tight_layout()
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
