"""FOLLOW-ON SCOPING — BAM dose under a FIXED (non-trailing) baseline.

Motivation: followon_bam_window_detect.py shows the trailing-120d baseline
chases BAM's gradual decline down, yielding a near-zero measured dose for a
manifestly large persistent rerouting. This computes the same detected-window
event mean against a FIXED calendar reference window, to quantify how much the
baseline convention alone changes the measured dose.

PRE-REGISTERED RULE (written before running): fixed reference window =
2023-06-01 -> 2023-10-31 (a calendar choice made for being clearly before the
late-2023 disruption period; no event-date claim attached). Event window =
the detected 2024-06-20 -> 2024-09-17 from bam_detected_window_metrics.csv
(read from the committed artifact, not re-detected). Metrics: pct_loss and
z_mean/z_min_day against the FIXED window's mean/SD. Descriptive only.

Output: results/exploratory/followon_scoping/bam_fixed_baseline_metrics.csv
Run: python3 code/scripts/followon_bam_fixed_baseline.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "scripts"))
from followon_dose_commensurability import SRC, OUT  # noqa: E402

FIX0, FIX1 = pd.Timestamp("2023-06-01"), pd.Timestamp("2023-10-31")


def main() -> None:
    det = pd.read_csv(OUT / "bam_detected_window_metrics.csv").iloc[0]
    start, end = pd.Timestamp(det["start"]), pd.Timestamp(det["end"])

    df = pd.read_csv(SRC, usecols=["date", "portname", "n_tanker", "n_total"])
    df["d"] = pd.to_datetime(df["date"])
    g = df[df["portname"] == "Bab el-Mandeb Strait"].sort_values("d")

    rows = []
    for col in ("n_tanker", "n_total"):
        fix = g[(g["d"] >= FIX0) & (g["d"] <= FIX1)][col]
        ev = g[(g["d"] >= start) & (g["d"] <= end)][col]
        m, sd = float(fix.mean()), float(fix.std(ddof=1))
        em = float(ev.mean())
        rows.append({"series": col, "fixed_ref": f"{FIX0.date()}..{FIX1.date()}",
                     "event_window": f"{start.date()}..{end.date()}",
                     "ref_mean": m, "ref_sd": sd, "event_mean": em,
                     "pct_loss": (em - m) / m, "z_mean": (em - m) / sd,
                     "z_min_day": (float(ev.min()) - m) / sd})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "bam_fixed_baseline_metrics.csv", index=False)
    with pd.option_context("display.width", 200):
        print(out.to_string(index=False, float_format=lambda x: f"{x:+.3f}"))


if __name__ == "__main__":
    main()
