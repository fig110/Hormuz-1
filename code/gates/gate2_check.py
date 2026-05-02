"""
Gate 2: Imputation quality check.
Runs automatically via /gate2 slash command.

Criteria (PAP §13, target Week 12):
  G2.1  validation_report.json exists in results/exploratory/imputation/
  G2.2  BDTI/BCTI: in-sample R² > 0.85 (Test 1)
  G2.3  BDTI/BCTI: OOS RMSE ≤ 120% of in-sample RMSE (Test 2)
  G2.4  BDTI/BCTI: sign-preserving IRF within ±25% (Test 3)
  G2.5  JWC AP rate: same tests
  G2.6  Daily inflation: same tests
  G2.7  Protocol 1 vs Protocol 3 overlap at 90% CI (Test 4)
"""

import sys
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VALIDATION = REPO / "results" / "exploratory" / "imputation" / "validation_report.json"

SERIES = ["bdti", "bcti", "jwc_ap", "daily_inflation"]


def load_report():
    if not VALIDATION.exists():
        return None
    with open(VALIDATION) as f:
        return json.load(f)


def check_series(report, series):
    """Check all four tests for a given series. Returns list of failures."""
    s = report.get(series, {})
    failures = []

    r2 = s.get("insample_r2")
    if r2 is None:
        failures.append(f"{series}: Test 1 (R²) not reported")
    elif r2 <= 0.85:
        failures.append(f"{series}: Test 1 R²={r2:.3f} ≤ 0.85 (threshold)")

    oos_ratio = s.get("oos_rmse_ratio")
    if oos_ratio is None:
        failures.append(f"{series}: Test 2 (OOS RMSE ratio) not reported")
    elif oos_ratio > 1.20:
        failures.append(f"{series}: Test 2 OOS RMSE ratio={oos_ratio:.3f} > 1.20")

    irf_ok = s.get("irf_sign_preserving")
    if irf_ok is None:
        failures.append(f"{series}: Test 3 (IRF sign) not reported")
    elif not irf_ok:
        max_dev = s.get("irf_max_deviation_pct", "?")
        failures.append(f"{series}: Test 3 IRF deviation={max_dev}% > 25%")

    return failures


def check_protocol_overlap(report):
    """Test 4: Protocol 1 vs Protocol 3 overlap at 90% CI."""
    failures = []
    overlap = report.get("protocol_overlap", {})
    for series in ["bdti", "bcti"]:
        v = overlap.get(series)
        if v is None:
            failures.append(f"{series}: Test 4 (protocol overlap) not reported")
        elif not v:
            failures.append(f"{series}: Test 4 Protocol 1 vs Protocol 3 CIs do not overlap at 90%")
    return failures


def main():
    report = load_report()
    all_pass = True
    results = {}

    if report is None:
        print("\n=== GATE 2: IMPUTATION QUALITY ===\n")
        print("  FAIL  G2.1 Validation report missing")
        print("        → results/exploratory/imputation/validation_report.json does not exist")
        print()
        print("GATE 2: FAIL — run imputation-agent to produce validation_report.json")
        sys.exit(1)

    results["G2.1 Validation report exists"] = ("PASS", [])

    all_series_failures = []
    for series in SERIES:
        failures = check_series(report, series)
        all_series_failures.extend(failures)

    results["G2.2-G2.6 Per-series tests"] = (
        ("FAIL", all_series_failures) if all_series_failures else ("PASS", [])
    )
    if all_series_failures:
        all_pass = False

    overlap_failures = check_protocol_overlap(report)
    results["G2.7 Protocol 1 vs 3 overlap"] = (
        ("FAIL", overlap_failures) if overlap_failures else ("PASS", [])
    )
    if overlap_failures:
        all_pass = False

    degraded = report.get("validation_failed_series", [])
    if degraded:
        print(f"\nNOTE: The following series failed validation and are flagged robustness-only: {degraded}")
        print("      They will NOT be used in Protocol 1 (headline). This is expected behaviour if documented.")

    print("\n=== GATE 2: IMPUTATION QUALITY ===\n")
    for criterion, (status, details) in results.items():
        print(f"  {status}  {criterion}")
        for d in details:
            print(f"        → {d}")

    print()
    if all_pass:
        print("GATE 2: PASS — proceed to Phase 3 (estimation)")
        sys.exit(0)
    else:
        print("GATE 2: FAIL — address blockers above before proceeding")
        sys.exit(1)


if __name__ == "__main__":
    main()
