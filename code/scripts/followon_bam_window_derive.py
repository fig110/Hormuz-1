"""BAM panel-entry amendment support — derive the BAM analysis window from the
committed Cape ramp under a PRE-STATED rule (PI ruling 2026-07-15: rule first,
then the dates it yields; no hand-picked dates).

PRE-STATED RULE (written before running):
  Input: committed cape_daily_ramp.csv (gate artifact, commit 9bb2d73).
  - ramp_start  = first date with R_30d > m + 2s (z_vs_fixed_baseline > 2).
  - peak_date   = date of max R_30d.
  - peak plateau = the maximal contiguous run of days containing peak_date with
                   R_30d >= 0.90 * peak R_30d.
  - proposed BAM price event window = the peak plateau.
  - proposed pre-anchor family = fixed pre-disruption baseline 2023-06-01..
    2023-10-31 (same convention as the gate; anchor date = last close <=
    2023-10-31 for price series).
  Descriptive derivation only; the amendment it feeds is a PROPOSAL for PI.

Output: results/exploratory/followon_scoping/bam_window_derivation.txt
Run: python3 code/scripts/followon_bam_window_derive.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from followon_dose_commensurability import OUT  # noqa: E402


def main() -> None:
    df = pd.read_csv(OUT / "cape_daily_ramp.csv", parse_dates=["date"])
    above = df[df["z_vs_fixed_baseline"] > 2]
    ramp_start = above["date"].min()
    peak_idx = df["R_30d"].idxmax()
    peak_date, peak_val = df.loc[peak_idx, "date"], float(df.loc[peak_idx, "R_30d"])

    thr = 0.90 * peak_val
    ok = (df["R_30d"] >= thr).values
    i0 = i1 = peak_idx
    while i0 - 1 >= 0 and ok[i0 - 1]:
        i0 -= 1
    while i1 + 1 < len(df) and ok[i1 + 1]:
        i1 += 1
    plat0, plat1 = df.loc[i0, "date"], df.loc[i1, "date"]

    lines = [
        "BAM window derivation (pre-stated rule in docstring; commit gate 9bb2d73)",
        f"ramp_start (first z>2 day)        : {ramp_start.date()}",
        f"peak_date / peak R_30d            : {peak_date.date()} / {peak_val:.3f}",
        f"peak plateau (R_30d >= 0.90*peak) : {plat0.date()} -> {plat1.date()} "
        f"({(plat1 - plat0).days + 1} days)",
        "proposed BAM price event window   : the peak plateau above",
        "proposed pre-anchor               : last close <= 2023-10-31 "
        "(fixed pre-disruption baseline family, same as gate)",
    ]
    (OUT / "bam_window_derivation.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
