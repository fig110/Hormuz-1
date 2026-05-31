"""
Phase 3 PRELIMINARY audit — A2 robustness battery (read-only).

Two checks on the existing preliminary specification (no new shares
constructed; no specification search):
  (i)  drop-one-at-a-time LOO: re-estimate β nine times under PRIMARY
       definition (and re-record SE/R²/sign per drop).
  (ii) flagged-only ±50% perturbation: WTI, Diesel, wheat, iron-ore,
       gold get their PRIMARY s_c shifted by ±50% one at a time and
       all-flagged-jointly; refit each time and report β.

Outputs (under code/08_cross_commodity/outputs/, all label PRELIMINARY):
  audit_loo_primary.csv
  audit_perturb_flagged.csv
  audit_summary.txt

This is part of the Part-A audit; does not modify the existing
estimation artifacts. Reads `exposure_shares_preliminary.csv`,
`table_preliminary_cross_section.csv`, and the same X_t artifact the
estimation uses.
"""
from __future__ import annotations
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

REPO = Path(__file__).resolve().parents[2]
CC_OUT = REPO / "code" / "08_cross_commodity" / "outputs"
PANEL_PATH = CC_OUT / "table_preliminary_cross_section.csv"
SHARES_PATH = CC_OUT / "exposure_shares_preliminary.csv"
X_PARQUET = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"

EVENT_FIRST = pd.Timestamp("2026-03-02")
EVENT_LAST = pd.Timestamp("2026-03-06")

FLAGGED = ["wti", "diesel", "cbot_wheat", "iron_ore", "gold"]


def fit_ols(reg: np.ndarray, y: np.ndarray) -> dict:
    X = sm.add_constant(reg)
    f = sm.OLS(y, X).fit(cov_type="HC1")
    return {
        "alpha": float(f.params[0]),
        "beta": float(f.params[1]),
        "se": float(f.bse[1]),
        "t": float(f.tvalues[1]),
        "r2": float(f.rsquared),
        "n": int(f.nobs),
    }


def load_X_t_event_mean() -> float:
    df = pd.read_parquet(X_PARQUET)
    df["d"] = pd.to_datetime(df["date"])
    ev = df[(df["d"] >= EVENT_FIRST) & (df["d"] <= EVENT_LAST)]
    return float(ev["X_PortWatch_tanker"].mean())


def main() -> int:
    panel = pd.read_csv(PANEL_PATH)
    X_t = load_X_t_event_mean()
    print(f"X_t (event-window mean, X_PortWatch_tanker) = {X_t:.4f}")
    print(f"Panel N = {len(panel)}; commodities: {panel['commodity'].tolist()}")

    # Baseline (primary)
    base = fit_ols(
        (panel["s_primary"] * X_t).values,
        panel["dlog"].values,
    )
    print(f"\nBaseline PRIMARY: β={base['beta']:+.4f}  SE={base['se']:.4f}  "
          f"t={base['t']:+.3f}  R²={base['r2']:.3f}  N={base['n']}")

    # === A2 (i) Leave-one-out ===
    rows = []
    for i in range(len(panel)):
        sub = panel.drop(panel.index[i]).reset_index(drop=True)
        fit = fit_ols((sub["s_primary"] * X_t).values, sub["dlog"].values)
        dropped = panel.iloc[i]["commodity"]
        d_beta_pct = (fit["beta"] - base["beta"]) / base["beta"] * 100.0
        rows.append({
            "dropped": dropped,
            "beta": fit["beta"],
            "se": fit["se"],
            "t": fit["t"],
            "r2": fit["r2"],
            "n": fit["n"],
            "delta_beta_pct": d_beta_pct,
            "flag_gt25pct": abs(d_beta_pct) > 25.0,
            "sign_flipped": np.sign(fit["beta"]) != np.sign(base["beta"]),
        })
    loo = pd.DataFrame(rows)
    print("\n=== LOO (PRIMARY) ===")
    print(loo.to_string(index=False, float_format=lambda x: f"{x:+.4f}"))
    loo.to_csv(CC_OUT / "audit_loo_primary.csv", index=False)

    # === A2 (ii) ±50% perturbation of flagged s_c ===
    base_s_primary = {row["commodity"]: row["s_primary"] for _, row in panel.iterrows()}

    def perturb_and_fit(perturb_map: dict[str, float]) -> dict:
        s = np.array(panel["s_primary"].tolist(), dtype=float)
        for c, factor in perturb_map.items():
            idx = panel.index[panel["commodity"] == c][0]
            s[idx] = base_s_primary[c] * factor
        fit = fit_ols(s * X_t, panel["dlog"].values)
        return fit

    perturb_rows = []
    for c in FLAGGED:
        s_base = base_s_primary[c]
        for label, factor in [("-50%", 0.5), ("+50%", 1.5)]:
            fit = perturb_and_fit({c: factor})
            note = ""
            if s_base == 0.0:
                note = "s_base=0 → ±50% has no effect (0 is a fixed point)"
            d_beta_pct = (fit["beta"] - base["beta"]) / base["beta"] * 100.0
            perturb_rows.append({
                "scenario": f"{c} {label}",
                "s_base": s_base,
                "s_new": s_base * factor,
                "beta": fit["beta"],
                "se": fit["se"],
                "t": fit["t"],
                "r2": fit["r2"],
                "delta_beta_pct": d_beta_pct,
                "sign_flipped": np.sign(fit["beta"]) != np.sign(base["beta"]),
                "note": note,
            })

    # Joint: all flagged at -50% / +50% / mixed-worst-case
    for label, factor in [("ALL-FLAGGED -50%", 0.5), ("ALL-FLAGGED +50%", 1.5)]:
        fit = perturb_and_fit({c: factor for c in FLAGGED})
        d_beta_pct = (fit["beta"] - base["beta"]) / base["beta"] * 100.0
        perturb_rows.append({
            "scenario": label,
            "s_base": np.nan,
            "s_new": np.nan,
            "beta": fit["beta"],
            "se": fit["se"],
            "t": fit["t"],
            "r2": fit["r2"],
            "delta_beta_pct": d_beta_pct,
            "sign_flipped": np.sign(fit["beta"]) != np.sign(base["beta"]),
            "note": ("WTI×0.5/1.5, Diesel×0.5/1.5; wheat/iron-ore/gold s=0 "
                      "unchanged by multiplicative scaling"),
        })

    # Worst-case: WTI=0, Diesel=0 (zero-out the two non-zero flagged)
    fit_zero = perturb_and_fit({"wti": 0.0, "diesel": 0.0})
    d_beta_pct = (fit_zero["beta"] - base["beta"]) / base["beta"] * 100.0
    perturb_rows.append({
        "scenario": "WTI=0 AND Diesel=0",
        "s_base": np.nan,
        "s_new": 0.0,
        "beta": fit_zero["beta"],
        "se": fit_zero["se"],
        "t": fit_zero["t"],
        "r2": fit_zero["r2"],
        "delta_beta_pct": d_beta_pct,
        "sign_flipped": np.sign(fit_zero["beta"]) != np.sign(base["beta"]),
        "note": ("worst-case: treat both non-zero flagged commodities as "
                  "no-exposure (s=0); β driven only by Brent, TTF, JKM "
                  "vs the four s=0 anchors"),
    })

    perturb = pd.DataFrame(perturb_rows)
    print("\n=== FLAGGED ±50% PERTURBATION (PRIMARY) ===")
    print(perturb.to_string(index=False, float_format=lambda x: f"{x:+.4f}"))
    perturb.to_csv(CC_OUT / "audit_perturb_flagged.csv", index=False)

    # === Summary report ===
    sign_flips_loo = int(loo["sign_flipped"].sum())
    sign_flips_perturb = int(perturb["sign_flipped"].sum())
    big_moves_loo = loo[loo["flag_gt25pct"]][["dropped", "beta", "delta_beta_pct"]]
    beta_range_loo = (loo["beta"].min(), loo["beta"].max())
    beta_range_perturb = (perturb["beta"].min(), perturb["beta"].max())

    with open(CC_OUT / "audit_summary.txt", "w") as f:
        f.write("PRELIMINARY Phase 3 — A2 robustness audit\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"X_t (event-window mean, X_PortWatch_tanker) = {X_t:.4f}\n")
        f.write(f"Baseline PRIMARY: β = {base['beta']:+.4f}  HC1 SE = {base['se']:.4f}  "
                  f"t = {base['t']:+.3f}  R² = {base['r2']:.3f}  N = {base['n']}\n\n")
        f.write("--- A2(i) leave-one-out ---\n")
        f.write(f"β range across 9 LOO fits: [{beta_range_loo[0]:+.4f}, {beta_range_loo[1]:+.4f}]\n")
        f.write(f"Sign flips: {sign_flips_loo} / 9\n")
        f.write(f"Drops moving β by >25% of baseline:\n")
        if big_moves_loo.empty:
            f.write("  (none)\n")
        else:
            f.write(big_moves_loo.to_string(index=False) + "\n")
        f.write("\n")
        f.write("--- A2(ii) flagged ±50% perturbation ---\n")
        f.write(f"β range across perturbations (incl. worst-case zero-out): "
                  f"[{beta_range_perturb[0]:+.4f}, {beta_range_perturb[1]:+.4f}]\n")
        f.write(f"Sign flips: {sign_flips_perturb} / {len(perturb)}\n")
        f.write("\nWorst-case WTI=0 AND Diesel=0:\n")
        worst = perturb[perturb["scenario"] == "WTI=0 AND Diesel=0"].iloc[0]
        f.write(f"  β = {worst['beta']:+.4f}  HC1 SE = {worst['se']:.4f}  "
                  f"t = {worst['t']:+.3f}  R² = {worst['r2']:.3f}\n")
        f.write(f"  → Δβ = {worst['delta_beta_pct']:+.2f}% of baseline\n")
        f.write("\n--- Verdict on robustness ---\n")
        survives_sign = sign_flips_loo == 0 and sign_flips_perturb == 0
        survives_magnitude = (beta_range_loo[0] > 0
                                and beta_range_perturb[0] > 0
                                and beta_range_loo[0] > 0.5 * base["beta"]
                                and beta_range_perturb[0] > 0.5 * base["beta"])
        f.write(f"  Sign survives all perturbations: {survives_sign}\n")
        f.write(f"  β stays > 0.5 × baseline in all perturbations: {survives_magnitude}\n")

    print(f"\nWrote audit_loo_primary.csv, audit_perturb_flagged.csv, audit_summary.txt")
    print(f"  → LOO β range: [{beta_range_loo[0]:+.4f}, {beta_range_loo[1]:+.4f}]; sign flips: {sign_flips_loo}/9")
    print(f"  → Perturbation β range: [{beta_range_perturb[0]:+.4f}, {beta_range_perturb[1]:+.4f}]; sign flips: {sign_flips_perturb}/{len(perturb)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
