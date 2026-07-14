"""BAM FEASIBILITY GATE — PAP §5, tag followon-pap-v0.1 (PI-authorized 2026-07-14).

Implements the pre-registered numeric rule VERBATIM from the tagged PAP; this
docstring restates it and the code does not deviate:

  Data: n_total, 'Cape of Good Hope', committed parent panel
        (parent_dataset_id: imf_portwatch_chokepoints_daily). Committed data only.
  Fixed baseline: 2023-06-01 -> 2023-10-31 (mean m, daily SD s).
  Ramp statistic: 30-day rolling mean R_t over 2023-11-01 -> 2024-12-31.
  PASS       : R_t > m + 2s for >= 60 consecutive calendar days AND peak R_t >= 1.15*m
  BORDERLINE : longest k=2 run in [30,60) days; or >=60 days at k in [1,2);
               or peak R_t/m in [1.10, 1.15)   -> HALT
  FAIL       : anything else

On PASS the BAM rerouting dose is Cape excess transits over the fixed baseline
(% and SD units). Verdict is HALTed to PI regardless.

Outputs: results/exploratory/followon_scoping/bam_gate_report.txt
         results/exploratory/followon_scoping/cape_daily_ramp.csv
Run: python3 code/scripts/gate_bam_feasibility.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from followon_dose_commensurability import SRC, OUT  # noqa: E402

BASE0, BASE1 = pd.Timestamp("2023-06-01"), pd.Timestamp("2023-10-31")
EVAL0, EVAL1 = pd.Timestamp("2023-11-01"), pd.Timestamp("2024-12-31")


def longest_run(mask: pd.Series) -> int:
    """Longest run of consecutive True values (daily series, calendar days)."""
    best = cur = 0
    for v in mask.values:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def main() -> None:
    df = pd.read_csv(SRC, usecols=["date", "portname", "n_total"])
    df["d"] = pd.to_datetime(df["date"])
    g = df[df["portname"] == "Cape of Good Hope"].sort_values("d").set_index("d")
    if g.empty:
        raise SystemExit("FAIL LOUD: 'Cape of Good Hope' absent from committed panel")

    base = g[(g.index >= BASE0) & (g.index <= BASE1)]["n_total"]
    m, s = float(base.mean()), float(base.std(ddof=1))

    roll = g["n_total"].rolling("30D").mean()
    R = roll[(roll.index >= EVAL0) & (roll.index <= EVAL1)]

    run_k2 = longest_run(R > m + 2 * s)
    run_k1 = longest_run(R > m + 1 * s)
    peak = float(R.max())
    peak_ratio = peak / m

    if run_k2 >= 60 and peak_ratio >= 1.15:
        verdict = "PASS"
    elif (30 <= run_k2 < 60) or (run_k1 >= 60 and run_k2 < 60) or (1.10 <= peak_ratio < 1.15):
        verdict = "BORDERLINE - HALT for PI"
    else:
        verdict = "FAIL"

    daily = pd.DataFrame({"date": R.index.date, "R_30d": R.values,
                          "z_vs_fixed_baseline": (R.values - m) / s,
                          "pct_vs_fixed_baseline": R.values / m - 1.0})
    daily.to_csv(OUT / "cape_daily_ramp.csv", index=False)

    lines = [
        "BAM FEASIBILITY GATE — PAP §5 (followon-pap-v0.1)",
        "=" * 60,
        f"series: Cape of Good Hope n_total (committed parent panel)",
        f"fixed baseline {BASE0.date()}..{BASE1.date()}: m = {m:.3f}, s = {s:.3f}",
        f"evaluation window {EVAL0.date()}..{EVAL1.date()}",
        f"longest run R_t > m+2s : {run_k2} consecutive days (rule: >= 60)",
        f"longest run R_t > m+1s : {run_k1} consecutive days",
        f"peak R_t = {peak:.3f}  ->  peak/m = {peak_ratio:.4f} (rule: >= 1.15)",
        f"peak z vs fixed baseline = {(peak - m) / s:+.3f} SD",
        "",
        f"VERDICT: {verdict}",
    ]
    (OUT / "bam_gate_report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
