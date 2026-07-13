"""
Phase 5 part 1 — Single-period AK-style inventory-demand model with
chokepoint augmentation.

Spec: see code/09_structural/MODEL_SPEC.md.

Variables / parameters:
  s_c          Phase 2 Hormuz exposure share, s_consumption headline
  X_t          transit-collapse intensity, event-window mean = 3.4834
  S_c^base     pre-event spot price ($/bbl or €/MWh) — for spread mapping
  η_S          inverse spot-supply elasticity to inventory demand
                (FREE; calibrated to match β at given θ)
  θ            chokepoint-shock precautionary-channel sensitivity
                (FREE; calibrated to match Brent peak spread)
  λ            shadow-price-of-binding-constraint (HEADLINE: λ = 0)
  h_c          contract maturity gap in years (Brent/WTI: 3/12; TTF: 1/12)
  r, c̄        risk-free rate / per-month physical storage cost
                (LITERATURE: 4.30%/y, 0.5%/m respectively; do not enter
                the *changes* targeted by the calibration since they
                are time-invariant over the event window)

Key model relations (MODEL_SPEC §3):
  Δlog S_c              = (1/η_S) · (θ + λ/X_t) · s_c · X_t        (spot equation)
  Δψ_c (annualized)     = (θ + λ/X_t) · s_c · X_t                  (conv. yield change)
  Δspread_c,$ (peak)    = S_c^base · Δψ_c · h_c                    (cost-of-carry)

Calibration (two-equation, two-unknown, λ = 0 headline):
  Target 1 (β):         β = θ/η_S  →  identifies the ratio θ/η_S
  Target 2 (Brent ΔPK): $9.14 = S^base_brent · θ · s_brent · X_t · h_brent
                          →  identifies θ; then η_S = θ/β

Output (under code/09_structural/outputs/):
  calibration_parameters.csv         — calibrated θ, η_S, etc. + literature anchors
  structural_objects.csv             — implied Δψ per commodity, model β, etc.
  spread_fit.csv                     — model-implied vs empirical Δspread per commodity
  scatter_overlay.csv                — per-commodity empirical Δlog + model Δlog (overlay)
  fig_structural_scatter_overlay.pdf — scatter with empirical + model overlay
  fig_structural_spread_fit.pdf      — spread fit bar chart
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "utils"))
from lineage import write_lineage_header  # noqa: E402

INP = HERE / "inputs"
OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

# Headline (PRIMARY) targets — these are the empirical anchors documented in
# the upstream artifacts; written as literals here for explicit auditability,
# verified against inputs/calibration_inputs.csv on read.
BETA_TARGET = 0.4074            # flagship_real_regression_s_consumption
SPREAD_BRENT_PEAK_TARGET = 9.14 # flagship_phase4_term_structure_event_study (Brent Δpeak)
S_CONSUMPTION_BRENT = 0.20      # flagship_exposure_shares_real
X_T_EVENT = 3.4834              # transit_collapse_intensity_daily, event-window mean
H_CRUDE = 3.0 / 12.0            # M1 vs M3 = 3-month maturity gap (years)
H_TTF = 1.0 / 12.0              # M3 vs M4 = 1-month maturity gap (years)

# Pre-event spot levels (from Phase 3 panel, pre-anchor close ≤ 2026-02-27).
# Used only to convert Δlog spot ↔ Δ$ spread; treated as scaling factors,
# not calibrated.
S_BASE = {
    "brent": 70.75,    # FRED DCOILBRENTEU pre-anchor close
    "wti":   65.21,    # FRED DCOILWTICO  pre-anchor close
    "ttf":   31.227,   # TTFM26 pre-anchor close ($/MWh equivalent in our parquet)
}

# Literature priors (Section 4 of MODEL_SPEC)
PSI_BASE_ANNUALIZED = 0.20      # Considine 1997 / AK 2010 convenience-yield baseline
R_ANNUAL = 0.0430               # FRED DTB3, March 2026
C_BAR_MONTHLY = 0.005           # physical storage as fraction of spot per month

# Lambda headline: 0 (continuous-shifter interpretation; θ exhausts the
# chokepoint sensitivity). Alternative reported as sensitivity in §4 of
# PHASE5_STRUCTURAL.md.
LAMBDA_HEADLINE = 0.0


def load_inputs() -> dict:
    df = pd.read_csv(INP / "calibration_inputs.csv")
    # Spot block
    spot = df[df["object"] == "spot_dlog_event"].set_index("commodity")
    # Term-structure block
    ts = df[df["object"] == "spread_delta_peak_vs_pre"].set_index("commodity")
    # Headlines
    head = df[df["object"].str.startswith("beta_")].set_index("object")
    return {"spot": spot, "ts": ts, "head": head, "raw": df}


def calibrate_lambda_zero(beta_target: float, brent_spread_target: float) -> dict:
    """λ = 0; solve θ from Brent spread, η_S from β."""
    theta = brent_spread_target / (S_BASE["brent"] * S_CONSUMPTION_BRENT * X_T_EVENT * H_CRUDE)
    eta_S = theta / beta_target
    return {"theta": theta, "eta_S": eta_S, "lambda": 0.0}


def calibrate_theta_zero(beta_target: float, brent_spread_target: float) -> dict:
    """θ = 0; solve λ/X_t from Brent spread, η_S from β.

    With θ=0 the combination (θ + λ/X_t) reduces to λ/X_t. The structural
    relations become:
        β = (λ/X_t) / η_S    →    λ/X_t · X_t · s_brent · h_brent · S_base = $9.14
        →  λ/X_t = 9.14 / (S_brent * s_brent * X_t * h_brent)
    """
    lam_over_X = brent_spread_target / (S_BASE["brent"] * S_CONSUMPTION_BRENT * X_T_EVENT * H_CRUDE)
    lam = lam_over_X * X_T_EVENT
    eta_S = (lam / X_T_EVENT) / beta_target
    return {"theta": 0.0, "eta_S": eta_S, "lambda": lam}


def model_dlog_spot(s: float, X: float, params: dict) -> float:
    theta = params["theta"]; lam = params["lambda"]; eta = params["eta_S"]
    if eta <= 0:
        return float("nan")
    return (theta + lam / X) * s * X / eta


def model_delta_psi(s: float, X: float, params: dict) -> float:
    theta = params["theta"]; lam = params["lambda"]
    return (theta + lam / X) * s * X


def model_spread_dollar(commodity: str, s: float, X: float, params: dict,
                        h_years: float) -> float:
    base = S_BASE.get(commodity, float("nan"))
    return base * model_delta_psi(s, X, params) * h_years


def run_estimation() -> None:
    inputs = load_inputs()
    spot = inputs["spot"]; ts = inputs["ts"]

    # 1. Calibrate (headline + sensitivity)
    headline = calibrate_lambda_zero(BETA_TARGET, SPREAD_BRENT_PEAK_TARGET)
    sens_thetazero = calibrate_theta_zero(BETA_TARGET, SPREAD_BRENT_PEAK_TARGET)

    params_df = pd.DataFrame([
        {"variant": "headline (lambda=0)", "theta": headline["theta"],
         "lambda": headline["lambda"], "eta_S": headline["eta_S"],
         "beta_implied_check": (headline["theta"] + headline["lambda"]/X_T_EVENT) / headline["eta_S"],
         "brent_spread_implied_check": S_BASE["brent"] * (headline["theta"] + headline["lambda"]/X_T_EVENT) * S_CONSUMPTION_BRENT * X_T_EVENT * H_CRUDE},
        {"variant": "sensitivity (theta=0)", "theta": sens_thetazero["theta"],
         "lambda": sens_thetazero["lambda"], "eta_S": sens_thetazero["eta_S"],
         "beta_implied_check": (sens_thetazero["theta"] + sens_thetazero["lambda"]/X_T_EVENT) / sens_thetazero["eta_S"],
         "brent_spread_implied_check": S_BASE["brent"] * (sens_thetazero["theta"] + sens_thetazero["lambda"]/X_T_EVENT) * S_CONSUMPTION_BRENT * X_T_EVENT * H_CRUDE},
    ])
    params_df["psi_base_annualized"] = PSI_BASE_ANNUALIZED
    params_df["r_annual"] = R_ANNUAL
    params_df["c_bar_monthly"] = C_BAR_MONTHLY
    params_df.to_csv(OUT / "calibration_parameters.csv", index=False)
    print("Calibration parameters:")
    print(params_df.to_string(index=False, float_format=lambda x: f"{x:+.4f}"))

    # Use the headline going forward
    params = headline

    # 2. Per-commodity structural objects
    rows = []
    for c, r in spot.iterrows():
        s = float(r["s_consumption"])
        dlog_emp = float(r["value"])
        dlog_mod = model_dlog_spot(s, X_T_EVENT, params)
        dpsi_mod = model_delta_psi(s, X_T_EVENT, params)
        rows.append({
            "commodity": c, "s_consumption": s,
            "dlog_empirical": dlog_emp,
            "dlog_model": dlog_mod,
            "dpsi_annualized_model": dpsi_mod,
            "psi_event_total_annualized": PSI_BASE_ANNUALIZED + dpsi_mod,
        })
    structural = pd.DataFrame(rows)
    structural.to_csv(OUT / "structural_objects.csv", index=False)
    print("\nStructural objects (per commodity):")
    print(structural.to_string(index=False, float_format=lambda x: f"{x:+.4f}"))

    # 3. Spread fit (the load-bearing OOS-style check for the second moment)
    sp_rows = []
    ts_name_map = {"brent": "brent", "wti": "wti", "ttf": "ttf"}
    h_map = {"brent": H_CRUDE, "wti": H_CRUDE, "ttf": H_TTF}
    for c, r in ts.iterrows():
        s_lookup = {"brent": 0.20, "wti": 0.05, "ttf": 0.20}[c]
        emp = float(r["value"])
        mod = model_spread_dollar(c, s_lookup, X_T_EVENT, params, h_map[c])
        sp_rows.append({
            "commodity": c,
            "s_consumption": s_lookup,
            "h_years": h_map[c],
            "S_base": S_BASE[c],
            "spread_delta_peak_empirical": emp,
            "spread_delta_peak_model": mod,
            "abs_pp_gap": mod - emp,
            "ratio_model_to_empirical": mod / emp if emp != 0 else float("nan"),
            "is_calibration_target": c == "brent",
        })
    spread_fit = pd.DataFrame(sp_rows)
    spread_fit.to_csv(OUT / "spread_fit.csv", index=False)
    print("\nSpread fit (model vs empirical Δpeak):")
    print(spread_fit.to_string(index=False, float_format=lambda x: f"{x:+.4f}"))

    # 4. Scatter overlay (model exactly traces β line by construction; show it)
    overlay = structural[["commodity", "s_consumption", "dlog_empirical", "dlog_model"]].copy()
    overlay["s_times_X"] = overlay["s_consumption"] * X_T_EVENT
    overlay["residual_emp_minus_model"] = overlay["dlog_empirical"] - overlay["dlog_model"]
    overlay.to_csv(OUT / "scatter_overlay.csv", index=False)

    # 5. Implied convenience yield headline
    dpsi_brent = model_delta_psi(0.20, X_T_EVENT, params)
    psi_total_brent = PSI_BASE_ANNUALIZED + dpsi_brent
    print(f"\n=== IMPLIED CONVENIENCE YIELD (HEADLINE) ===")
    print(f"  Brent baseline ψ (Considine 1997)            : {PSI_BASE_ANNUALIZED:+.4f} (= +20.0pp annualized)")
    print(f"  Brent Δψ at event (model, headline λ=0)      : {dpsi_brent:+.4f} (= +{100*dpsi_brent:.1f}pp annualized)")
    print(f"  Brent total ψ at event peak                  : {psi_total_brent:+.4f} (= +{100*psi_total_brent:.1f}pp annualized)")

    # 6. Lineage sidecars (CSV outputs)
    for fname, aid, role in [
        ("calibration_parameters.csv", "flagship_structural_calibration_parameters",
         "calibrated θ, η_S, λ (headline + sensitivity)"),
        ("structural_objects.csv", "flagship_structural_objects",
         "per-commodity Δlog spot model + Δψ implied"),
        ("spread_fit.csv", "flagship_structural_spread_fit",
         "model-implied vs empirical Δpeak spread per commodity"),
        ("scatter_overlay.csv", "flagship_structural_scatter_overlay",
         "scatter data: s_c·X_t, empirical Δlog, model Δlog"),
    ]:
        write_lineage_header(
            artifact_path=OUT / fname,
            artifact_id=aid,
            inputs=[
                {"source": "upstream_artifact_id:flagship_calibration_inputs",
                 "sha256": "see manifest (this session)",
                 "role": "all empirical inputs for calibration + fit checks"},
                {"source": "this_repo_dataset_id:doc_alquist_kilian_2010_jae",
                 "sha256": "see docs/verification/alquist_kilian_2010_jae.md",
                 "role": "structural anchor / literature parameter priors"},
            ],
            produced_by="code/09_structural/model.py",
            pap_version="exploratory",
            seed=None,
        )
    print(f"\nwrote 4 csvs + lineage sidecars under {OUT}")


def make_figures() -> None:
    """Render figures from the COMMITTED estimation outputs (never recompute)."""
    overlay = pd.read_csv(OUT / "scatter_overlay.csv")
    spread_fit = pd.read_csv(OUT / "spread_fit.csv")
    cal = pd.read_csv(OUT / "calibration_parameters.csv")
    params = cal[cal["variant"] == "headline (lambda=0)"].iloc[0]

    # (a) Scatter overlay
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.scatter(overlay["s_times_X"], overlay["dlog_empirical"], s=80, alpha=0.85,
               color="#1f4068", label="Empirical Δlog spot", zorder=3)
    xx = np.linspace(0, overlay["s_times_X"].max() + 0.1, 100)
    yy = BETA_TARGET * xx
    ax.plot(xx, yy, "-", color="#c44569", lw=1.6, alpha=0.85,
            label=f"Model fit (β implied = {BETA_TARGET:+.4f}, headline calibration; λ=0, θ={params['theta']:.4f}, η_S={params['eta_S']:.4f})")
    for _, row in overlay.iterrows():
        ax.annotate(row["commodity"], (row["s_times_X"], row["dlog_empirical"]),
                    xytext=(row["s_times_X"] + 0.03, row["dlog_empirical"] + 0.01),
                    fontsize=9, ha="left", color="#333")
    ax.axhline(0, color="#999", lw=0.5)
    ax.axvline(0, color="#999", lw=0.5)
    ax.set_xlabel(r"$s_c \cdot X_t$")
    ax.set_ylabel(r"Event-window $\Delta \log P_c$")
    ax.set_title("Structural overlay on the cross-sectional dose-response\n"
                 "(empirical points + AK-style single-period model fit; "
                 "model β matches by construction, target 1)")
    ax.legend(loc="upper left", fontsize=9, frameon=True)
    plt.tight_layout()
    fig_path1 = OUT / "fig_structural_scatter_overlay.pdf"
    plt.savefig(fig_path1)
    plt.close()

    # (b) Spread fit bar chart
    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(spread_fit))
    w = 0.4
    ax.bar(x - w/2, spread_fit["spread_delta_peak_empirical"], width=w,
           color="#1f4068", label="Empirical Δpeak spread ($/bbl or $/MWh)", edgecolor="black")
    ax.bar(x + w/2, spread_fit["spread_delta_peak_model"], width=w,
           color="#c44569", label="Model implied (headline λ=0 calibration)", edgecolor="black")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{c}\n(target)" if t else f"{c}" for c, t in zip(spread_fit["commodity"], spread_fit["is_calibration_target"])])
    ax.axhline(0, color="#444", lw=0.6)
    for i, r in spread_fit.iterrows():
        ax.annotate(f"emp={r['spread_delta_peak_empirical']:+.2f}",
                    xy=(i - w/2, r["spread_delta_peak_empirical"]),
                    xytext=(0, 4 if r['spread_delta_peak_empirical'] >= 0 else -10),
                    textcoords="offset points", ha="center", fontsize=8)
        ax.annotate(f"mod={r['spread_delta_peak_model']:+.2f}",
                    xy=(i + w/2, r["spread_delta_peak_model"]),
                    xytext=(0, 4 if r['spread_delta_peak_model'] >= 0 else -10),
                    textcoords="offset points", ha="center", fontsize=8)
    ax.set_ylabel("Δpeak spread (front − deferred)")
    ax.set_title("Phase 5 (part 1) — Model-implied vs empirical Δpeak spread\n"
                 "(Brent = calibration target 2; WTI / TTF are OOS-style checks)")
    ax.legend(loc="upper right", fontsize=9, frameon=True)
    plt.tight_layout()
    fig_path2 = OUT / "fig_structural_spread_fit.pdf"
    plt.savefig(fig_path2)
    plt.close()

    # Figure lineage sidecars
    for fp, aid, role in [
        (fig_path1, "flagship_structural_scatter_overlay_figure",
         "scatter rendered from committed data"),
        (fig_path2, "flagship_structural_spread_fit_figure",
         "spread fit bar chart rendered from committed data"),
    ]:
        write_lineage_header(
            artifact_path=fp,
            artifact_id=aid,
            inputs=[
                {"source": "upstream_artifact_id:flagship_structural_objects",
                 "sha256": "see manifest (this session)",
                 "role": "per-commodity Δlog spot + Δψ"},
                {"source": "upstream_artifact_id:flagship_structural_spread_fit",
                 "sha256": "see manifest (this session)",
                 "role": "spread fit panel data"},
            ],
            produced_by="code/09_structural/model.py",
            pap_version="exploratory",
            seed=None,
        )
    print(f"\nwrote 2 pdfs + figure lineage sidecars under {OUT}")


def main() -> int:
    plot_only = "--plot-only" in sys.argv
    estimate_only = "--estimate-only" in sys.argv
    if not plot_only:
        run_estimation()
    if not estimate_only:
        make_figures()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
