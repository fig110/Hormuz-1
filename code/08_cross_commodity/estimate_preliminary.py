"""
PRELIMINARY cross-sectional dose-response estimation (Phase 2+3 first look).

Specification (per Phase 1+ design):
    Δlog P_{c, event} = α + β · (s_c · X_t) + ε
    c = 9 commodities (TTF uses ROLL-CLEAN Jun-2026 fixed contract per §9
                       PI direction; reference continuous TTF=F excluded)
    Δlog basis:  pre-anchor = last close ≤ 2026-02-27
                 event mean = mean close over 2026-03-02 → 2026-03-06 (5 sessions)
    X_t:         data/processed/transit_collapse_intensity_daily.parquet,
                 X_PortWatch_tanker column, event-window mean
                 (NOTE: this artifact is READ-ONLY — produced by code/02_impute,
                 which the Phase 2+3 prelim prompt explicitly forbids modifying)
    s_c:         from exposure_shares.build_shares(); two definitions
                 (PRIMARY and ALTERNATIVE) for the prompt's sensitivity check

Outputs (under code/08_cross_commodity/outputs/):
    table_preliminary_cross_section.csv      — per-commodity Δlog, s_c, regressor
    regression_preliminary_primary.txt        — β, SE, scatter coords (primary)
    regression_preliminary_alternative.txt    — β, SE, scatter coords (alternative)
    fig_preliminary_doseresponse.pdf          — scatter with commodity labels
    gas_placebo_preliminary.csv               — HH vs JKM vs TTF three-way

This is a PRELIMINARY pass. Inference is intentionally rough (HC1 SE only;
no small-J wild-cluster bootstrap — that is deferred to the real Phase 3).
The verdict logic in §verdict() below classifies STRONG / MARGINAL / ABSENT
on a transparent rule: STRONG = β > 0 AND HC1 t > 2 AND R² > 0.7;
MARGINAL = β > 0 AND HC1 t > 1; ABSENT = β ≤ 0 OR t < 1 OR sign-flip across
primary/alternative.
"""
from __future__ import annotations
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
from exposure_shares import build_shares  # noqa: E402

OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

PRE_ANCHOR_CUTOFF = pd.Timestamp("2026-02-27")
EVENT_FIRST = pd.Timestamp("2026-03-02")
EVENT_LAST = pd.Timestamp("2026-03-06")


def event_window_dlog(parquet_path: Path) -> tuple[float, float, float]:
    """Return (pre_anchor_value, event_mean, dlog)."""
    df = pd.read_parquet(parquet_path)
    df["d"] = pd.to_datetime(df["date"])
    pre = df[df["d"] <= PRE_ANCHOR_CUTOFF]
    ev = df[(df["d"] >= EVENT_FIRST) & (df["d"] <= EVENT_LAST)]
    pre_val = float(pre.iloc[-1]["value"])
    ev_val = float(ev["value"].mean())
    return pre_val, ev_val, float(np.log(ev_val / pre_val))


def load_X_t_event_mean() -> float:
    """Mean X_PortWatch_tanker over the event window."""
    p = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"
    df = pd.read_parquet(p)
    df["d"] = pd.to_datetime(df["date"])
    ev = df[(df["d"] >= EVENT_FIRST) & (df["d"] <= EVENT_LAST)]
    return float(ev["X_PortWatch_tanker"].mean())


def commodity_path(dataset_id: str) -> Path:
    # Map dataset_id to file path
    name_map = {
        "brent_daily_fred":              "brent_daily.parquet",
        "wti_daily_fred":                "wti_daily.parquet",
        "henry_hub_daily_fred":          "henry_hub_daily.parquet",
        "diesel_daily_fred":             "diesel_daily.parquet",
        "ttf_jun26_daily_analysis":      "ttf_jun26_daily.parquet",
        "jkm_daily_proxy":               "jkm_daily.parquet",
        "cbot_wheat_daily_yfinance":     "cbot_wheat_daily.parquet",
        "iron_ore_daily_proxy":          "iron_ore_daily.parquet",
        "gold_daily_comex":              "gold_daily.parquet",
    }
    return REPO / "data" / "raw" / "commodities" / name_map[dataset_id]


def run_regression(s_col: str, panel: pd.DataFrame, X_t: float) -> dict:
    panel = panel.copy()
    panel["regressor"] = panel[s_col] * X_t
    y = panel["dlog"].values
    X = sm.add_constant(panel["regressor"].values)
    fit = sm.OLS(y, X).fit(cov_type="HC1")
    return {
        "beta": float(fit.params[1]),
        "se": float(fit.bse[1]),
        "t": float(fit.tvalues[1]),
        "alpha": float(fit.params[0]),
        "r2": float(fit.rsquared),
        "n": int(fit.nobs),
        "fit": fit,
    }


def verdict_label(r_primary: dict, r_alt: dict) -> str:
    sign_consistent = (np.sign(r_primary["beta"]) == np.sign(r_alt["beta"]))
    if not sign_consistent or r_primary["beta"] <= 0:
        return "ABSENT"
    t_min = min(abs(r_primary["t"]), abs(r_alt["t"]))
    r2_min = min(r_primary["r2"], r_alt["r2"])
    if t_min > 2.0 and r2_min > 0.7:
        return "STRONG"
    if t_min > 1.0:
        return "MARGINAL"
    return "ABSENT"


def main() -> int:
    # 1. Build the panel
    shares = build_shares()
    print("PRELIMINARY exposure-share table:")
    print(shares[["commodity", "dataset_id", "s_primary", "s_alternative"]].to_string(index=False))

    X_t = load_X_t_event_mean()
    print(f"\nX_t (event-window mean, X_PortWatch_tanker): {X_t:.4f}")

    rows = []
    for _, row in shares.iterrows():
        path = commodity_path(row["dataset_id"])
        pre, ev, dlog = event_window_dlog(path)
        rows.append({
            "commodity": row["commodity"],
            "dataset_id": row["dataset_id"],
            "pre_anchor": pre,
            "event_mean": ev,
            "dlog": dlog,
            "s_primary": row["s_primary"],
            "s_alternative": row["s_alternative"],
        })
    panel = pd.DataFrame(rows)
    panel["reg_primary"] = panel["s_primary"] * X_t
    panel["reg_alternative"] = panel["s_alternative"] * X_t

    print("\nPanel (per-commodity event-window Δlog and regressors):")
    print(panel[["commodity", "pre_anchor", "event_mean", "dlog",
                  "s_primary", "s_alternative", "reg_primary", "reg_alternative"]].to_string(index=False, float_format=lambda x: f"{x:.4f}"))

    panel.to_csv(OUT / "table_preliminary_cross_section.csv", index=False)

    # 2. Run regressions
    r_primary = run_regression("s_primary", panel, X_t)
    r_alt = run_regression("s_alternative", panel, X_t)

    print("\n=== Regression: PRIMARY share definition ===")
    print(f"  Δlog ~ α + β · (s_c · X_t),  X_t = {X_t:.4f}")
    print(f"  β = {r_primary['beta']:+.4f}  HC1 SE = {r_primary['se']:.4f}  t = {r_primary['t']:+.3f}")
    print(f"  α = {r_primary['alpha']:+.4f}   R² = {r_primary['r2']:.3f}   N = {r_primary['n']}")
    print(f"  Implied event-window log-return per unit of (s·X) = {r_primary['beta']:+.4f}")
    print(f"  Implied event-window log-return for s=0.20 commodity ≈ "
          f"{0.20 * X_t * r_primary['beta'] + r_primary['alpha']:+.4f} "
          f"= {100*(np.exp(0.20 * X_t * r_primary['beta'] + r_primary['alpha']) - 1):+.2f}%")
    with open(OUT / "regression_preliminary_primary.txt", "w") as f:
        f.write(str(r_primary["fit"].summary()))
        f.write(f"\n\nPRELIMINARY — single-pass OLS with HC1. Wild-cluster bootstrap deferred.\n")
        f.write(f"\npanel:\n{panel.to_string(index=False)}\n")

    print("\n=== Regression: ALTERNATIVE share definition ===")
    print(f"  β = {r_alt['beta']:+.4f}  HC1 SE = {r_alt['se']:.4f}  t = {r_alt['t']:+.3f}")
    print(f"  α = {r_alt['alpha']:+.4f}   R² = {r_alt['r2']:.3f}   N = {r_alt['n']}")
    with open(OUT / "regression_preliminary_alternative.txt", "w") as f:
        f.write(str(r_alt["fit"].summary()))
        f.write(f"\n\nPRELIMINARY — alternative (seaborne-share) definition.\n")
        f.write(f"\npanel:\n{panel.to_string(index=False)}\n")

    # 3. Gas placebo three-way (the spine)
    gas = panel[panel["commodity"].isin(["henry_hub", "jkm", "ttf_jun26"])].copy()
    print("\n=== GAS PLACEBO (THE SPINE) ===")
    print(gas[["commodity", "dataset_id", "pre_anchor", "event_mean", "dlog"]].to_string(index=False))
    hh_dlog = float(gas[gas["commodity"] == "henry_hub"]["dlog"].iloc[0])
    jkm_dlog = float(gas[gas["commodity"] == "jkm"]["dlog"].iloc[0])
    ttf_dlog = float(gas[gas["commodity"] == "ttf_jun26"]["dlog"].iloc[0])
    print(f"\n  Henry Hub Δlog: {hh_dlog:+.4f} ({100*hh_dlog:+.2f}%)")
    print(f"  JKM        Δlog: {jkm_dlog:+.4f} ({100*jkm_dlog:+.2f}%)  [ROLL-UNVERIFIED — naive series]")
    print(f"  TTF (M26)  Δlog: {ttf_dlog:+.4f} ({100*ttf_dlog:+.2f}%)  [roll-clean analysis primitive]")
    print(f"  Differentials:")
    print(f"    JKM − HH = {jkm_dlog - hh_dlog:+.4f} ({100*(jkm_dlog - hh_dlog):+.2f} pp)")
    print(f"    TTF − HH = {ttf_dlog - hh_dlog:+.4f} ({100*(ttf_dlog - hh_dlog):+.2f} pp)")
    print(f"    JKM − TTF = {jkm_dlog - ttf_dlog:+.4f} ({100*(jkm_dlog - ttf_dlog):+.2f} pp)")

    gas_out = gas[["commodity", "dataset_id", "pre_anchor", "event_mean", "dlog"]].copy()
    gas_out["delta_vs_henry_hub_dlog"] = gas_out["dlog"] - hh_dlog
    gas_out.to_csv(OUT / "gas_placebo_preliminary.csv", index=False)

    # 4. Scatter figure
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(panel["reg_primary"], panel["dlog"], s=80, alpha=0.85,
                color="#1f4068", zorder=3)
    # Fitted line
    xx = np.linspace(panel["reg_primary"].min() - 0.05,
                      panel["reg_primary"].max() + 0.05, 100)
    yy = r_primary["alpha"] + r_primary["beta"] * xx
    ax.plot(xx, yy, "-", color="#c44569", lw=1.5, alpha=0.8,
             label=f"OLS fit (primary):  β = {r_primary['beta']:+.4f} (HC1 SE {r_primary['se']:.4f}, t={r_primary['t']:+.2f})")
    # Labels per point
    LABEL_OFFSET = {
        "brent":      (0.06, 0.01),
        "wti":        (0.04, 0.012),
        "henry_hub":  (-0.05, -0.02),
        "diesel":     (0.05, 0.01),
        "ttf_jun26":  (-0.10, 0.025),
        "jkm":        (0.05, 0.02),
        "cbot_wheat": (-0.10, 0.015),
        "iron_ore":   (-0.08, -0.020),
        "gold":       (0.05, -0.020),
    }
    for _, r in panel.iterrows():
        off = LABEL_OFFSET.get(r["commodity"], (0.03, 0.01))
        ax.annotate(r["commodity"], (r["reg_primary"], r["dlog"]),
                     xytext=(r["reg_primary"] + off[0], r["dlog"] + off[1]),
                     fontsize=9, ha="left", color="#333")
    ax.axhline(0, color="#999", lw=0.5)
    ax.axvline(0, color="#999", lw=0.5)
    ax.set_xlabel("$s_c \\cdot X_t$ (exposure × shock intensity, event-window mean)")
    ax.set_ylabel("Event-window $\\Delta \\log P_{c}$ (2026-03-02→2026-03-06 vs ≤2026-02-27)")
    ax.set_title("PRELIMINARY — Cross-commodity dose-response (Hormuz 2026-02-28 shock)\n"
                  "(9 series; PI sign-off required before this becomes a headline estimate)")
    ax.legend(loc="upper left", fontsize=9, frameon=True)
    plt.tight_layout()
    plt.savefig(OUT / "fig_preliminary_doseresponse.pdf")
    plt.close()
    print(f"\nWrote {OUT / 'fig_preliminary_doseresponse.pdf'}")

    # 5. Verdict
    v = verdict_label(r_primary, r_alt)
    print(f"\n=== VERDICT: {v} ===")
    print(f"  primary β={r_primary['beta']:+.4f} (t={r_primary['t']:+.2f}, R²={r_primary['r2']:.3f})")
    print(f"  alt     β={r_alt['beta']:+.4f} (t={r_alt['t']:+.2f}, R²={r_alt['r2']:.3f})")
    print(f"  sign-consistent: {np.sign(r_primary['beta']) == np.sign(r_alt['beta'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
