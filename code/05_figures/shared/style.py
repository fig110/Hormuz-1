"""
Shared matplotlib style configuration and color palette for all figures.

Usage:
    from shared.style import apply_style, COLORS, REPO, write_fig_lineage
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib as mpl

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

# ── Color palette ──────────────────────────────────────────────────────────
COLORS = {
    "primary":    "#1f77b4",   # muted blue — default series
    "highlight":  "#d62728",   # red — Hormuz / key series
    "secondary":  "#ff7f0e",   # orange — secondary series
    "positive":   "#2ca02c",   # green — positive effect
    "neutral":    "#7f7f7f",   # grey — de-emphasized
    "ci_fill":    "#aec7e8",   # light blue — 95% CI fill
    "ci_fill_90": "#c6dbef",   # very light blue — 90% CI outer fill
    "gray_band":  "#f0f0f0",   # very light grey — policy-response shading
    "baseline":   "#9467bd",   # purple — baseline / pre-event reference
}

# ── Figure size conventions ─────────────────────────────────────────────────
FIG_WIDTH_SINGLE = 6.5    # inches — single column
FIG_WIDTH_DOUBLE = 13.0   # inches — double column
FIG_HEIGHT_ROW   = 2.8    # inches — per row in multi-panel figure
FIG_HEIGHT_SINGLE = 3.5   # inches — standalone figure

# ── Matplotlib rcParams ─────────────────────────────────────────────────────
RC = {
    "figure.dpi":          150,
    "savefig.dpi":         300,
    "savefig.bbox":        "tight",
    "font.family":         "sans-serif",
    "font.sans-serif":     ["DejaVu Sans", "Arial", "Helvetica", "sans-serif"],
    "font.size":           9,
    "axes.titlesize":      9,
    "axes.labelsize":      9,
    "xtick.labelsize":     8,
    "ytick.labelsize":     8,
    "legend.fontsize":     8,
    "lines.linewidth":     1.5,
    "axes.linewidth":      0.8,
    "axes.spines.top":     False,
    "axes.spines.right":   False,
    "axes.grid":           True,
    "grid.linewidth":      0.4,
    "grid.color":          "#cccccc",
    "grid.alpha":          0.7,
    "figure.constrained_layout.use": True,
}


def apply_style() -> None:
    mpl.rcParams.update(RC)


def write_fig_lineage(
    artifact_path: Path,
    artifact_id: str,
    inputs: list,
    produced_by: str,
) -> None:
    _lineage_mod.write_lineage_header(
        artifact_path=artifact_path,
        artifact_id=artifact_id,
        inputs=inputs,
        produced_by=produced_by,
        pap_version="exploratory",
        seed=20260501,
    )
