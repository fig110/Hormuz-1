"""FOLLOW-ON SCOPING — BAM drawdown-window detection (descriptive follow-up).

Motivation (surfaced by followon_dose_commensurability.py): the committed
Paper-1 BAM window (2024-11-01 -> 2025-02-28) shows NO throughput loss
(n_tanker +1.3%, n_total +5.3% vs its own 120-day baseline) — the Houthi
rerouting evidently predates that window. This script DATES the actual
drawdown from the data.

PRE-REGISTERED RULE (written before running; identical to the Panama rule):
  the 90-day window with the minimum rolling mean of n_total for
  'Bab el-Mandeb Strait' inside search range 2023-06-01 -> 2025-06-30;
  then recompute the same metric set (same code) against the 120 days
  ending the day before the detected window start. Descriptive only;
  no decision rule attaches.

Output: results/exploratory/followon_scoping/bam_detected_window_metrics.csv
Run: python3 code/scripts/followon_bam_window_detect.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(REPO / "code" / "scripts"))
from followon_dose_commensurability import SRC, OUT, metrics  # noqa: E402

SEARCH = (pd.Timestamp("2023-06-01"), pd.Timestamp("2025-06-30"))


def main() -> None:
    df = pd.read_csv(SRC, usecols=["date", "portname", "n_tanker", "n_total"])
    df["d"] = pd.to_datetime(df["date"])
    g = df[df["portname"] == "Bab el-Mandeb Strait"].sort_values("d")
    roll = g.set_index("d")["n_total"].rolling("90D").mean()
    roll = roll[(roll.index >= SEARCH[0] + pd.Timedelta(days=90)) & (roll.index <= SEARCH[1])]
    end = roll.idxmin()
    start = end - pd.Timedelta(days=89)
    row = {"event": "bam_detected", "chokepoint": "Bab el-Mandeb Strait",
           "start": str(start.date()), "end": str(end.date()),
           "window_source": "DATA-DRIVEN min 90D rolling n_total, search 2023-06..2025-06 (rule pre-registered)"}
    for col in ("n_tanker", "n_total"):
        row.update(metrics(g, start, end, col))
    out = pd.DataFrame([row])
    out.to_csv(OUT / "bam_detected_window_metrics.csv", index=False)
    with pd.option_context("display.width", 250):
        print(out.to_string(index=False, float_format=lambda x: f"{x:+.3f}"))


if __name__ == "__main__":
    main()
