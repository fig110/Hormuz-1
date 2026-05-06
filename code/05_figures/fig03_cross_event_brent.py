"""
Figure 3 — Cross-event consistency, Brent h=1.

4-event bar chart with 95% CI error bars.
All four events show positive β̂ for Brent at h=1 trading day.

Mechanical caption: "Brent log-difference LP-IV coefficient β̂_h=1 across
four chokepoint disruption events."

Inputs:
  results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet
  results/exploratory/daily_lp_iv/oos_replication_results_family_b.parquet
Output: results/exploratory/figures/fig3_cross_event_brent_h1.pdf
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

HORMUZ = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_results_family_b.parquet"
OOS    = REPO / "results" / "exploratory" / "daily_lp_iv" / "oos_replication_results_family_b.parquet"
OUT    = REPO / "results" / "exploratory" / "figures" / "fig3_cross_event_brent_h1.pdf"

Z95 = 1.960


def main() -> int:
    apply_style()

    hormuz = pd.read_parquet(HORMUZ)
    oos    = pd.read_parquet(OOS)

    h_row = hormuz[(hormuz["outcome"] == "brent_fred") &
                   (hormuz["horizon"] == 1) &
                   (hormuz["x_variant"] == "X_PortWatch_tanker") &
                   hormuz["ok"]].iloc[0]

    events = [
        ("Hormuz\n2026", float(h_row["beta_hat"]), float(h_row["hac_se"]), True),
    ]
    for ev_name, ev_label in [
        ("suez_2021",              "Suez\n2021"),
        ("bab_el_mandeb_2024",     "BAM\n2024"),
        ("russia_ukraine_gas_2022","RU-UA\n2022"),
    ]:
        r = oos[(oos["event"] == ev_name) & (oos["outcome"] == "brent_fred") &
                (oos["horizon"] == 1) & oos["ok"]]
        if len(r) > 0:
            events.append((ev_label, float(r.iloc[0]["beta_hat"]),
                           float(r.iloc[0]["hac_se"]), False))

    labels = [e[0] for e in events]
    betas  = [e[1] for e in events]
    ses    = [e[2] for e in events]
    is_hormuz = [e[3] for e in events]

    ci_lo = [b - Z95 * s for b, s in zip(betas, ses)]
    ci_hi = [b + Z95 * s for b, s in zip(betas, ses)]
    err_lo = [b - lo for b, lo in zip(betas, ci_lo)]
    err_hi = [hi - b for b, hi in zip(betas, ci_hi)]

    bar_colors = [COLORS["highlight"] if h else COLORS["primary"] for h in is_hormuz]

    fig, ax = plt.subplots(figsize=(5.5, 3.5))

    x = np.arange(len(labels))
    bars = ax.bar(x, betas, color=bar_colors, width=0.55, alpha=0.85, zorder=3)
    ax.errorbar(x, betas,
                yerr=[err_lo, err_hi],
                fmt="none", color="#333333", linewidth=1.4, capsize=5, zorder=4)

    ax.axhline(0, color="#555555", linewidth=0.8)

    # Value annotations
    for xi, (b, lo, hi) in enumerate(zip(betas, ci_lo, ci_hi)):
        sign_tag = "**" if (lo > 0 or hi < 0) else ""
        ax.text(xi, b + max(err_hi) * 0.12, f"{b:+.3f}{sign_tag}",
                ha="center", va="bottom", fontsize=8)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel(r"$\hat{\beta}_{h=1}$ (Brent log-diff, %)")
    ax.set_title("Cross-event: Brent LP-IV β̂ at h=1 trading day\n(95% CI error bars; ** CI excludes zero)",
                 fontsize=9)

    fig.savefig(OUT)
    plt.close(fig)
    print(f"Saved {OUT.relative_to(REPO)}")

    write_fig_lineage(
        artifact_path=OUT,
        artifact_id="fig3_cross_event_brent_h1",
        inputs=[
            {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz_family_b",
             "sha256": "see_lineage_sidecar",
             "role": "Hormuz 2026 Brent h=1 β̂"},
            {"source": "upstream_artifact_id:daily_lp_iv_oos_replication_results_family_b",
             "sha256": "see_lineage_sidecar",
             "role": "OOS Brent h=1 β̂ (Suez, BAM, RU-UA)"},
        ],
        produced_by="code/05_figures/fig03_cross_event_brent.py",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
