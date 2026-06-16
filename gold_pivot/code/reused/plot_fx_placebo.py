"""
Within-FX placebo chart (flagship), rendered from committed FX parquets.

Two-panel figure:
  Top: USD strength against each placebo-trio currency (CAD, JPY, EUR),
       indexed to 100 at the 2026-02-27 pre-anchor, plotted 2026-01-01
       .. 2026-04-30. A rising line = USD appreciating against that
       currency = that currency depreciating. Vertical dashed lines mark
       the 2026-02-28 closure and the 2026-03-11 IEA release.
  Bottom: each currency's event-window USD-appreciation move (% from
       Task 3) as a horizontal bar, annotated with the verified
       net-oil-import exposure class — pairing exposure with response,
       the dose-response made visible (the FX analog of the commodity
       scatter).

Actual FRED data only (no schematic series). Lineage sidecar to the FX
parquets and the placebo panel.

Run: python3 code/10_fx/plot_fx_placebo.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "utils"))
from lineage import write_lineage_header  # noqa: E402

RAW_FX = REPO / "data" / "raw" / "fx"
OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

PRE_ANCHOR = pd.Timestamp("2026-02-27")
PLOT_START = pd.Timestamp("2026-01-01")
PLOT_END = pd.Timestamp("2026-04-30")

TRIO = [
    ("CAD", "fx_cad_usd_fred", True,  "#1f4068", "net exporter"),
    ("EUR", "fx_usd_eur_fred", False, "#f6b352", "net importer (96.6%)"),
    ("JPY", "fx_jpy_usd_fred", True,  "#c44569", "high importer (97%)"),
]


def usd_strength_series(dsid: str, foreign_per_usd: bool) -> pd.DataFrame:
    df = pd.read_parquet(RAW_FX / f"{dsid}.parquet").copy()
    df["d"] = pd.to_datetime(df["date"])
    df["usd"] = df["value"] if foreign_per_usd else 1.0 / df["value"]
    return df[["d", "usd"]].sort_values("d").reset_index(drop=True)


def main() -> int:
    placebo = pd.read_csv(OUT / "fx_placebo_event_window.csv")

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10, 8), gridspec_kw={"height_ratios": [2.4, 1]})

    # Top panel: indexed USD strength
    for cur, dsid, fpu, color, _ in TRIO:
        s = usd_strength_series(dsid, fpu)
        base = float(s[s["d"] <= PRE_ANCHOR].iloc[-1]["usd"])
        sw = s[(s["d"] >= PLOT_START) & (s["d"] <= PLOT_END)].copy()
        sw["idx"] = 100.0 * sw["usd"] / base
        ax1.plot(sw["d"], sw["idx"], color=color, lw=1.5, label=f"USD vs {cur}")
    ax1.axhline(100, color="#999", lw=0.5)
    ax1.axvline(pd.Timestamp("2026-02-28"), color="#222", lw=0.7, ls="--",
                label="Hormuz closure (2026-02-28)")
    ax1.axvline(pd.Timestamp("2026-03-11"), color="#444", lw=0.7, ls=":",
                label="IEA release (2026-03-11)")
    ax1.set_ylabel("USD strength, indexed to 100 at 2026-02-27")
    ax1.set_title("Within-FX placebo: USD strength vs CAD / EUR / JPY around the Hormuz closure\n"
                  "(rising = USD appreciates = that currency depreciates; actual FRED daily data)")
    ax1.legend(loc="upper left", fontsize=8, frameon=True, ncol=2)
    ax1.xaxis.set_major_locator(mdates.MonthLocator())
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

    # Bottom panel: event-window USD-appreciation move paired with exposure
    order = {"CAD": 0, "EUR": 1, "JPY": 2}
    placebo = placebo.sort_values(by="currency", key=lambda c: c.map(order))
    colors = {"CAD": "#1f4068", "EUR": "#f6b352", "JPY": "#c44569"}
    labels = {c: lab for c, _, _, _, lab in TRIO}
    y = np.arange(len(placebo))
    vals = placebo["pct_usd_appreciation"].values
    bars = ax2.barh(y, vals, color=[colors[c] for c in placebo["currency"]],
                    edgecolor="black", linewidth=0.5)
    ax2.set_yticks(y)
    ax2.set_yticklabels([f"{c}\n{labels[c]}" for c in placebo["currency"]], fontsize=8)
    ax2.axvline(0, color="#444", lw=0.6)
    for yi, v in zip(y, vals):
        ax2.annotate(f"{v:+.2f}%", xy=(v, yi),
                     xytext=(4 if v >= 0 else -4, 0), textcoords="offset points",
                     va="center", ha="left" if v >= 0 else "right", fontsize=8)
    ax2.set_xlabel("Event-window USD appreciation vs currency (%)  "
                   "[positive = currency depreciated vs USD]")
    ax2.set_title("Event-window move paired with verified net-oil-import exposure", fontsize=10)

    plt.tight_layout()
    fig_path = OUT / "fig_fx_placebo.pdf"
    plt.savefig(fig_path)
    plt.close()

    write_lineage_header(
        artifact_path=fig_path,
        artifact_id="flagship_fx_placebo_figure",
        inputs=[
            {"source": "upstream_artifact_id:flagship_fx_placebo_event_window",
             "sha256": "see lineage (same session)",
             "role": "event-window move per currency (bottom panel)"},
            {"source": "this_repo_dataset_id:fx_cad_usd_fred",
             "sha256": "see data/raw/manifest.yaml", "role": "CAD USD-strength series"},
            {"source": "this_repo_dataset_id:fx_usd_eur_fred",
             "sha256": "see data/raw/manifest.yaml", "role": "EUR USD-strength series"},
            {"source": "this_repo_dataset_id:fx_jpy_usd_fred",
             "sha256": "see data/raw/manifest.yaml", "role": "JPY USD-strength series"},
        ],
        produced_by="code/10_fx/plot_fx_placebo.py",
        pap_version="exploratory",
        seed=None,
    )
    print(f"wrote {fig_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
