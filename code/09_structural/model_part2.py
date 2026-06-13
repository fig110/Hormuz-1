"""
Phase 5 part 2 — Two-period AK model with IEA-release identifying moment.

Sibling to model.py (part 1). Part 1's single-period calibration is not
modified; this file extends to two periods and adds the IEA-release moment.

Identification (MODEL_SPEC_PART2 §3-§4):
  Targets:
    M1: β empirical (s_consumption headline)              = +0.4074
    M2: Brent M1-M3 Δpeak spread (period 1)               = +$9.14
    M3: Brent M1-M3 Δrelease-day spread (period 2)        = +$5.27
  Parameters:
    θ, λ, η_S    (just-identified)
  Approach:
    θ          = (Δspread_1 − Δspread_2) / [S_base · s · h · (X_1 − X_2)]
    λ          = Δspread_2 / [S_base · s · h] − θ · X_2
    η_S        = (θ + λ/X_1) / β

X_1 = X_t event-window mean = 3.4834 (from data/processed/
transit_collapse_intensity_daily.parquet, READ-ONLY).
X_2 = X_t expectation post-IEA release; MAPPING from MODEL_SPEC_PART2 §2:
  X_2 = X_1 · (1 − f_restore), where f_restore is the IEA-release-to-flow
  restoration fraction. Central value f_restore = 0.44 (= 400 mb / 90 days
  / 10 mb/d disruption per IEA OMR Mar-2026).

Outputs (under code/09_structural/outputs/):
  calibration_parameters_part2.csv       — (θ, λ, η_S) across mapping sensitivity
  decomposition_per_commodity.csv        — continuous vs binding channel shares
  fig_part2_decomposition.pdf            — stacked-bar decomposition figure
  fig_part2_sensitivity.pdf              — (θ, λ) vs restoration fraction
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

OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

# Empirical anchors (literals — verified against committed upstreams)
BETA_TARGET = 0.4074                     # flagship_real_regression_s_consumption
SPREAD_BRENT_PEAK = 9.14                 # Phase 4, Δpeak vs pre, 2026-03-09
SPREAD_BRENT_RELEASE_DAY = 5.27          # Phase 4, value on 2026-03-11
S_BRENT = 0.20                           # flagship_exposure_shares_real, s_consumption
S_BASE_BRENT = 70.75                     # PHASE3_REAL panel pre-anchor close
X_1_EVENT = 3.4834                       # transit_collapse_intensity_daily event mean
H_CRUDE = 3.0 / 12.0                     # M1 vs M3 maturity gap (years)
X_BAR = 1.0                              # MODEL_SPEC §4 binding threshold (part 1)
PSI_BASE_ANNUALIZED = 0.20               # Considine 1997 / AK 2010 baseline

# Per-commodity panel for decomposition (s_consumption headline)
PANEL = [
    ("brent",       0.20, 0.1788),
    ("wti",         0.05, 0.1573),
    ("diesel",      0.10, 0.2242),
    ("henry_hub",   0.00, 0.0007),
    ("ttf_jun26",   0.20, 0.4157),
    ("jkm",         0.25, 0.3414),
    ("cbot_wheat",  0.00, -0.0166),
    ("iron_ore",    0.00, 0.0139),
    ("gold",        0.00, -0.0162),
]


def calibrate(f_restore: float) -> dict:
    """Solve (θ, λ, η_S) given a restoration-fraction mapping."""
    x1 = X_1_EVENT
    x2 = x1 * (1.0 - f_restore)
    # θ from the X-difference moment
    coef = S_BASE_BRENT * S_BRENT * H_CRUDE
    theta = (SPREAD_BRENT_PEAK - SPREAD_BRENT_RELEASE_DAY) / (coef * (x1 - x2))
    # λ from period 2
    lam = SPREAD_BRENT_RELEASE_DAY / coef - theta * x2
    # η_S from β
    eta = (theta + lam / x1) / BETA_TARGET if abs(theta + lam / x1) > 1e-12 else float("nan")
    # Implied checks
    delta_psi_brent_1 = (theta + lam / x1) * S_BRENT * x1
    delta_psi_brent_2 = (theta + lam / x2) * S_BRENT * x2 if x2 > 0 else float("nan")
    return {
        "f_restore": f_restore,
        "X_1": x1, "X_2": x2,
        "theta": theta, "lambda": lam, "eta_S": eta,
        "beta_implied": (theta + lam / x1) / eta if eta and eta > 0 else float("nan"),
        "spread_peak_implied": coef * (theta * x1 + lam),
        "spread_release_implied": coef * (theta * x2 + lam),
        "delta_psi_brent_peak": delta_psi_brent_1,
        "delta_psi_brent_release": delta_psi_brent_2,
    }


def decompose_commodity(commodity: str, s: float, dlog_emp: float,
                        params: dict) -> dict:
    theta = params["theta"]; lam = params["lambda"]; eta = params["eta_S"]
    x1 = params["X_1"]
    if eta is None or not np.isfinite(eta) or eta <= 0:
        return {"commodity": commodity, "s_consumption": s, "dlog_empirical": dlog_emp,
                "dlog_model": float("nan"),
                "dlog_continuous": float("nan"), "dlog_binding": float("nan"),
                "pct_continuous": float("nan"), "pct_binding": float("nan")}
    if s == 0.0:
        return {"commodity": commodity, "s_consumption": s, "dlog_empirical": dlog_emp,
                "dlog_model": 0.0, "dlog_continuous": 0.0, "dlog_binding": 0.0,
                "pct_continuous": float("nan"), "pct_binding": float("nan")}
    cont = (theta / eta) * s * x1
    binds = 1.0 if x1 > X_BAR else 0.0
    bind_part = (lam / eta) * binds * s
    total = cont + bind_part
    return {
        "commodity": commodity, "s_consumption": s, "dlog_empirical": dlog_emp,
        "dlog_model": total,
        "dlog_continuous": cont, "dlog_binding": bind_part,
        "pct_continuous": 100.0 * cont / total if total != 0 else float("nan"),
        "pct_binding": 100.0 * bind_part / total if total != 0 else float("nan"),
    }


def run_estimation() -> None:
    # 1. Sensitivity across restoration fractions
    f_grid = [0.22, 0.33, 0.44, 0.50]
    sens_rows = [calibrate(f) for f in f_grid]
    sens = pd.DataFrame(sens_rows)
    print("Calibration sensitivity (X_2 = X_1 · (1 − f_restore)):")
    print(sens[["f_restore", "X_2", "theta", "lambda", "eta_S",
                "beta_implied", "spread_peak_implied", "spread_release_implied",
                "delta_psi_brent_peak"]].to_string(index=False,
                                                    float_format=lambda x: f"{x:+.4f}"))

    # 2. Central calibration headline = 44%
    central = next(r for r in sens_rows if abs(r["f_restore"] - 0.44) < 1e-9)
    print(f"\n=== HEADLINE (f_restore = 44%, IEA 400mb / 90d / 10 mb/d disruption) ===")
    print(f"  θ     = {central['theta']:+.4f}")
    print(f"  λ     = {central['lambda']:+.4f}")
    print(f"  η_S   = {central['eta_S']:+.4f}")
    print(f"  Implied β check = {central['beta_implied']:+.4f}  (target {BETA_TARGET:+.4f})")
    print(f"  Implied Brent Δpeak  = {central['spread_peak_implied']:+.4f}  (target {SPREAD_BRENT_PEAK:+.4f})")
    print(f"  Implied Brent Δrelease= {central['spread_release_implied']:+.4f}  (target {SPREAD_BRENT_RELEASE_DAY:+.4f})")
    print(f"  Brent Δψ at peak   = {central['delta_psi_brent_peak']:+.4f} annualised "
          f"(= +{100*central['delta_psi_brent_peak']:.1f}pp)")

    sens.to_csv(OUT / "calibration_parameters_part2.csv", index=False)

    # 3. Decomposition under central calibration
    decomp_rows = [decompose_commodity(c, s, dl, central) for c, s, dl in PANEL]
    decomp = pd.DataFrame(decomp_rows)
    print("\nDecomposition under HEADLINE calibration (f_restore=44%):")
    print(decomp.to_string(index=False, float_format=lambda x: f"{x:+.4f}" if pd.notna(x) else "nan"))

    # Aggregate continuous-vs-binding share across non-zero-s commodities
    nonzero = decomp[decomp["s_consumption"] > 0]
    avg_pct_cont = float(nonzero["pct_continuous"].mean())
    avg_pct_bind = float(nonzero["pct_binding"].mean())
    print(f"\n  Average non-zero-exposure share: continuous {avg_pct_cont:.1f}%  /  binding {avg_pct_bind:.1f}%")

    decomp.to_csv(OUT / "decomposition_per_commodity.csv", index=False)

    # 4. Lineage sidecars for the CSV outputs
    for fname, aid, role in [
        ("calibration_parameters_part2.csv", "flagship_structural_calibration_parameters_part2",
         "(θ, λ, η_S) across f_restore mapping sensitivity"),
        ("decomposition_per_commodity.csv", "flagship_structural_decomposition_per_commodity",
         "continuous vs binding-constraint Δlog decomposition under headline calibration"),
    ]:
        write_lineage_header(
            artifact_path=OUT / fname,
            artifact_id=aid,
            inputs=[
                {"source": "upstream_artifact_id:flagship_calibration_inputs",
                 "sha256": "see manifest (committed 1f7e071)",
                 "role": "all empirical inputs for calibration"},
                {"source": "upstream_artifact_id:flagship_phase4_term_structure_event_study",
                 "sha256": "see manifest (committed 5da0c63)",
                 "role": "Brent release-day Δspread (period-2 moment)"},
                {"source": "this_repo_dataset_id:doc_iea_400mb_release_march_11_2026",
                 "sha256": "see docs/verification/iea_400mb_release_march_11_2026.md",
                 "role": "IEA-release magnitude (400 mb) for X_2 mapping"},
                {"source": "this_repo_dataset_id:doc_iea_omr_march_2026",
                 "sha256": "see docs/verification/iea_omr_march_2026.md",
                 "role": "10 mb/d disruption denominator for restoration fraction"},
            ],
            produced_by="code/09_structural/model_part2.py",
            pap_version="exploratory",
            seed=None,
        )
    print(f"\nwrote 2 csvs + lineage sidecars under {OUT}")


def make_figures() -> None:
    """Render figures from the COMMITTED estimation outputs (never recompute)."""
    sens = pd.read_csv(OUT / "calibration_parameters_part2.csv")
    decomp = pd.read_csv(OUT / "decomposition_per_commodity.csv")
    central = sens[(sens["f_restore"] - 0.44).abs() < 1e-9].iloc[0]
    nonzero = decomp[decomp["s_consumption"] > 0]
    avg_pct_cont = float(nonzero["pct_continuous"].mean())
    avg_pct_bind = float(nonzero["pct_binding"].mean())

    # Decomposition figure (stacked bars)
    fig, ax = plt.subplots(figsize=(10, 6))
    plot_df = decomp[decomp["s_consumption"] > 0].copy()
    x = np.arange(len(plot_df))
    ax.bar(x, plot_df["dlog_continuous"], color="#1f4068",
            label=f"Continuous channel (θ/η_S · s · X_1) — {avg_pct_cont:.1f}% avg",
            edgecolor="black", linewidth=0.5)
    ax.bar(x, plot_df["dlog_binding"], bottom=plot_df["dlog_continuous"],
            color="#c44569",
            label=f"Binding-constraint channel (λ/η_S · 1·s) — {avg_pct_bind:.1f}% avg",
            edgecolor="black", linewidth=0.5)
    # Empirical Δlog overlay as black ticks
    for i, r in plot_df.iterrows():
        idx = plot_df.index.get_loc(i)
        ax.plot([idx - 0.4, idx + 0.4], [r["dlog_empirical"], r["dlog_empirical"]],
                color="black", lw=2, zorder=5,
                label="Empirical Δlog" if idx == 0 else None)
    ax.set_xticks(x)
    ax.set_xticklabels(plot_df["commodity"], rotation=20, ha="right")
    ax.axhline(0, color="#444", lw=0.5)
    ax.set_ylabel(r"Event-window $\Delta \log P_c$")
    ax.set_title("Channel decomposition of Δlog spot price\n"
                 "Continuous Hormuz-exposure channel vs binding-constraint shadow-price channel\n"
                 f"(headline f_restore = 44%; θ={central['theta']:.3f}, λ={central['lambda']:.3f}, η_S={central['eta_S']:.3f})")
    ax.legend(loc="upper left", fontsize=9, frameon=True)
    plt.tight_layout()
    fig_decomp = OUT / "fig_part2_decomposition.pdf"
    plt.savefig(fig_decomp)
    plt.close()

    # Sensitivity figure
    fig, ax = plt.subplots(figsize=(9, 5))
    s_df = sens.copy()
    ax.plot(s_df["f_restore"], s_df["theta"], "o-", color="#1f4068",
            lw=1.6, label="θ (continuous channel)")
    ax.plot(s_df["f_restore"], s_df["lambda"], "s-", color="#c44569",
            lw=1.6, label="λ (binding-constraint channel)")
    ax.axhline(0, color="#444", lw=0.5)
    ax.axvline(0.44, color="#888", lw=0.7, ls="--", label="Central f_restore = 0.44")
    ax.set_xlabel("IEA-release-to-flow restoration fraction f_restore")
    ax.set_ylabel("Parameter value")
    ax.set_title("Sensitivity of (θ, λ) to the X₂ mapping")
    ax.legend(loc="best", fontsize=9, frameon=True)
    plt.tight_layout()
    fig_sens = OUT / "fig_part2_sensitivity.pdf"
    plt.savefig(fig_sens)
    plt.close()

    # Figure lineage sidecars
    for fp, aid, role in [
        (fig_decomp, "flagship_structural_part2_decomposition_figure",
         "stacked-bar decomposition of Δlog by channel"),
        (fig_sens, "flagship_structural_part2_sensitivity_figure",
         "(θ, λ) vs f_restore sensitivity"),
    ]:
        write_lineage_header(
            artifact_path=fp,
            artifact_id=aid,
            inputs=[
                {"source": "upstream_artifact_id:flagship_structural_decomposition_per_commodity",
                 "sha256": "see manifest (this session)",
                 "role": "panel for figure"},
                {"source": "upstream_artifact_id:flagship_structural_calibration_parameters_part2",
                 "sha256": "see manifest (this session)",
                 "role": "sensitivity grid for figure"},
            ],
            produced_by="code/09_structural/model_part2.py",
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
