"""E2 descriptive figure — DECOUPLED plotting (reads committed series + result JSON).

Per CLAUDE.md §7, plotting reads committed outputs; it does no estimation. Produces
the blueprint's E2(a) descriptive panel:
  (left)  daily Δlog(gold) vs daily Δ(10y TIPS real yield) over the pre-event
          estimation window, with the OLS line and event-window days highlighted.
  (right) event-window attribution bars: observed gold move vs real-rate /
          breakeven components and the unexplained residual.

Run:  python3 code/experiments/E2_plot.py   ->  results/figures/E2_real_rate_decomposition.png
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parents[2]
FRED_DIR = HERE / "data" / "raw" / "fred_real_rates"
GOLD = HERE / "data" / "raw" / "commodities" / "gold_daily.parquet"
RES = HERE / "results" / "E2_real_rate_decomposition.json"
FIG_DIR = HERE / "results" / "figures"

EST_START, EST_END = pd.Timestamp("2025-09-01"), pd.Timestamp("2026-02-26")
EVENT_FIRST, EVENT_LAST = pd.Timestamp("2026-03-02"), pd.Timestamp("2026-03-06")


def load(p):
    df = pd.read_parquet(p); df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")["value"].astype(float).sort_index()


def main() -> int:
    res = json.loads(RES.read_text())
    gold, real10 = load(GOLD), load(FRED_DIR / "DFII10_daily.parquet")
    dg = np.log(gold).diff().rename("dg")
    dr = real10.diff().rename("dr")
    panel = pd.concat([dg, dr], axis=1, sort=False).dropna()
    est = panel[(panel.index >= EST_START) & (panel.index <= EST_END)]
    ev = panel[(panel.index >= EVENT_FIRST) & (panel.index <= EVENT_LAST)]

    reg = res["primary_regression_10y"]["coef"]
    a, b = reg["const"], reg["d_real10"]
    r2 = res["primary_regression_10y"]["r2"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.6))

    ax1.scatter(est["dr"] * 100, est["dg"] * 100, s=18, alpha=0.6,
                label=f"pre-event daily (n={len(est)})", color="#4477aa")
    ax1.scatter(ev["dr"] * 100, ev["dg"] * 100, s=70, color="#cc3311",
                marker="D", label="event window", zorder=5)
    xs = np.linspace(est["dr"].min(), est["dr"].max(), 50)
    ax1.plot(xs * 100, (a + b * xs) * 100, color="black", lw=1.4,
             label=f"OLS: slope={b:+.3f}, R²={r2:.3f}")
    ax1.axhline(0, color="grey", lw=0.6); ax1.axvline(0, color="grey", lw=0.6)
    ax1.set_xlabel("Δ 10y TIPS real yield (bp/day)")
    ax1.set_ylabel("Δlog gold (%/day)")
    ax1.set_title("E2(a) gold return vs real-yield change\n(pre-event estimation window)")
    ax1.legend(fontsize=8, loc="upper right")

    at = res["primary_attribution_10y"]
    labels = ["observed\ngold move", "real-rate\ncomponent", "breakeven\ncomponent", "residual\n(unexplained)"]
    vals = [at["event_gold_move_dlog"], at["components"]["d_real10"],
            at["components"]["d_be10"], at["residual_excl_intercept"]]
    colors = ["#222222", "#4477aa", "#aa7744", "#cc3311"]
    ax2.bar(labels, [v * 100 for v in vals], color=colors)
    ax2.axhline(0, color="grey", lw=0.6)
    ax2.set_ylabel("event-window move (%)")
    share = at["share_real_rate"]
    ax2.set_title(f"E2(c) attribution of the gold move\nreal-rate share = {share:+.1%} (DISCONFIRM: not the bulk)")
    for i, v in enumerate(vals):
        ax2.text(i, v * 100 + (0.05 if v >= 0 else -0.12), f"{v*100:+.2f}%",
                 ha="center", fontsize=8)

    fig.tight_layout()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out = FIG_DIR / "E2_real_rate_decomposition.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
