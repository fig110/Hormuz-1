"""
Cross-method consistency table per Amendment 1 §1.4 / §1.7 paragraph 2.

For each (country, outcome) cell, report:
  - Method (a) β̂  (MIDAS reverse-direction)
  - Method (b) posterior mean (λ=0.10 baseline, h=0)
  - Method (c) event-mean gap (synthetic control)
  - Sign-agreement count (number of methods with negative point estimate)
  - Magnitude-consistency: pairwise estimates within factor-of-2 above
    the one-σ-of-y floor per Session 3.95 d#6
  - 2-of-3 verdict: at least 2 methods on same sign with consistent
    magnitudes per Amendment 1 §1.4 (the headline gate)

Output: results/exploratory/cross_method_consistency/summary_table.parquet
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
OUT_PARQUET = OUT_DIR / "summary_table.parquet"

EVENT_MONTH = pd.Timestamp("2026-02-28") + pd.offsets.MonthEnd(0)
FACTOR_OF_TWO = 2.0


def compute_one_sigma_floor(outcome: str) -> float:
    """one-s.d.-of-y floor per Amendment 1 §1.4 / Session 3.95 d#6."""
    if outcome == "ipi_yoy":
        df = pd.read_parquet(IPI_PARQUET)
        return float(df.groupby(["geo", "month_utc"])["ipi_yoy"].mean().std())
    elif outcome == "hicp_yoy":
        df = pd.read_parquet(HICP_PARQUET)
        return float(df["hicp_yoy"].std())
    return float("nan")


def magnitude_consistent(estimates: list[float], floor: float) -> bool:
    """At least 2 of N estimates with |est| ≥ floor have pairwise factor ≤ 2."""
    above = [e for e in estimates if abs(e) >= floor]
    if len(above) < 2:
        return False
    # Pairwise factor check
    for i in range(len(above)):
        for j in range(i + 1, len(above)):
            ratio = max(abs(above[i]), abs(above[j])) / max(min(abs(above[i]), abs(above[j])), 1e-9)
            if ratio <= FACTOR_OF_TWO and np.sign(above[i]) == np.sign(above[j]):
                return True
    return False


def main():
    a = pd.read_parquet(A_PARQUET)
    b = pd.read_parquet(B_PARQUET)
    c = pd.read_parquet(C_PARQUET)

    # Method (b) λ=0.10, h=0 baseline
    b0 = b[(b["lambda"] == 0.10) & (b["horizon"] == 0)].copy()

    # Method (c) event-mean gap per (geo, outcome) — only treated rows
    c_evt = c[(c["is_placebo"] == False) & (c["date"] >= EVENT_MONTH)]
    c_summary = c_evt.groupby(["geo", "outcome"]).agg(
        gap_mean=("gap", "mean"),
        placebo_pct=("placebo_pct", "first"),
    ).reset_index()

    # Build the (geo, outcome) cell list from Method (a) (broadest)
    cells = a[["geo", "outcome", "beta_hat", "ok"]].rename(columns={"beta_hat": "method_a_beta"})

    # Merge Method (b)
    b_merge = b0[["geo", "outcome", "posterior_mean", "ok"]].rename(
        columns={"posterior_mean": "method_b_posterior_mean", "ok": "ok_b"}
    )
    merged = cells.merge(b_merge, on=["geo", "outcome"], how="left")

    # Merge Method (c)
    merged = merged.merge(c_summary, on=["geo", "outcome"], how="left")
    merged.rename(columns={"gap_mean": "method_c_event_gap",
                            "placebo_pct": "method_c_placebo_pct"},
                  inplace=True)

    # Sign agreement, magnitude consistency, 2-of-3 verdict per (geo, outcome)
    rows = []
    for _, r in merged.iterrows():
        outcome = r["outcome"]
        floor = compute_one_sigma_floor(outcome)
        ests = []
        for col in ("method_a_beta", "method_b_posterior_mean", "method_c_event_gap"):
            v = r[col]
            if pd.notna(v):
                ests.append(float(v))
        signs = [np.sign(e) for e in ests if abs(e) >= floor]
        sign_agree_count = sum(1 for s in signs if s < 0)  # negative point estimates
        magnitude_consistent_pair = magnitude_consistent(ests, floor)
        # 2-of-3 verdict: ≥2 methods with same sign, magnitudes within factor-of-2
        # above the one-s.d.-of-y floor
        verdict_pass = (len([s for s in signs if s == signs[0]]) >= 2 if signs else False) \
                       and magnitude_consistent_pair
        rows.append({
            "geo": r["geo"], "outcome": outcome,
            "method_a_beta": r.get("method_a_beta"),
            "method_b_posterior_mean": r.get("method_b_posterior_mean"),
            "method_c_event_gap": r.get("method_c_event_gap"),
            "method_c_placebo_pct": r.get("method_c_placebo_pct"),
            "one_sigma_floor": floor,
            "n_methods_with_estimate": len(ests),
            "sign_agree_negative_count": sign_agree_count,
            "magnitude_consistent": magnitude_consistent_pair,
            "two_of_three_verdict_pass": verdict_pass,
        })
    summary = pd.DataFrame(rows)
    summary.to_parquet(OUT_PARQUET, index=False)

    print(f"Wrote {OUT_PARQUET.relative_to(REPO)}: {len(summary)} cells")
    print()
    print("=== CROSS-METHOD CONSISTENCY SUMMARY ===")
    print(summary.to_string(index=False))
    print()
    print(f"Cells passing 2-of-3 verdict: "
          f"{int(summary['two_of_three_verdict_pass'].sum())} / {len(summary)}")
    print(f"By outcome:")
    print(summary.groupby("outcome")["two_of_three_verdict_pass"].sum().to_string())

    # Lineage
    inputs = [
        {"source": "upstream_artifact_id:method_a_midas_per_country_estimates",
         "sha256": "see_lineage_sidecar",
         "role": "Method (a) MIDAS β̂ per country"},
        {"source": "upstream_artifact_id:method_b_bayes_lp_posterior_irfs",
         "sha256": "see_lineage_sidecar",
         "role": "Method (b) λ=0.10 h=0 posterior mean per country"},
        {"source": "upstream_artifact_id:method_c_synth_control_per_country_gaps",
         "sha256": "see_lineage_sidecar",
         "role": "Method (c) event-mean gap per country"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="cross_method_consistency_summary",
        inputs=inputs,
        produced_by="code/03_estimate/cross_method/run_cross_method.py",
        pap_version="exploratory",
        seed=20260501,
    )


if __name__ == "__main__":
    main()
