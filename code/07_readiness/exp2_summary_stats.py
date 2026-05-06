"""
Experiment 2 — Summary statistics table.

Computes means, SDs, min, max for all outcome variables and X_t variants,
separately for the pre-event baseline window and the event window.

Pre-event baseline: 2024-01-01 – 2026-02-27 (full pre-event panel)
Event window:       2026-02-28 – 2026-05-04

Output: results/exploratory/readiness/exp2_summary_stats.parquet
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from shared import transform_outcome

PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
OUT   = REPO / "results" / "exploratory" / "readiness" / "exp2_summary_stats.parquet"
LINEAGE = OUT.with_suffix(".parquet.lineage.yaml")

EVENT_START = "2026-02-28"

SERIES_SPECS = [
    ("brent_fred",       "log_diff",    "Brent crude (% change)"),
    ("ovx",              "level_diff",  "OVX (Δ index pts)"),
    ("vix",              "level_diff",  "VIX (Δ index pts)"),
    ("move_close",       "level_diff",  "MOVE (Δ index pts)"),
    ("stoxx600_close",   "log_diff",    "STOXX 600 (% change)"),
    ("eurusd",           "log_diff",    "EUR/USD (% change)"),
    ("X_PortWatch_tanker", "level",     "X_PortWatch_tanker (log-ratio)"),
    ("X_PortWatch_total",  "level",     "X_PortWatch_total (log-ratio)"),
]


def describe_window(df: pd.DataFrame, label: str) -> pd.DataFrame:
    rows = []
    for col, kind, desc in SERIES_SPECS:
        if col not in df.columns:
            continue
        if kind == "log_diff":
            s = transform_outcome(df[col], "log_diff").dropna()
        elif kind == "level_diff":
            s = transform_outcome(df[col], "level_diff").dropna()
        else:
            s = df[col].dropna()
        rows.append({
            "window":    label,
            "variable":  col,
            "label":     desc,
            "n_obs":     len(s),
            "mean":      float(s.mean()),
            "std":       float(s.std()),
            "median":    float(s.median()),
            "min":       float(s.min()),
            "max":       float(s.max()),
            "pct5":      float(s.quantile(0.05)),
            "pct95":     float(s.quantile(0.95)),
        })
    return pd.DataFrame(rows)


def main():
    panel = pd.read_parquet(PANEL)
    panel["date_utc"] = pd.to_datetime(panel["date_utc"])

    pre  = panel[panel["date_utc"] < EVENT_START].copy().reset_index(drop=True)
    post = panel[panel["date_utc"] >= EVENT_START].copy().reset_index(drop=True)

    print(f"Pre-event window:  {pre['date_utc'].min().date()} – {pre['date_utc'].max().date()}"
          f"  ({len(pre)} rows)")
    print(f"Event window:      {post['date_utc'].min().date()} – {post['date_utc'].max().date()}"
          f"  ({len(post)} rows)")

    stats_pre  = describe_window(pre,  "pre_event")
    stats_post = describe_window(post, "event_window")

    df = pd.concat([stats_pre, stats_post], ignore_index=True)

    print("\nSummary statistics (mean ± std):")
    for col, _, desc in SERIES_SPECS:
        r_pre  = df[(df["variable"] == col) & (df["window"] == "pre_event")]
        r_post = df[(df["variable"] == col) & (df["window"] == "event_window")]
        if len(r_pre) and len(r_post):
            print(f"  {col:25s}  pre: {r_pre.iloc[0]['mean']:+.4f} ± {r_pre.iloc[0]['std']:.4f}"
                  f"   event: {r_post.iloc[0]['mean']:+.4f} ± {r_post.iloc[0]['std']:.4f}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT, index=False)
    print(f"\nSaved: {OUT}")

    lineage = f"""artifact_id: exp2_summary_stats
produced_at: {datetime.now(timezone.utc).isoformat()}
produced_by:
  script_path: code/07_readiness/exp2_summary_stats.py
  git_sha: "see git log"
pap_version: exploratory
inputs:
  - source: "this_repo_dataset_id:daily_lp_iv_panel"
    sha256: "see data/processed/daily_lp_iv_panel.parquet.lineage.yaml"
    role: "LP panel — split at 2026-02-28 for pre/post summary statistics"
seed: null
description: >
  Summary statistics for all outcomes and X_t variants,
  split by pre-event baseline (2024-01-01 to 2026-02-27)
  and event window (2026-02-28 to 2026-05-04).
"""
    LINEAGE.write_text(lineage)
    print(f"Lineage: {LINEAGE}")


if __name__ == "__main__":
    main()
