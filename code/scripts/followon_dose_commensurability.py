"""FOLLOW-ON SCOPING — dose-commensurability measurement (descriptive only).

Purpose: back the dose-commensurability memo with MEASURED throughput-loss
magnitudes and shapes for the four candidate events, from committed data only.
This is descriptive scoping — no estimation, no hypothesis test, no paper claim.

Data: parent-repo raw PortWatch daily chokepoint panel
  ../../Data/raw/block_a_chokepoint/portwatch/portwatch_chokepoints_daily.csv
  (parent_dataset_id: imf_portwatch_chokepoints_daily; parent manifest is the
  provenance authority; READ-ONLY).

PRE-REGISTERED RULES (written before running; not tuned after seeing output):
  Events and windows:
    - suez_2021:    Suez Canal,          2021-03-23 -> 2021-04-30   (committed
                    window from code/03_estimate/daily_lp_iv/run_event_replications.py)
    - bam_2024:     Bab el-Mandeb Strait, 2024-11-01 -> 2025-02-28  (same source)
    - hormuz_2026:  Strait of Hormuz,    2026-02-28 -> 2026-03-31   (closure date
                    per flagship; end = calendar month end, descriptive only)
    - panama_drought: Panama Canal — NO committed window exists. DATA-DRIVEN rule:
                    the 90-day window with the minimum rolling mean of n_total
                    inside 2023-01-01 -> 2024-12-31. Reported as detected, with
                    its dates; the detection rule is this line, fixed in advance.
  Baseline: the 120 calendar days ending the day before event_start
            (for panama: ending the day before the detected window start).
  Metrics (each on n_tanker and n_total):
    - pct_loss  = (event_mean - baseline_mean) / baseline_mean
    - z_mean    = (event_mean - baseline_mean) / baseline_daily_SD
    - z_min_day = (worst event-window day - baseline_mean) / baseline_daily_SD
    - persist_frac = share of event-window days below baseline_mean - 2*SD
  No decision rule attaches to these numbers — they inform a memo, and the
  memo's recommendation is the PI's to ratify. Any anomaly (e.g., a candidate
  event showing NO drawdown) is surfaced, not resolved.

Outputs: results/exploratory/followon_scoping/dose_commensurability_metrics.csv
         results/exploratory/followon_scoping/event_series_daily.csv
Run: python3 code/scripts/followon_dose_commensurability.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
SRC = REPO.parents[1] / "Data" / "raw" / "block_a_chokepoint" / "portwatch" / \
    "portwatch_chokepoints_daily.csv"
OUT = REPO / "results" / "exploratory" / "followon_scoping"
OUT.mkdir(parents=True, exist_ok=True)

EVENTS = [
    {"name": "suez_2021", "chokepoint": "Suez Canal",
     "start": "2021-03-23", "end": "2021-04-30", "window_source": "committed run_event_replications.py"},
    {"name": "bam_2024", "chokepoint": "Bab el-Mandeb Strait",
     "start": "2024-11-01", "end": "2025-02-28", "window_source": "committed run_event_replications.py"},
    {"name": "hormuz_2026", "chokepoint": "Strait of Hormuz",
     "start": "2026-02-28", "end": "2026-03-31", "window_source": "flagship closure date"},
]
PANAMA_SEARCH = ("2023-01-01", "2024-12-31")
BASELINE_DAYS = 120


def metrics(g: pd.DataFrame, start: pd.Timestamp, end: pd.Timestamp, col: str) -> dict:
    base = g[(g["d"] >= start - pd.Timedelta(days=BASELINE_DAYS)) & (g["d"] < start)]
    ev = g[(g["d"] >= start) & (g["d"] <= end)]
    m, sd = float(base[col].mean()), float(base[col].std(ddof=1))
    em = float(ev[col].mean())
    return {
        f"{col}_baseline_mean": m, f"{col}_baseline_sd": sd,
        f"{col}_event_mean": em,
        f"{col}_pct_loss": (em - m) / m,
        f"{col}_z_mean": (em - m) / sd,
        f"{col}_z_min_day": (float(ev[col].min()) - m) / sd,
        f"{col}_persist_frac": float((ev[col] < m - 2 * sd).mean()),
    }


def main() -> None:
    df = pd.read_csv(SRC, usecols=["date", "portname", "n_tanker", "n_total"])
    df["d"] = pd.to_datetime(df["date"])

    # Panama data-driven window (pre-registered rule in docstring)
    pan = df[df["portname"] == "Panama Canal"].sort_values("d").reset_index(drop=True)
    s0, s1 = pd.Timestamp(PANAMA_SEARCH[0]), pd.Timestamp(PANAMA_SEARCH[1])
    roll = pan.set_index("d")["n_total"].rolling("90D").mean()
    roll = roll[(roll.index >= s0 + pd.Timedelta(days=90)) & (roll.index <= s1)]
    end_p = roll.idxmin()
    start_p = end_p - pd.Timedelta(days=89)
    events = EVENTS + [{"name": "panama_drought", "chokepoint": "Panama Canal",
                        "start": str(start_p.date()), "end": str(end_p.date()),
                        "window_source": "DATA-DRIVEN min 90D rolling n_total (rule pre-registered)"}]

    rows, series = [], []
    for e in events:
        g = df[df["portname"] == e["chokepoint"]].sort_values("d")
        if g.empty:
            raise SystemExit(f"FAIL LOUD: chokepoint '{e['chokepoint']}' absent from {SRC}")
        start, end = pd.Timestamp(e["start"]), pd.Timestamp(e["end"])
        row = {"event": e["name"], "chokepoint": e["chokepoint"],
               "start": e["start"], "end": e["end"], "window_source": e["window_source"],
               "n_event_days": int(((g["d"] >= start) & (g["d"] <= end)).sum())}
        for col in ("n_tanker", "n_total"):
            row.update(metrics(g, start, end, col))
        rows.append(row)
        keep = g[(g["d"] >= start - pd.Timedelta(days=BASELINE_DAYS)) & (g["d"] <= end)].copy()
        keep["event"] = e["name"]
        series.append(keep[["event", "d", "n_tanker", "n_total"]])

    out = pd.DataFrame(rows)
    out.to_csv(OUT / "dose_commensurability_metrics.csv", index=False)
    pd.concat(series).to_csv(OUT / "event_series_daily.csv", index=False)

    with pd.option_context("display.width", 250):
        cols = ["event", "start", "end",
                "n_tanker_pct_loss", "n_tanker_z_mean", "n_tanker_z_min_day", "n_tanker_persist_frac",
                "n_total_pct_loss", "n_total_z_mean", "n_total_z_min_day", "n_total_persist_frac"]
        print(out[cols].to_string(index=False, float_format=lambda x: f"{x:+.3f}"))


if __name__ == "__main__":
    main()
