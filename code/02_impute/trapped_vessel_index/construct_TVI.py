"""
Construct the Trapped-Vessel Index from GFW SAR detections (Hormuz polygon).

Per Amendment 5 §5.3 Decision 2 (Session 4.9): SAR detection counts become
a separate descriptive signal capturing stuck-tanker accumulation during
the closure. The 44% SAR decline vs the 96% PortWatch gate-crossing decline
in March 2026 is itself evidence of trapped vessels — consistent with the
IEA OMR April 2026 estimate of ~390 trapped tankers (~210 laden).

This is NOT an LP-IV instrument and NOT a robustness comparator for X_t.
It is a descriptive auxiliary signal for the chokepoint-multiplier
interpretation in §3 and for figures in Session 5.5.

Output: data/processed/trapped_vessel_index_daily.parquet
        Columns: date_utc, sar_detections_count, sar_index_normalized

`sar_index_normalized` = log(sar_t / sar_baseline) with positive sign
indicating ABOVE-baseline detection density (i.e., accumulation).

Sentinel-1 revisit caveats apply (see code/02_impute/transit_intensity/MODEL.md
§3.4): satellite-count step changes (S1B failure 2021-12; S1C operational
2025-01; S1D added 2026-04-17) shift the baseline density. Mitigation:
report only Hormuz post-2025-12 baselined trends; do NOT compare across
the 2021-12 / 2025-01 step boundaries without a satellite-count control.

Run: python3 code/02_impute/trapped_vessel_index/construct_TVI.py
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
GFW_SAR_JSONL = PARENT_DATA / "raw" / "block_a_chokepoint" / "gfw" / "gfw_sar_detections_hormuz.jsonl"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

OUT = REPO / "data" / "processed" / "trapped_vessel_index_daily.parquet"
OUT.parent.mkdir(parents=True, exist_ok=True)

# Same baseline window as X_t for direct comparability with PortWatch
BASELINE_START = pd.Timestamp("2025-12-01")
BASELINE_END = pd.Timestamp("2026-02-27")


def parent_sha256(parent_id: str) -> str:
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256", "parent_no_sha")
    return "parent_id_not_found"


def aggregate_sar(jsonl_path: Path) -> pd.DataFrame:
    """Sum SAR detection counts across spatial cells per date."""
    daily = defaultdict(int)
    with open(jsonl_path) as f:
        for line in f:
            try:
                rec = json.loads(line)
            except Exception:
                continue
            d = rec.get("date")
            n = rec.get("detections")
            if d and n is not None:
                daily[d] += int(n)
    rows = [{"date_utc": pd.Timestamp(d), "sar_detections_count": v}
            for d, v in daily.items()]
    return pd.DataFrame(rows).sort_values("date_utc").reset_index(drop=True)


def main():
    print("Aggregating GFW SAR detections (Hormuz polygon) to daily counts …")
    df = aggregate_sar(GFW_SAR_JSONL)
    print(f"  {len(df)} daily rows, {df['date_utc'].min().date()} → {df['date_utc'].max().date()}")

    # Baseline mean
    bw = df[(df["date_utc"] >= BASELINE_START) & (df["date_utc"] <= BASELINE_END)]
    baseline = float(bw["sar_detections_count"].mean())
    print(f"\nBaseline ({BASELINE_START.date()} → {BASELINE_END.date()}): {baseline:.2f} detections/day")

    # Normalized index — positive means above-baseline density (accumulation)
    floored = df["sar_detections_count"].where(df["sar_detections_count"] > 0, 1)
    df["sar_index_normalized"] = np.log(floored / baseline)
    df["floor_active"] = (df["sar_detections_count"] == 0)

    df.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}: {len(df)} rows")

    # Lineage
    inputs = [
        {"source": "parent_dataset_id:gfw_sar_detections_hormuz",
         "sha256": parent_sha256("gfw_sar_detections_hormuz"),
         "role": "GFW SAR Vessel Presence; aggregated to daily detection counts in Hormuz polygon"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="trapped_vessel_index_daily",
        inputs=inputs,
        produced_by="code/02_impute/trapped_vessel_index/construct_TVI.py",
        pap_version="exploratory",
        seed=20260501,
    )
    _lineage_mod.update_consumed_by("gfw_sar_detections_hormuz",
                                    "trapped_vessel_index_daily", scope="parent")

    # Summary
    print("\n=== SUMMARY ===")
    print(f"Pre-event 2025-Q4 mean: {df[(df['date_utc']>=pd.Timestamp('2025-10-01'))&(df['date_utc']<=pd.Timestamp('2025-12-31'))]['sar_detections_count'].mean():.2f}/day")
    print(f"March 2026 mean:        {df[(df['date_utc']>=pd.Timestamp('2026-03-01'))&(df['date_utc']<=pd.Timestamp('2026-03-31'))]['sar_detections_count'].mean():.2f}/day")
    print(f"April 2026 mean:        {df[(df['date_utc']>=pd.Timestamp('2026-04-01'))&(df['date_utc']<=pd.Timestamp('2026-04-30'))]['sar_detections_count'].mean():.2f}/day")
    march_mean = df[(df['date_utc']>=pd.Timestamp('2026-03-01'))&(df['date_utc']<=pd.Timestamp('2026-03-31'))]['sar_detections_count'].mean()
    decline_pct = (1 - march_mean/baseline) * 100
    print(f"\nMarch decline vs baseline: {decline_pct:.1f}%")
    print(
        f"  (compare to PortWatch n_tanker March decline ~96%; the gap is "
        "evidence of stuck vessels detected by SAR but not crossing the gate)"
    )


if __name__ == "__main__":
    main()
