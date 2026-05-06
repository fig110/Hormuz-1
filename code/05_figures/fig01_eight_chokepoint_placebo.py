"""
Figure 1 — Eight-chokepoint contemporaneous placebo.

Headline figure: 8 blueprint §4 chokepoints ranked by March 2026 mean X_t.
Appendix figure: all stable-baseline chokepoints (median 2024 n_tanker >= 5/day).

Headline caption: "Event-window mean X_t (PortWatch tanker transit collapse,
March 2026) for the eight blueprint chokepoints."

Inputs:  ../../Data/raw/block_a_chokepoint/portwatch/portwatch_chokepoints_daily.csv
Outputs: results/exploratory/figures/fig1_eight_chokepoint_placebo.pdf
         results/exploratory/figures/fig1_appendix_28_chokepoints.pdf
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
# Headline: 18 stable-baseline chokepoints; appendix: 8 blueprint §4 chokepoints
OUT       = REPO / "results" / "exploratory" / "figures" / "fig1_eight_chokepoint_placebo.pdf"
OUT_APP   = REPO / "results" / "exploratory" / "figures" / "fig1_appendix_8chokepoints.pdf"

MARCH_START = "2026-03-01"
MARCH_END   = "2026-03-31"

# Blueprint §4 eight headline chokepoints (exact PortWatch names)
BLUEPRINT_8 = [
    "Strait of Hormuz",
    "Suez Canal",
    "Bab el-Mandeb Strait",
    "Bosporus Strait",
    "Panama Canal",
    "Malacca Strait",
    "Gibraltar Strait",
    "Dover Strait",
]

BASELINE_MEDIAN_MIN = 5.0   # minimum 2024 median n_tanker/day for appendix filter


def compute_x_means(full_pw):
    """Return DataFrame with chokepoint, x_mean, baseline for all chokepoints."""
    records = []
    for cp in sorted(full_pw["portname"].unique()):
        sub = full_pw[full_pw["portname"] == cp].sort_values("date")
        base_win = sub[(sub["date"] >= "2025-11-01") & (sub["date"] < "2026-03-01")]
        baseline = float(base_win["n_tanker"].mean()) if len(base_win) > 0 else 1.0
        if baseline <= 0:
            baseline = 1.0
        mar = sub[(sub["date"] >= MARCH_START) & (sub["date"] <= MARCH_END)]
        mar_tanker = float(mar["n_tanker"].mean()) if len(mar) > 0 else np.nan
        if np.isnan(mar_tanker) or mar_tanker <= 0:
            mar_tanker = 0.001
        x_mean = -np.log(mar_tanker / baseline)
        # Compute 2024 median for stable-baseline filter
        med_2024 = float(sub[(sub["date"] >= "2024-01-01") &
                             (sub["date"] < "2025-01-01")]["n_tanker"].median())
        records.append({"chokepoint": cp, "x_mean": x_mean,
                        "baseline": baseline, "mar_n_tanker": mar_tanker,
                        "med_2024": med_2024})
    return pd.DataFrame(records)


def draw_bar_fig(df, highlight_cp, title, outpath, show_label_all=False):
    df = df.sort_values("x_mean", ascending=True).reset_index(drop=True)
    n = len(df)
    hormuz_row = df[df["chokepoint"] == highlight_cp]
    hormuz_x = float(hormuz_row["x_mean"].iloc[0]) if len(hormuz_row) > 0 else None

    height = max(3.5, n * 0.38)
    fig, ax = plt.subplots(figsize=(6.5, height))

    colors = [COLORS["highlight"] if cp == highlight_cp else COLORS["neutral"]
              for cp in df["chokepoint"]]
    ax.barh(df["chokepoint"], df["x_mean"],
            color=colors, alpha=0.85, edgecolor="none", height=0.7)

    ax.set_yticks(range(n))
    ax.set_yticklabels(df["chokepoint"])
    for lbl, cp in zip(ax.get_yticklabels(), df["chokepoint"]):
        if cp == highlight_cp:
            lbl.set_color(COLORS["highlight"])
            lbl.set_fontsize(9)
        else:
            lbl.set_color("#333333")
            lbl.set_fontsize(8)

    if hormuz_x is not None:
        ax.axvline(hormuz_x, color=COLORS["highlight"], linestyle="--",
                   linewidth=1.2, alpha=0.7,
                   label=f"Hormuz $X_t$ = {hormuz_x:.2f}")
    ax.axvline(0, color="#555555", linewidth=0.8, linestyle="-")
    ax.set_xlabel("Event-window mean $X_t$ (PortWatch tanker transit collapse, March 2026)")
    ax.set_title(title, fontsize=9, pad=6)
    ax.legend(loc="lower right", framealpha=0.9)
    fig.tight_layout()
    fig.savefig(outpath)
    plt.close(fig)
    print(f"Saved {outpath.relative_to(REPO)}")


def main() -> int:
    apply_style()
    full = pd.read_csv(PORTWATCH, parse_dates=["date"])
    all_df = compute_x_means(full)

    # --- Headline figure: 8 blueprint chokepoints ---
    df8 = all_df[all_df["chokepoint"].isin(BLUEPRINT_8)].copy()
    draw_bar_fig(
        df8, "Strait of Hormuz",
        "Eight-chokepoint placebo — blueprint chokepoints, March 2026",
        OUT,
    )

    hormuz_x = float(df8.loc[df8["chokepoint"] == "Strait of Hormuz", "x_mean"].iloc[0])
    runner_up = df8[df8["chokepoint"] != "Strait of Hormuz"].sort_values("x_mean", ascending=False).iloc[0]
    print(f"Hormuz X_t = {hormuz_x:.3f}  |  runner-up: {runner_up['chokepoint']} = {runner_up['x_mean']:.3f}  |  separation: {hormuz_x/max(runner_up['x_mean'], 1e-9):.1f}x")

    # --- Appendix figure: stable-baseline filtered ---
    df_app = all_df[all_df["med_2024"] >= BASELINE_MEDIAN_MIN].copy()
    draw_bar_fig(
        df_app, "Strait of Hormuz",
        f"Appendix: stable-baseline chokepoints (2024 median n_tanker ≥ {BASELINE_MEDIAN_MIN:.0f}/day), March 2026",
        OUT_APP,
    )

    write_fig_lineage(
        artifact_path=OUT,
        artifact_id="fig1_eight_chokepoint_placebo",
        inputs=[
            {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
             "sha256": "see_parent_manifest",
             "role": "PortWatch n_tanker per chokepoint — 18 stable-baseline chokepoints (2024 median n_tanker >= 5/day), March 2026"},
        ],
        produced_by="code/05_figures/fig01_eight_chokepoint_placebo.py",
    )
    write_fig_lineage(
        artifact_path=OUT_APP,
        artifact_id="fig1_appendix_8chokepoints",
        inputs=[
            {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
             "sha256": "see_parent_manifest",
             "role": "PortWatch n_tanker per chokepoint — 8 blueprint §4 headline chokepoints, March 2026 (robustness appendix)"},
        ],
        produced_by="code/05_figures/fig01_eight_chokepoint_placebo.py",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
