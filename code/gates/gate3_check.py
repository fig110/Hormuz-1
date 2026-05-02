"""
Gate 3: Make-or-break identification gate.
Runs automatically via /gate3 slash command.

Criteria (PAP §13, target Week 22):
  G3.1  MOP effective F ≥ 23.109 (τ=10%) for WAI at h=h*=4w
  G3.2  δ₁ < 0 AND Romano-Wolf p ≤ 0.05 (joint family {G3.2, G3.3})
  G3.3  φ^(h*) < 0 AND Romano-Wolf p ≤ 0.05 (joint family {G3.2, G3.3})
  G3.4  Same sign + CI overlap for β^(h*) WAI across Protocol 1, 2, 3
  G3.5  Model within ±20% of LP-IV IRFs at all 8 calibration moments

Gate 3 failure = project stop. Report failure margin to human.
"""

import sys
import json
from pathlib import Path

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

REPO = Path(__file__).resolve().parents[2]
EST_DIR = REPO / "results" / "exploratory" / "estimation"
INSTRUMENT_STATS = EST_DIR / "instrument_stats.json"
CAL_MOMENTS = EST_DIR / "calibration_moments.json"

MOP_THRESHOLD_10PCT = 23.109
MOP_THRESHOLD_5PCT = 37.418
RW_ALPHA = 0.05
MODEL_TOLERANCE = 0.20


def load_json(path):
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def load_parquet(path):
    if not HAS_PANDAS:
        return None
    if not path.exists():
        return None
    import pandas as pd
    return pd.read_parquet(path)


def check_g3_1(stats):
    """MOP F ≥ 23.109 for WAI at h=4."""
    if stats is None:
        return False, "instrument_stats.json not found", None
    wai = stats.get("wai", {})
    h4 = wai.get("h4", wai.get("h_star", {}))
    f_stat = h4.get("mop_f_stat")
    if f_stat is None:
        return False, "MOP F-stat not reported for WAI h=4", None
    if f_stat < MOP_THRESHOLD_10PCT:
        margin = MOP_THRESHOLD_10PCT - f_stat
        return False, f"F={f_stat:.3f} < {MOP_THRESHOLD_10PCT} (deficit: {margin:.3f})", f_stat
    return True, f"F={f_stat:.3f} ≥ {MOP_THRESHOLD_10PCT}", f_stat


def check_g3_2_3():
    """δ₁ < 0 and φ^(h*) < 0, Romano-Wolf joint p ≤ 0.05."""
    cs_path = EST_DIR / "s4_cross_section.parquet"
    cc_path = EST_DIR / "s5_cross_country.parquet"
    rw_path = EST_DIR / "romano_wolf_joint.json"

    failures = []

    rw = load_json(rw_path)
    if rw is None:
        failures.append("romano_wolf_joint.json not found")
        return False, failures

    delta1 = rw.get("delta1")
    phi_hstar = rw.get("phi_hstar")
    rw_p = rw.get("rw_joint_p")

    if delta1 is None:
        failures.append("δ₁ estimate not in romano_wolf_joint.json")
    elif delta1 >= 0:
        failures.append(f"G3.2: δ₁={delta1:.4f} ≥ 0 (wrong sign)")

    if phi_hstar is None:
        failures.append("φ^(h*) estimate not in romano_wolf_joint.json")
    elif phi_hstar >= 0:
        failures.append(f"G3.3: φ^(h*)={phi_hstar:.4f} ≥ 0 (wrong sign)")

    if rw_p is None:
        failures.append("Romano-Wolf joint p-value not reported")
    elif rw_p > RW_ALPHA:
        failures.append(f"Romano-Wolf joint p={rw_p:.4f} > {RW_ALPHA}")

    return len(failures) == 0, failures


def check_g3_4():
    """Same sign + CI overlap for β^(h*) WAI across protocols 1, 2, 3."""
    protocols = {
        "Protocol 1": EST_DIR / "s1_wai_headline.parquet",
        "Protocol 2": EST_DIR / "s6_wai_protocol2.parquet",
        "Protocol 3": EST_DIR / "s8_wai_protocol3.parquet",
    }
    failures = []
    estimates = {}

    for name, path in protocols.items():
        if not path.exists():
            failures.append(f"{name} result not found: {path.name}")
            continue
        if HAS_PANDAS:
            df = load_parquet(path)
            hstar = df[df["h"] == 4] if df is not None and "h" in df.columns else None
            if hstar is None or len(hstar) == 0:
                failures.append(f"{name}: h=4 row not found")
                continue
            beta = hstar["beta"].iloc[0]
            ci_lo = hstar["ci_lo_90"].iloc[0]
            ci_hi = hstar["ci_hi_90"].iloc[0]
            estimates[name] = (beta, ci_lo, ci_hi)
        else:
            failures.append("pandas not installed; cannot read parquet")

    if len(estimates) == 3:
        signs = [1 if e[0] < 0 else -1 for e in estimates.values()]
        if not all(s == signs[0] for s in signs):
            failures.append("Sign inconsistency across protocols")

        vals = list(estimates.values())
        p1_lo, p1_hi = vals[0][1], vals[0][2]
        for name, (beta, lo, hi) in zip(list(estimates.keys())[1:], vals[1:]):
            overlap = lo <= p1_hi and hi >= p1_lo
            if not overlap:
                failures.append(f"Protocol 1 and {name} 90% CIs do not overlap")

    return len(failures) == 0, failures


def check_g3_5():
    """Model within ±20% of LP-IV IRFs at all 8 calibration moments."""
    cal = load_json(CAL_MOMENTS)
    if cal is None:
        return False, ["calibration_moments.json not found"]

    failures = []
    for moment_id in ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8"]:
        m = cal.get(moment_id, {})
        lp_iv = m.get("lp_iv_estimate")
        model = m.get("model_prediction")
        if lp_iv is None:
            failures.append(f"{moment_id}: LP-IV estimate not reported")
            continue
        if model is None:
            failures.append(f"{moment_id}: model prediction not reported")
            continue
        if abs(lp_iv) < 1e-10:
            failures.append(f"{moment_id}: LP-IV estimate near zero; cannot compute ratio")
            continue
        ratio = abs((model - lp_iv) / lp_iv)
        if ratio > MODEL_TOLERANCE:
            failures.append(
                f"{moment_id}: model deviates {ratio*100:.1f}% from LP-IV (threshold: {MODEL_TOLERANCE*100:.0f}%)"
            )

    return len(failures) == 0, failures


def main():
    results = {}
    all_pass = True

    stats = load_json(INSTRUMENT_STATS)
    g3_1_ok, g3_1_msg, f_stat = check_g3_1(stats)
    results["G3.1 First-stage F ≥ 23.109"] = (
        "PASS" if g3_1_ok else "FAIL", [g3_1_msg] if g3_1_msg else []
    )
    if not g3_1_ok:
        all_pass = False

    g3_23_ok, g3_23_failures = check_g3_2_3()
    results["G3.2-G3.3 δ₁<0 & φ<0, RW p≤0.05"] = (
        "PASS" if g3_23_ok else "FAIL", g3_23_failures
    )
    if not g3_23_ok:
        all_pass = False

    g3_4_ok, g3_4_failures = check_g3_4()
    results["G3.4 Protocol sign + CI overlap"] = (
        "PASS" if g3_4_ok else "FAIL", g3_4_failures
    )
    if not g3_4_ok:
        all_pass = False

    g3_5_ok, g3_5_failures = check_g3_5()
    results["G3.5 Model within ±20% of moments"] = (
        "PASS" if g3_5_ok else "FAIL", g3_5_failures
    )
    if not g3_5_ok:
        all_pass = False

    print("\n=== GATE 3: IDENTIFICATION (MAKE-OR-BREAK) ===\n")
    for criterion, (status, details) in results.items():
        print(f"  {status}  {criterion}")
        for d in details:
            print(f"        → {d}")

    if not g3_1_ok and f_stat is not None:
        print(f"\n  NOTE: F={f_stat:.3f} < {MOP_THRESHOLD_10PCT}. Anderson-Rubin CI must be used throughout.")
        print(f"        AR CI valid regardless of instrument strength.")

    print()
    if all_pass:
        print("GATE 3: PASS — proceed to frozen promotion and red-team review")
        sys.exit(0)
    else:
        print("GATE 3: FAIL — project stop. Report failure margins to human before proceeding.")
        sys.exit(1)


if __name__ == "__main__":
    main()
