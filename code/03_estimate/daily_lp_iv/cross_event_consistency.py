"""
Cross-event consistency table for daily LP-IV results.

Per Amendment 1 §1.3 and Amendment 7 §7.3 — assemble Hormuz 2026 +
Suez 2021 + BAM 2024 + RU-UA 2022 LP-IV results into a per-(outcome,
horizon) cross-event consistency table. Reports sign agreement and
magnitude consistency across the four events.

Inputs:
  results/exploratory/daily_lp_iv/hormuz_2026/lp_iv_estimates.parquet
  results/exploratory/daily_lp_iv/oos_replication_results.parquet

Output:
  results/exploratory/daily_lp_iv/cross_event_consistency.parquet
  Columns: outcome, horizon, x_variant,
           hormuz_beta, suez_beta, bam_beta, ruua_beta,
           sign_agreement_count (out of 4),
           sign_match_with_expected (bool — using EXPECTED_SIGNS),
           max_pairwise_magnitude_ratio,
           passes_factor_of_two (across same-sign subset)

Run: python3 code/03_estimate/daily_lp_iv/cross_event_consistency.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

HORMUZ = REPO / "results" / "exploratory" / "daily_lp_iv" / "hormuz_2026" / "lp_iv_estimates.parquet"
OOS = REPO / "results" / "exploratory" / "daily_lp_iv" / "oos_replication_results.parquet"
OUT = REPO / "results" / "exploratory" / "daily_lp_iv" / "cross_event_consistency.parquet"

# Expected signs per blueprint §3.5: chokepoint stress should...
EXPECTED_SIGNS = {
    "brent_fred": "+",      # raise oil prices
    "ovx": "+",             # raise oil-vol
    "vix": "+",             # raise equity-vol
    "move_close": "+",      # raise Treasury-vol
    "stoxx600_close": "-",  # lower European equity
    "eurusd": "-",          # weaken USD vs EUR (in USD/EUR convention)
}


def factor_of_two_passing_subset(values: list[float]) -> tuple[bool, float]:
    """Among same-sign values, check if at least 2 are within factor-of-2.
    Returns (pass, max_pairwise_ratio_among_same_sign_pair)."""
    pos = [v for v in values if v > 0]
    neg = [v for v in values if v < 0]
    candidates = pos if len(pos) >= len(neg) else neg
    if len(candidates) < 2:
        return False, float("nan")
    mags = [abs(v) for v in candidates]
    ratio = max(mags) / max(min(mags), 1e-9)
    return ratio <= 2.0, ratio


def main():
    hormuz = pd.read_parquet(HORMUZ)
    oos = pd.read_parquet(OOS)
    rows = []
    for x_var in ["X_PortWatch_tanker", "X_PortWatch_total"]:
        h_sub = hormuz[(hormuz["x_variant"] == x_var) & hormuz["ok"]]
        if x_var != "X_PortWatch_tanker":
            # OOS only ran headline variant; skip
            continue
        for outcome in EXPECTED_SIGNS:
            for h in [0, 1, 2, 5, 10]:
                betas = {}
                hr = h_sub[(h_sub["outcome"] == outcome) & (h_sub["horizon"] == h)]
                if len(hr) > 0:
                    betas["hormuz"] = float(hr.iloc[0]["beta_hat"])
                # OOS
                for ev_name, ev_label in [
                    ("suez_2021", "suez"),
                    ("bab_el_mandeb_2024", "bam"),
                    ("russia_ukraine_gas_2022", "ruua"),
                ]:
                    ev_sub = oos[(oos["event"] == ev_name) & (oos["outcome"] == outcome)
                                  & (oos["horizon"] == h) & oos["ok"]]
                    if len(ev_sub) > 0:
                        betas[ev_label] = float(ev_sub.iloc[0]["beta_hat"])

                if not betas:
                    continue
                # Sign agreement count
                signs = [np.sign(b) for b in betas.values() if b != 0]
                pos_count = sum(1 for s in signs if s > 0)
                neg_count = sum(1 for s in signs if s < 0)
                sign_majority_count = max(pos_count, neg_count)
                expected = EXPECTED_SIGNS[outcome]
                sign_match_expected = (
                    (expected == "+" and pos_count > neg_count) or
                    (expected == "-" and neg_count > pos_count)
                )
                f2, ratio = factor_of_two_passing_subset(list(betas.values()))
                rows.append({
                    "outcome": outcome, "horizon": h, "x_variant": x_var,
                    "hormuz_beta": betas.get("hormuz"),
                    "suez_beta": betas.get("suez"),
                    "bam_beta": betas.get("bam"),
                    "ruua_beta": betas.get("ruua"),
                    "events_with_value": len(betas),
                    "sign_agreement_majority_count": sign_majority_count,
                    "expected_sign": expected,
                    "sign_match_with_expected": bool(sign_match_expected),
                    "passes_factor_of_two": bool(f2),
                    "max_pairwise_magnitude_ratio": ratio,
                })
    out = pd.DataFrame(rows)
    out.to_parquet(OUT, index=False)
    print(f"Wrote {OUT.relative_to(REPO)}: {len(out)} (outcome, horizon) cells")

    # 24-cell summary at h=0..10 across 6 outcomes (only headline X variant)
    headline = out[out["x_variant"] == "X_PortWatch_tanker"]
    n_total = len(headline)
    n_sign_match_expected = headline["sign_match_with_expected"].sum()
    n_factor_of_two = headline["passes_factor_of_two"].sum()
    n_4_event_majority = (headline["sign_agreement_majority_count"] >= 3).sum()
    print(f"\nTotal cells (X_PortWatch_tanker, all horizons): {n_total}")
    print(f"  Sign matches expected (majority of events match expected sign): {n_sign_match_expected} / {n_total}")
    print(f"  3 of 4 event sign agreement (any direction):                    {n_4_event_majority} / {n_total}")
    print(f"  Passes factor-of-2 same-sign magnitude rule:                    {n_factor_of_two} / {n_total}")
    print()
    print("Per-outcome at h=0:")
    h0 = headline[headline["horizon"] == 0]
    for _, r in h0.iterrows():
        bs = [r["hormuz_beta"], r["suez_beta"], r["bam_beta"], r["ruua_beta"]]
        bs_str = " ".join([f"{b:+.3f}" if b is not None and not pd.isna(b) else "  n/a" for b in bs])
        print(f"  {r['outcome']:18s}  expected {r['expected_sign']}  Hormuz/Suez/BAM/RUUA: {bs_str}")
        print(f"    sign_match_expected={r['sign_match_with_expected']}  factor_of_2={r['passes_factor_of_two']}  ratio={r['max_pairwise_magnitude_ratio']:.2f}")

    inputs = [
        {"source": "upstream_artifact_id:daily_lp_iv_estimates_hormuz",
         "sha256": "see_lineage_sidecar",
         "role": "Hormuz 2026 LP-IV β̂"},
        {"source": "upstream_artifact_id:daily_lp_iv_oos_replication_results",
         "sha256": "see_lineage_sidecar",
         "role": "OOS LP-IV β̂ (Suez 2021, BAM 2024, RU-UA 2022)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="daily_lp_iv_cross_event_consistency",
        inputs=inputs,
        produced_by="code/03_estimate/daily_lp_iv/cross_event_consistency.py",
        pap_version="exploratory",
        seed=20260501,
    )


if __name__ == "__main__":
    main()
