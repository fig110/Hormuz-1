"""
Cross-method consistency table per Amendment 1 §1.4 / §1.7 paragraph 2,
re-aggregated under Amendment 6 (Session 4.10).

For each (country, outcome) cell:
  - Method (a) β̂_raw      (MIDAS reverse-direction slope; units %/X-unit)
  - Method (a) implied_level_response = β̂_raw × X̄  (Amendment 6 Decision 1;
                                                     X̄ pinned at 3.27)
  - Method (b) posterior mean at λ=0.10 baseline, horizon 0 (units %)
  - Method (c) event-mean gap (units %; NaN for non-treated countries)
  - hicp_gated flag: True if cell deferred due to zero post-event obs
                     (Amendment 6 Decision 2)
  - method_c_sample_size_short flag: True if Method (c) NaN due to non-
                                     treated country (Amendment 6 Decision 3)
  - Sign-agreement count across the three methods
  - Magnitude-consistency under one-σ-of-y floor + factor-of-2 rule, applied
    to the converted scale
  - 2-of-3 verdict pass per Amendment 1 §1.4
  - Sensitivity columns: verdict_pass_at_xbar_{1.0, 3.27, 5.0}

Output: results/exploratory/cross_method_consistency/summary_table_v2.parquet
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
IPI_PARQUET = PARENT_DATA / "processed" / "master_block_b_ipi_panel.parquet"
HICP_PARQUET = REPO / "data" / "processed" / "hicp_panel_extended.parquet"

A_PARQUET = REPO / "results" / "exploratory" / "method_a_midas" / "per_country_estimates.parquet"
B_PARQUET = REPO / "results" / "exploratory" / "method_b_bayes_lp" / "posterior_irfs.parquet"
C_PARQUET = REPO / "results" / "exploratory" / "method_c_synth_control" / "per_country_gaps.parquet"

OUT_DIR = REPO / "results" / "exploratory" / "cross_method_consistency"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PARQUET = OUT_DIR / "summary_table_v2.parquet"

EVENT_MONTH = pd.Timestamp("2026-02-28") + pd.offsets.MonthEnd(0)
FACTOR_OF_TWO = 2.0
X_BAR_HEADLINE = 3.27  # Amendment 6 §6.6 pinned constant
X_BAR_SENSITIVITY = [1.0, 3.27, 5.0]


def compute_one_sigma_floor(outcome: str) -> float:
    """one-s.d.-of-y floor per Amendment 1 §1.4 / Session 3.95 d#6."""
    if outcome == "ipi_yoy":
        df = pd.read_parquet(IPI_PARQUET)
        return float(df.groupby(["geo", "month_utc"])["ipi_yoy"].mean().std())
    elif outcome == "hicp_yoy":
        df = pd.read_parquet(HICP_PARQUET)
        return float(df["hicp_yoy"].std())
    return float("nan")


def is_hicp_gated(outcome: str, hicp_panel: pd.DataFrame) -> bool:
    """A cell is HICP-gated iff outcome=hicp_yoy and the panel has zero
    observations on or after the event month."""
    if outcome != "hicp_yoy":
        return False
    post = hicp_panel[hicp_panel["month_utc"] >= EVENT_MONTH]
    return len(post) == 0


def evaluate_cell(estimates: list[float], floor: float) -> tuple[bool, bool, int]:
    """Return (sign_agree, magnitude_consistent, n_above_floor) for a cell.

    sign_agree: at least 2 of N estimates are same sign AND |est| ≥ floor.
    magnitude_consistent: at least 2 above-floor estimates are within
                          factor-of-2 of each other (max/min ≤ 2).
    n_above_floor: count of estimates whose |value| ≥ floor.
    """
    above = [e for e in estimates if abs(e) >= floor]
    n_above = len(above)
    if n_above < 2:
        return False, False, n_above
    # Group by sign
    pos = [e for e in above if e > 0]
    neg = [e for e in above if e < 0]
    sign_majority = pos if len(pos) >= len(neg) else neg
    if len(sign_majority) < 2:
        return False, False, n_above
    # Magnitude factor-of-2 rule on the same-sign majority subset
    mags = [abs(e) for e in sign_majority]
    ratio = max(mags) / max(min(mags), 1e-9)
    return True, ratio <= FACTOR_OF_TWO, n_above


def main():
    a = pd.read_parquet(A_PARQUET)
    b = pd.read_parquet(B_PARQUET)
    c = pd.read_parquet(C_PARQUET)
    hicp_panel = pd.read_parquet(HICP_PARQUET)
    hicp_panel["month_utc"] = pd.to_datetime(hicp_panel["month_utc"]) + pd.offsets.MonthEnd(0)

    # Method (b) λ=0.10, h=0 baseline
    b0 = b[(b["lambda"] == 0.10) & (b["horizon"] == 0)].copy()

    # Method (c) event-mean gap per (geo, outcome) — only treated rows
    c_evt = c[(c["is_placebo"] == False) & (c["date"] >= EVENT_MONTH)]
    c_summary = c_evt.groupby(["geo", "outcome"]).agg(
        gap_mean=("gap", "mean"),
        placebo_pct=("placebo_pct", "first"),
        donor_count=("donor_count", "first"),
    ).reset_index()

    # Build the (geo, outcome) cell list from Method (a) (broadest)
    cells = a[["geo", "outcome", "beta_hat", "ok"]].rename(columns={"beta_hat": "method_a_beta_raw"})
    # Method (b)
    b_merge = b0[["geo", "outcome", "posterior_mean", "ok"]].rename(
        columns={"posterior_mean": "method_b_posterior_mean", "ok": "ok_b"}
    )
    merged = cells.merge(b_merge, on=["geo", "outcome"], how="left")
    # Method (c)
    merged = merged.merge(c_summary, on=["geo", "outcome"], how="left")
    merged.rename(columns={"gap_mean": "method_c_event_gap",
                            "placebo_pct": "method_c_placebo_pct",
                            "donor_count": "method_c_donor_count"},
                  inplace=True)

    # Detect HICP-gating across the panel
    hicp_gated_global = is_hicp_gated("hicp_yoy", hicp_panel)
    print(f"HICP gating active: {hicp_gated_global} (zero post-event obs in HICP panel)")

    rows = []
    for _, r in merged.iterrows():
        outcome = r["outcome"]
        floor = compute_one_sigma_floor(outcome)

        # Apply units conversion to Method (a) at headline X̄
        beta_raw = float(r["method_a_beta_raw"]) if pd.notna(r["method_a_beta_raw"]) else np.nan
        method_a_implied_headline = beta_raw * X_BAR_HEADLINE if not np.isnan(beta_raw) else np.nan

        # Compute verdict at each sensitivity X̄ value
        sens_results = {}
        for xbar in X_BAR_SENSITIVITY:
            method_a_implied = beta_raw * xbar if not np.isnan(beta_raw) else np.nan
            ests = []
            for v in [method_a_implied, r.get("method_b_posterior_mean"),
                      r.get("method_c_event_gap")]:
                if pd.notna(v):
                    ests.append(float(v))
            sign_agree, mag_consistent, n_above = evaluate_cell(ests, floor)
            verdict_pass = sign_agree and mag_consistent
            sens_results[f"verdict_pass_at_xbar_{xbar}"] = verdict_pass
            if abs(xbar - X_BAR_HEADLINE) < 1e-9:
                sens_results["sign_agree_headline"] = sign_agree
                sens_results["magnitude_consistent_headline"] = mag_consistent
                sens_results["n_above_floor_headline"] = n_above

        # HICP gating + Method (c) sample-size flags
        is_gated = (outcome == "hicp_yoy") and hicp_gated_global
        c_short = pd.isna(r.get("method_c_event_gap"))

        rows.append({
            "geo": r["geo"], "outcome": outcome,
            "method_a_beta_raw": beta_raw,
            "method_a_implied_level_response": method_a_implied_headline,
            "x_bar_used": X_BAR_HEADLINE,
            "method_b_posterior_mean": r.get("method_b_posterior_mean"),
            "method_c_event_gap": r.get("method_c_event_gap"),
            "method_c_placebo_pct": r.get("method_c_placebo_pct"),
            "method_c_donor_count": r.get("method_c_donor_count"),
            "one_sigma_floor": floor,
            "hicp_gated": is_gated,
            "method_c_sample_size_short": c_short,
            **sens_results,
            "verdict_pass_headline": sens_results[f"verdict_pass_at_xbar_{X_BAR_HEADLINE}"],
        })

    summary = pd.DataFrame(rows)
    summary.to_parquet(OUT_PARQUET, index=False)

    # Headline counts: gated cells excluded from denominator
    counted = summary[~summary["hicp_gated"]]
    print()
    print("=== CROSS-METHOD CONSISTENCY SUMMARY (Amendment 6 v2) ===")
    print(summary.to_string(index=False))
    print()
    print("=== HEADLINE VERDICT COUNTS ===")
    print(f"Total cells:                     {len(summary)}")
    print(f"  HICP-gated (deferred):         {int(summary['hicp_gated'].sum())}")
    print(f"  Counted toward verdict:        {len(counted)}")
    print()
    print("Pass-counts at X̄ sensitivity (counted cells only):")
    for xbar in X_BAR_SENSITIVITY:
        col = f"verdict_pass_at_xbar_{xbar}"
        n_pass = int(counted[col].sum())
        print(f"  X̄ = {xbar}:   {n_pass} / {len(counted)} cells pass")
    print()
    print(f"Method (c) sample-size short flag count: {int(summary['method_c_sample_size_short'].sum())}/24")

    # Lineage
    inputs = [
        {"source": "upstream_artifact_id:method_a_midas_per_country_estimates",
         "sha256": "see_lineage_sidecar",
         "role": "Method (a) β̂_raw per (geo, outcome); converted to level via X̄=3.27"},
        {"source": "upstream_artifact_id:method_b_bayes_lp_posterior_irfs",
         "sha256": "see_lineage_sidecar",
         "role": "Method (b) λ=0.10 h=0 posterior mean per (geo, outcome)"},
        {"source": "upstream_artifact_id:method_c_synth_control_per_country_gaps",
         "sha256": "see_lineage_sidecar",
         "role": "Method (c) event-mean gap per treated (geo, outcome)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="cross_method_consistency_summary_v2",
        inputs=inputs,
        produced_by="code/03_estimate/cross_method/run_cross_method.py",
        pap_version="exploratory",
        seed=20260501,
    )


if __name__ == "__main__":
    main()
