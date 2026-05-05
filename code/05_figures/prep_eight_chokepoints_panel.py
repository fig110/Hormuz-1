"""
OOS placebo panel preparation per Session 4.9 Stage 5.

Produces results/exploratory/eight_chokepoints/event_window_X_panel.parquet
containing X_t^(PortWatch_tanker) for all 28 PortWatch chokepoints over
the event window 2025-12 → 2026-04, plus rank ordering by event-window
mean.

Data prep only — no plotting code in this session per S21. Plotting
happens in Session 5.5.

Output:
  results/exploratory/eight_chokepoints/event_window_X_panel.parquet
  results/exploratory/eight_chokepoints/event_window_rank.csv

Run: python3 code/05_figures/prep_eight_chokepoints_panel.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
PORTWATCH_CSV = PARENT_DATA / "raw" / "block_a_chokepoint" / "portwatch" / "portwatch_chokepoints_daily.csv"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

OUT_DIR = REPO / "results" / "exploratory" / "eight_chokepoints"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PARQUET = OUT_DIR / "event_window_X_panel.parquet"
OUT_RANK = OUT_DIR / "event_window_rank.csv"

EVENT_WINDOW_START = pd.Timestamp("2025-12-01")
EVENT_WINDOW_END = pd.Timestamp("2026-04-30")
HORMUZ_BASELINE_START = pd.Timestamp("2025-12-01")
HORMUZ_BASELINE_END = pd.Timestamp("2026-02-27")
EIGHT_HEADLINE = {
    "Strait of Hormuz", "Suez Canal", "Bab el-Mandeb Strait",
    "Bosporus Strait", "Panama Canal", "Malacca Strait",
    "Gibraltar Strait", "Dover Strait",
}


def parent_sha256(parent_id: str) -> str:
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256", "parent_no_sha")
    return "parent_id_not_found"


def main():
    pw = pd.read_csv(PORTWATCH_CSV, parse_dates=["date"])
    rows = []
    for cp, sub in pw.groupby("portname"):
        sub = sub.sort_values("date").reset_index(drop=True)
        if cp == "Strait of Hormuz":
            base_window = sub[(sub["date"] >= HORMUZ_BASELINE_START)
                                & (sub["date"] <= HORMUZ_BASELINE_END)]
        else:
            base_window = sub[(sub["date"] >= pd.Timestamp("2024-01-01"))
                                & (sub["date"] <= pd.Timestamp("2024-12-31"))]
        baseline = float(base_window["n_tanker"].mean()) if len(base_window) else float("nan")
        evt = sub[(sub["date"] >= EVENT_WINDOW_START) & (sub["date"] <= EVENT_WINDOW_END)].copy()
        evt["chokepoint"] = cp
        evt["baseline_n_tanker"] = baseline
        floored = evt["n_tanker"].where(evt["n_tanker"] > 0, 1)
        evt["X_PortWatch_tanker"] = -np.log(floored / baseline) if baseline > 0 else np.nan
        evt["floor_active"] = (evt["n_tanker"] == 0)
        evt["is_headline_eight"] = cp in EIGHT_HEADLINE
        rows.append(evt[["chokepoint", "date", "n_tanker", "n_total",
                          "baseline_n_tanker", "X_PortWatch_tanker",
                          "floor_active", "is_headline_eight"]])
    full = pd.concat(rows, ignore_index=True)
    full.to_parquet(OUT_PARQUET, index=False)
    print(f"Wrote {OUT_PARQUET.relative_to(REPO)}: {len(full)} rows × {full['chokepoint'].nunique()} chokepoints")

    # Rank ordering by event-window mean X
    rank = (full[(full["date"] >= pd.Timestamp("2026-02-28"))
                  & (full["date"] <= pd.Timestamp("2026-04-30"))]
            .groupby(["chokepoint", "is_headline_eight"])["X_PortWatch_tanker"]
            .mean()
            .reset_index()
            .sort_values("X_PortWatch_tanker", ascending=False))
    rank.to_csv(OUT_RANK, index=False)
    print()
    print("=== Rank ordering by event-window (2026-02-28 → 2026-04-30) mean X ===")
    print(rank.to_string(index=False))

    # Lineage
    inputs = [
        {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
         "sha256": parent_sha256("imf_portwatch_chokepoints_daily"),
         "role": "PortWatch n_tanker daily counts for all chokepoints"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_PARQUET,
        artifact_id="eight_chokepoints_event_window_X_panel",
        inputs=inputs,
        produced_by="code/05_figures/prep_eight_chokepoints_panel.py",
        pap_version="exploratory",
        seed=20260501,
    )
    _lineage_mod.update_consumed_by("imf_portwatch_chokepoints_daily",
                                    "eight_chokepoints_event_window_X_panel", scope="parent")


if __name__ == "__main__":
    main()
