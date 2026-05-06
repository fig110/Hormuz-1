"""
Figure 1 — Eight-chokepoint contemporaneous placebo.

28 PortWatch chokepoints sorted by March 2026 event-window mean X_t.
Hormuz highlighted; top 8 labelled; dashed vertical reference at Hormuz value.

Mechanical caption: "Event-window mean X_t^(PortWatch_tanker) for all 28
PortWatch chokepoints, March 2026."

Input:  ../../Data/raw/block_a_chokepoint/portwatch/portwatch_chokepoints_daily.csv
Output: results/exploratory/figures/fig1_eight_chokepoint_placebo.pdf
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

PORTWATCH = REPO / ".." / ".." / "Data" / "raw" / "block_a_chokepoint" / "portwatch" / "portwatch_chokepoints_daily.csv"
OUT = REPO / "results" / "exploratory" / "figures" / "fig1_eight_chokepoint_placebo.pdf"

MARCH_START = "2026-03-01"
MARCH_END   = "2026-03-31"
N_LABEL     = 8       # label top N chokepoints by name


def main() -> int:
    apply_style()

    pw = pd.read_csv(PORTWATCH, parse_dates=["date"])
    pw = pw[(pw["date"] >= MARCH_START) & (pw["date"] <= MARCH_END)].copy()

    # Compute March 2026 mean X per chokepoint
    # X_t = -log(n_tanker / baseline); use PortWatch n_tanker directly
    # Baseline per chokepoint: mean over 90 days before 2026-03-01
    full = pd.read_csv(PORTWATCH, parse_dates=["date"])
    chokepoints = pw["portname"].unique()
    records = []
    for cp in chokepoints:
        sub = full[full["portname"] == cp].sort_values("date")
        base_win = sub[(sub["date"] >= "2025-11-01") & (sub["date"] < "2026-03-01")]
        baseline = float(base_win["n_tanker"].mean()) if len(base_win) > 0 else 1.0
        if baseline <= 0:
            baseline = 1.0
        mar = sub[(sub["date"] >= MARCH_START) & (sub["date"] <= MARCH_END)]
        mar_tanker = float(mar["n_tanker"].mean()) if len(mar) > 0 else np.nan
        if np.isnan(mar_tanker) or mar_tanker <= 0:
            mar_tanker = 0.001
        x_mean = -np.log(mar_tanker / baseline)
        records.append({"chokepoint": cp, "x_mean": x_mean, "baseline": baseline,
                        "mar_n_tanker": mar_tanker})
    df = pd.DataFrame(records).sort_values("x_mean", ascending=True).reset_index(drop=True)

    hormuz_row = df[df["chokepoint"] == "Strait of Hormuz"]
    hormuz_x = float(hormuz_row["x_mean"].iloc[0]) if len(hormuz_row) > 0 else 3.04

    fig, ax = plt.subplots(figsize=(6.5, 8.0))

    colors = [COLORS["highlight"] if cp == "Strait of Hormuz" else COLORS["neutral"]
              for cp in df["chokepoint"]]
    alphas = [1.0 if cp == "Strait of Hormuz" else 0.55 for cp in df["chokepoint"]]
    linewidths = [1.4 if cp == "Strait of Hormuz" else 0.7 for cp in df["chokepoint"]]

    bars = ax.barh(df["chokepoint"], df["x_mean"],
                   color=colors, alpha=0.85, edgecolor="none", height=0.7)

    # De-emphasize bottom 20 tick labels
    n = len(df)
    threshold_rank = n - N_LABEL  # ranks 0..threshold_rank-1 are bottom 20
    for i, (tick, row) in enumerate(zip(ax.get_yticklabels(), df.itertuples())):
        pass  # handled below

    yticks = ax.get_yticks()
    ylabels = ax.get_yticklabels()
    # Rebuild y-axis with color coding
    ax.set_yticks(range(len(df)))
    label_colors = []
    label_sizes = []
    for i, cp in enumerate(df["chokepoint"]):
        if cp == "Strait of Hormuz":
            label_colors.append(COLORS["highlight"])
            label_sizes.append(9)
        elif i >= n - N_LABEL:
            label_colors.append("#333333")
            label_sizes.append(8)
        else:
            label_colors.append("#aaaaaa")
            label_sizes.append(7)
    ax.set_yticklabels(df["chokepoint"])
    for lbl, col, sz in zip(ax.get_yticklabels(), label_colors, label_sizes):
        lbl.set_color(col)
        lbl.set_fontsize(sz)

    # Vertical dashed reference line at Hormuz value
    ax.axvline(hormuz_x, color=COLORS["highlight"], linestyle="--",
               linewidth=1.2, alpha=0.7,
               label=f"Hormuz X = {hormuz_x:.2f}")

    # Zero line
    ax.axvline(0, color="#555555", linewidth=0.8, linestyle="-")

    ax.set_xlabel("Event-window mean $X_t$ (PortWatch tanker transit collapse, March 2026)")
    ax.set_title("Eight-chokepoint placebo: all 28 PortWatch chokepoints, March 2026",
                 fontsize=9, pad=6)
    ax.legend(loc="lower right", framealpha=0.9)

    fig.savefig(OUT)
    plt.close(fig)
    print(f"Saved {OUT.relative_to(REPO)}")

    write_fig_lineage(
        artifact_path=OUT,
        artifact_id="fig1_eight_chokepoint_placebo",
        inputs=[
            {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
             "sha256": "see_parent_manifest",
             "role": "PortWatch n_tanker per chokepoint — all 28 chokepoints, March 2026"},
        ],
        produced_by="code/05_figures/fig01_eight_chokepoint_placebo.py",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
