"""
Cross-event consistency table for daily LP-IV results.

Per Amendment 1 §1.3 and Amendment 7 §7.3 — assemble Hormuz 2026 +
Suez 2021 + BAM 2024 + RU-UA 2022 LP-IV results into a per-(outcome,
horizon) cross-event consistency table. Reports sign agreement and
magnitude consistency across the four events.

--spec family_a: reads Family A result files (Session-4.12 spec).
--spec family_b: reads Family B result files (Amendment-8 spec). DEFAULT.

Inputs (family_b):
  results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet
  results/exploratory/daily_lp_iv/oos_replication_results_family_b.parquet

Inputs (family_a):
  results/exploratory/daily_lp_iv/hormuz_2026/lp_iv_estimates.parquet
  results/exploratory/daily_lp_iv/oos_replication_results.parquet  (Session 4.12)

Output (family_b):
  results/exploratory/daily_lp_iv/cross_event_consistency_family_b.parquet

Output (family_a):
  results/exploratory/daily_lp_iv/cross_event_consistency_family_a.parquet

Columns: outcome, horizon, x_variant,
         hormuz_beta, suez_beta, bam_beta, ruua_beta,
         events_with_value, sign_agreement_majority_count,
         expected_sign, sign_match_with_expected,
         passes_factor_of_two, max_pairwise_magnitude_ratio, spec

Run: python3 code/03_estimate/daily_lp_iv/cross_event_consistency.py [--spec family_b]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

BASE_OUT_DIR = REPO / "results" / "exploratory" / "daily_lp_iv"

SPEC_CONFIGS = {
    "family_a": {
        "horizons": [0, 1, 2, 5, 10],
        "hormuz_path": BASE_OUT_DIR / "hormuz_2026" / "lp_iv_estimates.parquet",
        "oos_path": BASE_OUT_DIR / "oos_replication_results.parquet",
        "out_path": BASE_OUT_DIR / "cross_event_consistency_family_a.parquet",
        "artifact_id": "daily_lp_iv_cross_event_consistency_family_a",
        "hormuz_artifact": "daily_lp_iv_estimates_hormuz",
        "oos_artifact": "daily_lp_iv_oos_replication_results",
    },
    "family_b": {
        "horizons": [0, 1, 2, 3, 5, 7, 10, 15, 20, 25, 30],
        "hormuz_path": BASE_OUT_DIR / "hormuz_results_family_b.parquet",
        "oos_path": BASE_OUT_DIR / "oos_replication_results_family_b.parquet",
        "out_path": BASE_OUT_DIR / "cross_event_consistency_family_b.parquet",
        "artifact_id": "daily_lp_iv_cross_event_consistency_family_b",
        "hormuz_artifact": "daily_lp_iv_estimates_hormuz_family_b",
        "oos_artifact": "daily_lp_iv_oos_replication_results_family_b",
    },
}

EXPECTED_SIGNS = {
    "brent_fred": "+",
    "ovx": "+",
    "vix": "+",
    "move_close": "+",
    "stoxx600_close": "-",
    "eurusd": "-",
}


def factor_of_two_passing_subset(values: list) -> tuple:
    pos = [v for v in values if v > 0]
    neg = [v for v in values if v < 0]
    candidates = pos if len(pos) >= len(neg) else neg
    if len(candidates) < 2:
        return False, float("nan")
    mags = [abs(v) for v in candidates]
    ratio = max(mags) / max(min(mags), 1e-9)
    return ratio <= 2.0, ratio


def main() -> int:
    spec = "family_b"
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--spec" and i + 1 < len(args):
            spec = args[i + 1]
            i += 2
        elif args[i].startswith("--spec="):
            spec = args[i].split("=", 1)[1]
            i += 1
        else:
            i += 1

    if spec not in SPEC_CONFIGS:
        print(f"ERROR: unknown spec '{spec}'. Use --spec family_a or --spec family_b")
        return 1

    cfg = SPEC_CONFIGS[spec]
    print(f"Cross-event consistency --spec {spec}")

    if not cfg["hormuz_path"].exists():
        print(f"ERROR: Hormuz results not found: {cfg['hormuz_path'].relative_to(REPO)}")
        return 1
    if not cfg["oos_path"].exists():
        print(f"ERROR: OOS results not found: {cfg['oos_path'].relative_to(REPO)}")
        return 1

    hormuz = pd.read_parquet(cfg["hormuz_path"])
    oos = pd.read_parquet(cfg["oos_path"])

    rows = []
    for outcome in EXPECTED_SIGNS:
        for h in cfg["horizons"]:
            betas = {}
            # Hormuz — always X_PortWatch_tanker
            if "x_variant" in hormuz.columns:
                h_sub = hormuz[(hormuz["x_variant"] == "X_PortWatch_tanker") & hormuz["ok"]]
            else:
                h_sub = hormuz[hormuz["ok"]]
            hr = h_sub[(h_sub["outcome"] == outcome) & (h_sub["horizon"] == h)]
            if len(hr) > 0:
                betas["hormuz"] = float(hr.iloc[0]["beta_hat"])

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
                "outcome": outcome, "horizon": h,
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
                "spec": spec,
            })

    out = pd.DataFrame(rows)
    out.to_parquet(cfg["out_path"], index=False)
    print(f"Wrote {cfg['out_path'].relative_to(REPO)}: {len(out)} (outcome, horizon) cells")

    # Aggregate summaries
    n_total = len(out)
    n_sign_expected = int(out["sign_match_with_expected"].sum())
    n_4ev_majority = int((out["sign_agreement_majority_count"] >= 3).sum())
    n_f2 = int(out["passes_factor_of_two"].sum())
    print(f"\nTotal cells (all horizons): {n_total}")
    print(f"  Sign matches expected (majority of events):  {n_sign_expected} / {n_total}")
    print(f"  3-of-4 event sign agreement (any direction): {n_4ev_majority} / {n_total}")
    print(f"  Passes factor-of-2 same-sign magnitude:      {n_f2} / {n_total}")

    # 3-of-4 sign agreement at h=1, h=3, h=5
    print()
    for h_check in [1, 3, 5]:
        if h_check not in cfg["horizons"]:
            continue
        h_sub = out[out["horizon"] == h_check]
        n_agree = int((h_sub["sign_agreement_majority_count"] >= 3).sum())
        n_sign_exp = int(h_sub["sign_match_with_expected"].sum())
        n_out = len(h_sub)
        print(f"h={h_check}: {n_agree}/{n_out} outcomes 3-of-4 sign agreement | "
              f"{n_sign_exp}/{n_out} match expected sign")

    # Per-outcome table at h=1
    print()
    print("Per-outcome at h=1 (Hormuz / Suez / BAM / RUUA):")
    h1 = out[out["horizon"] == 1]
    for _, r in h1.iterrows():
        bs = [r["hormuz_beta"], r["suez_beta"], r["bam_beta"], r["ruua_beta"]]
        bs_str = " ".join([f"{b:+.3f}" if b is not None and not pd.isna(b) else "  n/a" for b in bs])
        print(f"  {r['outcome']:18s}  exp {r['expected_sign']}  [{bs_str}]  "
              f"sign_match={r['sign_match_with_expected']}  f2={r['passes_factor_of_two']}")

    # Lineage sidecar
    inputs = [
        {"source": f"upstream_artifact_id:{cfg['hormuz_artifact']}",
         "sha256": "see_lineage_sidecar",
         "role": "Hormuz 2026 LP-IV beta_hat"},
        {"source": f"upstream_artifact_id:{cfg['oos_artifact']}",
         "sha256": "see_lineage_sidecar",
         "role": "OOS LP-IV beta_hat (Suez 2021, BAM 2024, RU-UA 2022)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=cfg["out_path"],
        artifact_id=cfg["artifact_id"],
        inputs=inputs,
        produced_by="code/03_estimate/daily_lp_iv/cross_event_consistency.py",
        pap_version="exploratory",
        seed=20260501,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
