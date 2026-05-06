"""
Figure 2 — Daily LP-IV impulse response functions, Family B, Hormuz.

6-panel figure (2x3 grid): Brent, OVX, VIX, MOVE, STOXX 600, EUR/USD.
X-axis: h ∈ {0,1,2,3,5,7,10,15,20,25,30}. Y-axis: β̂_h with CI bands.
Outer lighter band: 90% CI. Inner darker band: 95% CI. Point line: β̂.
Gray band at h=10–25: policy-response window.
Vertical dashed line at h=5.

Mechanical caption: "Family B LP-IV coefficient β̂_h and 95% CI at each
horizon h, Hormuz event 2026. Vertical dashed line at h=5. Gray band
h=10–25: horizon of policy-response window (Mar 11 2026 SPR/IEA announcement)."

Input:  results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet
Output: results/exploratory/figures/fig2_lp_iv_irfs_family_b.pdf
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

RESULTS = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OUT = REPO / "results" / "exploratory" / "figures" / "fig2_lp_iv_irfs_family_b.pdf"

OUTCOMES_ORDER = [
    ("brent_fred",     "Brent (log-diff, %)"),
    ("ovx",            "OVX (level-diff, pts)"),
    ("vix",            "VIX (level-diff, pts)"),
    ("move_close",     "MOVE (level-diff, pts)"),
    ("stoxx600_close", "STOXX 600 (log-diff, %)"),
    ("eurusd",         "EUR/USD (log-diff, %)"),
]
Z90 = 1.645
Z95 = 1.960
GRAY_BAND = (10, 25)   # policy-response window
BREAK_H   = 5          # structural break line


def main() -> int:
    apply_style()

    df = pd.read_parquet(RESULTS)
    df = df[(df["x_variant"] == "X_PortWatch_tanker") & df["ok"]].copy()

    fig, axes = plt.subplots(2, 3, figsize=(13.0, 5.6))
    axes_flat = axes.flatten()

    for idx, (outcome, label) in enumerate(OUTCOMES_ORDER):
        ax = axes_flat[idx]
        sub = df[df["outcome"] == outcome].sort_values("horizon")
        h = sub["horizon"].values
        beta = sub["beta_hat"].values
        se = sub["hac_se"].values

        ci95_lo = beta - Z95 * se
        ci95_hi = beta + Z95 * se
        ci90_lo = beta - Z90 * se
        ci90_hi = beta + Z90 * se

        # Map horizon values to evenly-spaced categorical positions so the
        # densely-sampled short horizons (0,1,2,3,5,7) don't crowd the left edge.
        h_sorted = sorted(h)
        h_to_cat = {hv: i for i, hv in enumerate(h_sorted)}
        x = np.array([h_to_cat[hv] for hv in h])
        # Map BREAK_H and GRAY_BAND to categorical space
        break_cat = h_to_cat.get(BREAK_H, None)
        band_lo = h_to_cat.get(GRAY_BAND[0], None)
        band_hi = h_to_cat.get(GRAY_BAND[1], None)

        # Policy-response gray band (h=10-25)
        if band_lo is not None and band_hi is not None:
            ax.axvspan(band_lo, band_hi,
                       color=COLORS["gray_band"], alpha=0.7, zorder=0,
                       label="Policy-response window (h=10–25)")

        # Zero reference line
        ax.axhline(0, color="#555555", linewidth=0.8, linestyle="-", zorder=1)

        # Structural break line at h=5
        if break_cat is not None:
            ax.axvline(break_cat, color="#888888", linewidth=0.9, linestyle="--",
                       alpha=0.8, zorder=2)

        # 90% CI outer band
        ax.fill_between(x, ci90_lo, ci90_hi,
                        color=COLORS["ci_fill_90"], alpha=0.5, zorder=3,
                        label="90% CI")
        # 95% CI inner band
        ax.fill_between(x, ci95_lo, ci95_hi,
                        color=COLORS["ci_fill"], alpha=0.6, zorder=4,
                        label="95% CI")
        # Point estimate
        ax.plot(x, beta, color=COLORS["primary"], linewidth=1.5,
                marker="o", markersize=3.5, zorder=5, label=r"$\hat{\beta}_h$")

        ax.set_title(label, fontsize=9)
        ax.set_xlabel("Horizon $h$ (trading days)")
        ax.set_ylabel(r"$\hat{\beta}_h$")
        # Tick labels: actual horizon values at categorical positions
        ax.set_xticks(list(range(len(h_sorted))))
        ax.set_xticklabels([str(v) for v in h_sorted], rotation=45, ha="right", fontsize=7.5)

        # Add legend only to first panel
        if idx == 0:
            ax.legend(loc="lower right", fontsize=7, framealpha=0.85)

    fig.suptitle("Family B LP-IV IRFs — Hormuz 2026 (X_PortWatch_tanker)",
                 fontsize=10, y=1.01)

    fig.savefig(OUT)
    plt.close(fig)
    print(f"Saved {OUT.relative_to(REPO)}")

    write_fig_lineage(
        artifact_path=OUT,
        artifact_id="fig2_lp_iv_irfs_family_b",
        inputs=[
            {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
             "sha256": "see_lineage_sidecar",
             "role": "Family B LP-IV β̂_h and HAC SE for all 6 outcomes"},
        ],
        produced_by="code/05_figures/fig02_lp_iv_irfs.py",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
