"""Regenerate the flagship JCM figures whose baked-in titles carried banned
phrasing, plus the within-energy scatter --- data-identical (same committed
inputs), title-only changes, written directly into papers/flagship/jcm/figures/.

Does NOT edit any frozen plotting script; reads the committed CSV/parquet inputs
and re-renders. Produces:
  fig_real_doseresponse_s_consumption.pdf  -> "Cross-sectional exposure contrast"
  fig_structural_scatter_overlay.pdf       -> "Illustrative inventory-demand overlay"
  fig_fx_safehaven.pdf                     -> "Safe-haven check" (renamed from _placebo)
  fig_within_energy_scatter.pdf            -> "Within the energy complex (N=5)"

Run: python3 code/scripts/regen_flagship_figures.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / "papers" / "flagship" / "replication"
X08 = PKG / "code" / "08_cross_commodity" / "outputs"
X09 = PKG / "code" / "09_structural" / "outputs"
RAW_FX = PKG / "data" / "raw" / "fx"
FIG = REPO / "papers" / "flagship" / "jcm" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

ENERGY = ["brent", "wti", "diesel", "ttf_jun26", "jkm"]


def fig_crosssection():
    # HEADLINE panel = eight commodities (JKM excluded); slope must match the
    # frozen 8-panel base beta = +0.4374, not the nine-panel +0.4074.
    p = pd.read_csv(X08 / "table_real_cross_section.csv")
    p = p[p["commodity"] != "jkm"].reset_index(drop=True)
    x = p["reg_s_consumption"].values.astype(float)
    y = p["dlog"].values.astype(float)
    exp = p["s_consumption"].values.astype(float) > 0
    coef = np.polyfit(x, y, 1)
    xs = np.linspace(x.min() - 0.05, x.max() + 0.1, 50)
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(xs, np.polyval(coef, xs), color="#b0b0b0", lw=1.5, ls="--", zorder=1,
            label=f"OLS slope = {coef[0]:+.4f}  (N=8, JKM excluded)")
    ax.scatter(x[exp], y[exp], s=70, color="#1f4e79", zorder=3, label="Hormuz-exposed")
    ax.scatter(x[~exp], y[~exp], s=70, color="#c0504d", zorder=3, label="unexposed")
    for xi, yi, c in zip(x, y, p["commodity"]):
        ax.annotate(c.replace("_jun26", ""), (xi, yi), textcoords="offset points",
                    xytext=(6, 4), fontsize=8)
    ax.axhline(0, color="#999", lw=0.5)
    ax.set_xlabel(r"$s_c \cdot X_t$ (exposure $\times$ shock intensity)")
    ax.set_ylabel(r"Event-window $\Delta\log P_c$")
    ax.set_title("Cross-sectional exposure contrast (consumption shares)")
    ax.legend(loc="upper left", fontsize=9, frameon=True)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG / "fig_real_doseresponse_s_consumption.pdf")
    plt.close(fig)


def fig_structural():
    d = pd.read_csv(X09 / "scatter_overlay.csv").sort_values("s_times_X")
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(d["s_times_X"], d["dlog_empirical"], s=70, color="#1f4e79",
               zorder=3, label="empirical")
    ax.plot(d["s_times_X"], d["dlog_model"], color="#c0504d", lw=1.6,
            label="model-implied ($\\lambda=0$ calibration)")
    for xi, yi, c in zip(d["s_times_X"], d["dlog_empirical"], d["commodity"]):
        ax.annotate(c.replace("_jun26", ""), (xi, yi), textcoords="offset points",
                    xytext=(6, 4), fontsize=8)
    ax.set_xlabel(r"$s_c \cdot X_t$")
    ax.set_ylabel(r"Event-window $\Delta\log P_c$")
    ax.set_title("Illustrative inventory-demand overlay (calibrated to the nine-panel)")
    ax.legend(loc="upper left", fontsize=9, frameon=True)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG / "fig_structural_scatter_overlay.pdf")
    plt.close(fig)


def fig_within_energy():
    p = pd.read_csv(X08 / "table_real_cross_section.csv")
    row0 = p[p["s_consumption"] > 0].iloc[0]
    X_t = float(row0["reg_s_consumption"] / row0["s_consumption"])
    en = p[p["commodity"].isin(ENERGY)].set_index("commodity").loc[ENERGY].reset_index()
    x = (en["s_consumption"].values * X_t).astype(float)
    y = en["dlog"].values.astype(float)
    coef = np.polyfit(x, y, 1)
    r2 = 1 - ((y - np.polyval(coef, x)) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    xs = np.linspace(x.min() - 0.05, x.max() + 0.05, 50)
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    ax.plot(xs, np.polyval(coef, xs), color="#b0b0b0", lw=1.6, ls="--",
            label=f"within-energy OLS ($\\beta={coef[0]:+.2f}$, $R^2$={r2:.2f}; not sig.)")
    ax.scatter(x, y, s=75, color="#1f4e79", zorder=3)
    labels = {"brent": "Brent", "wti": "WTI", "diesel": "Diesel",
              "ttf_jun26": "TTF (M3)", "jkm": "JKM"}
    for xi, yi, c in zip(x, y, en["commodity"]):
        ax.annotate(labels[c], (xi, yi), textcoords="offset points",
                    xytext=(6, 6 if c != "brent" else -14), fontsize=9)
    same = en[en["s_consumption"] == 0.20]
    if len(same) == 2:
        ax.axvline(0.20 * X_t, color="#d98c00", lw=0.8, ls=":", alpha=0.7)
        ax.annotate("same $s_c=0.20$:\nTTF above, Brent below", (0.20 * X_t, 0.30),
                    fontsize=8, color="#d98c00", ha="center")
    ax.set_xlabel(r"$s_c \cdot X_t$ (exposure $\times$ shock intensity)")
    ax.set_ylabel(r"Event-window $\Delta\log P_c$")
    ax.set_title("Within the energy complex (N=5):\npositive, not distinguishable from zero",
                 fontsize=11)
    ax.legend(loc="lower right", fontsize=8, frameon=True)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG / "fig_within_energy_scatter.pdf")
    plt.close(fig)


def fig_fx():
    PRE = pd.Timestamp("2026-02-27")
    S, E = pd.Timestamp("2026-01-01"), pd.Timestamp("2026-04-30")
    TRIO = [("CAD", "fx_cad_usd_fred", True, "#1f4068", "net exporter"),
            ("EUR", "fx_usd_eur_fred", False, "#f6b352", "net importer (96.6%)"),
            ("JPY", "fx_jpy_usd_fred", True, "#c44569", "high importer (97%)")]
    placebo = pd.read_csv(PKG / "code" / "10_fx" / "outputs" / "fx_placebo_event_window.csv")
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8),
                                   gridspec_kw={"height_ratios": [2.4, 1]})
    for cur, dsid, fpu, color, _ in TRIO:
        df = pd.read_parquet(RAW_FX / f"{dsid}.parquet").copy()
        df["d"] = pd.to_datetime(df["date"])
        df["usd"] = df["value"] if fpu else 1.0 / df["value"]
        df = df.sort_values("d")
        base = float(df[df["d"] <= PRE].iloc[-1]["usd"])
        sw = df[(df["d"] >= S) & (df["d"] <= E)].copy()
        ax1.plot(sw["d"], 100.0 * sw["usd"] / base, color=color, lw=1.5, label=f"USD vs {cur}")
    ax1.axhline(100, color="#999", lw=0.5)
    ax1.axvline(pd.Timestamp("2026-02-28"), color="#222", lw=0.7, ls="--", label="Hormuz closure")
    ax1.axvline(pd.Timestamp("2026-03-11"), color="#444", lw=0.7, ls=":", label="IEA release")
    ax1.set_ylabel("USD strength, indexed to 100 at 2026-02-27")
    ax1.set_title("Safe-haven check: USD strength vs CAD / EUR / JPY around the Hormuz closure\n"
                  "(rising = USD appreciates = that currency depreciates; FRED daily data)")
    ax1.legend(loc="upper left", fontsize=8, frameon=True, ncol=2)
    ax1.xaxis.set_major_locator(mdates.MonthLocator())
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    order = {"CAD": 0, "EUR": 1, "JPY": 2}
    placebo = placebo.sort_values(by="currency", key=lambda c: c.map(order))
    colors = {"CAD": "#1f4068", "EUR": "#f6b352", "JPY": "#c44569"}
    labels = {c: lab for c, _, _, _, lab in TRIO}
    y = np.arange(len(placebo))
    vals = placebo["pct_usd_appreciation"].values
    ax2.barh(y, vals, color=[colors[c] for c in placebo["currency"]],
             edgecolor="black", linewidth=0.5)
    ax2.set_yticks(y)
    ax2.set_yticklabels([f"{c}\n{labels[c]}" for c in placebo["currency"]], fontsize=8)
    ax2.axvline(0, color="#444", lw=0.6)
    for yi, v in zip(y, vals):
        ax2.annotate(f"{v:+.2f}%", xy=(v, yi), xytext=(4 if v >= 0 else -4, 0),
                     textcoords="offset points", va="center",
                     ha="left" if v >= 0 else "right", fontsize=8)
    ax2.set_xlabel("Event-window USD appreciation vs currency (%)  [positive = currency depreciated]")
    ax2.set_title("Event-window move paired with verified net-oil-import exposure", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "fig_fx_safehaven.pdf")
    plt.close(fig)


def fig_decomp():
    # Fig 6: channel decomposition. Clean title -- "central mapping", not
    # "headline" (which now means the 8-panel). Data-identical.
    d = pd.read_csv(X09 / "decomposition_per_commodity.csv")
    order = ["brent", "wti", "diesel", "ttf_jun26", "jkm"]
    d = d.set_index("commodity").loc[[c for c in order if c in set(d["commodity"])]].reset_index()
    x = np.arange(len(d))
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(x, d["dlog_continuous"], color="#1f3b63", edgecolor="black", lw=0.5,
           label=f"exposure-intensity channel ({d['pct_continuous'].mean():.1f}% avg)")
    ax.bar(x, d["dlog_binding"], bottom=d["dlog_continuous"], color="#c44569",
           edgecolor="black", lw=0.5,
           label=f"binding-constraint channel ({d['pct_binding'].mean():.1f}% avg)")
    for xi, ye in zip(x, d["dlog_empirical"]):
        ax.plot([xi - 0.4, xi + 0.4], [ye, ye], color="black", lw=2,
                label="empirical $\\Delta\\log$" if xi == 0 else None)
    ax.set_xticks(x)
    ax.set_xticklabels(d["commodity"].str.replace("_jun26", ""), rotation=20)
    ax.set_ylabel(r"Event-window $\Delta\log P_c$")
    ax.set_title("Channel decomposition at the central mapping "
                 "($f_{restore}=44\\%$; $\\theta=0.714$, $\\lambda=0.097$, $\\eta_S=1.821$)")
    ax.legend(loc="upper left", fontsize=8, frameon=True)
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIG / "fig_part2_decomposition.pdf")
    plt.close(fig)


def main():
    fig_crosssection()
    fig_structural()
    fig_within_energy()
    fig_fx()
    fig_decomp()
    print("regenerated 5 figures into", FIG)


if __name__ == "__main__":
    main()
