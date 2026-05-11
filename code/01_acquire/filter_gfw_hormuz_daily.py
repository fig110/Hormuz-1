"""
Filter: Global Fishing Watch AIS vessel-presence → daily unique-MMSI count.

Reads the parent repo's GFW 4Wings v3 presence data
(`../../Data/raw/block_a_chokepoint/gfw/gfw_ais_presence_hormuz.jsonl`,
876 MB, CC BY 4.0) and aggregates daily unique-MMSI counts in the Hormuz
polygon (26.20–27.00°N, 56.05–56.95°E, ~50 nm box) for Item 7's
cross-validation against the PortWatch transit collapse.

Filter convention (per parent's `code/scripts/fetch_gfw_ais_presence.py`
docstring, line 17): "tanker + cargo vessels (post-pull)". Note: the
GFW 4Wings public vessel-type taxonomy does NOT include an explicit
"TANKER" label (verified across all 1,837,307 records in the jsonl;
vesselType values are OTHER, CARGO, PASSENGER, FISHING, GEAR, BUNKER,
SEISMIC_VESSEL, CARRIER, NA). Applying the documented filter mechanically
therefore yields CARGO-only records; we report this filter result as
`unique_mmsi_cargo` and also report `unique_mmsi_all` (no vessel-type
filter) as a supplementary column to disclose the scope clearly.

Output: `data/processed/gfw_hormuz_daily_unique_mmsi.parquet`
Schema: `date`, `unique_mmsi_cargo`, `unique_mmsi_all`, `n_records_raw`

Coverage: 2026-01-01 → 2026-05-01 (jsonl extent in event-window slice).

License: CC BY 4.0 — attribution to Global Fishing Watch required in any
downstream publication that reports this series.

Run: python3 code/01_acquire/filter_gfw_hormuz_daily.py
"""
import sys
import time
import json
from pathlib import Path
from collections import defaultdict

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

GFW_JSONL = REPO / ".." / ".." / "Data" / "raw" / "block_a_chokepoint" / "gfw" / "gfw_ais_presence_hormuz.jsonl"
OUT = REPO / "data" / "processed" / "gfw_hormuz_daily_unique_mmsi.parquet"

DATE_START = "2026-01-01"
DATE_END = "2026-05-01"
CARGO_LABELS = {"CARGO"}  # "TANKER" not present in GFW's free vessel-type taxonomy


def main() -> int:
    if not GFW_JSONL.exists():
        raise FileNotFoundError(f"GFW jsonl not found: {GFW_JSONL.resolve()}")

    t_start = time.time()
    print(f"Reading {GFW_JSONL.resolve().name} (this may take a moment) ...")

    # Per-day per-vessel-type unique MMSI sets
    mmsi_cargo: dict[str, set] = defaultdict(set)
    mmsi_all: dict[str, set] = defaultdict(set)
    n_records_raw: dict[str, int] = defaultdict(int)

    total = 0
    in_window = 0
    with open(GFW_JSONL) as f:
        for line in f:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            total += 1
            date = d.get("date", "")
            if not (DATE_START <= date <= DATE_END):
                continue
            in_window += 1
            mmsi = d.get("mmsi") or d.get("vesselId") or ""
            vt = d.get("vesselType", "") or ""
            mmsi_all[date].add(mmsi)
            n_records_raw[date] += 1
            if vt in CARGO_LABELS:
                mmsi_cargo[date].add(mmsi)

    print(f"Total records in jsonl:    {total:,}")
    print(f"Records in event window:   {in_window:,}")
    print(f"Distinct dates in window:  {len(mmsi_all)}")

    # Build daily series, dense over the full window
    dates = pd.date_range(DATE_START, DATE_END, freq="D").strftime("%Y-%m-%d").tolist()
    rows = []
    for date in dates:
        rows.append({
            "date": date,
            "unique_mmsi_cargo": len(mmsi_cargo.get(date, set())),
            "unique_mmsi_all": len(mmsi_all.get(date, set())),
            "n_records_raw": n_records_raw.get(date, 0),
        })
    out = pd.DataFrame(rows)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}: {len(out)} daily rows")

    # Diagnostics
    out["date_dt"] = pd.to_datetime(out["date"])

    def window_mean(start, end, col):
        s = pd.Timestamp(start)
        e = pd.Timestamp(end)
        sub = out[(out["date_dt"] >= s) & (out["date_dt"] <= e)]
        return float(sub[col].mean()), len(sub)

    print("\n=== Headline windows (mean daily unique-MMSI) ===")
    for name, (s, e) in [
        ("Pre-event baseline (2026-01-15 to 2026-02-27)", ("2026-01-15", "2026-02-27")),
        ("Event week        (2026-02-28 to 2026-03-06)", ("2026-02-28", "2026-03-06")),
        ("Post-event final  (2026-04-25 to 2026-05-01)", ("2026-04-25", "2026-05-01")),
    ]:
        cargo_mean, n_cargo = window_mean(s, e, "unique_mmsi_cargo")
        all_mean, n_all = window_mean(s, e, "unique_mmsi_all")
        print(f"  {name}:")
        print(f"      cargo-only mean: {cargo_mean:7.2f}/day  (over {n_cargo} days)")
        print(f"      all-types mean:  {all_mean:7.2f}/day  (over {n_all} days)")

    # Drop magnitude
    cargo_base, _ = window_mean("2026-01-15", "2026-02-27", "unique_mmsi_cargo")
    cargo_event, _ = window_mean("2026-02-28", "2026-03-06", "unique_mmsi_cargo")
    cargo_post, _ = window_mean("2026-04-25", "2026-05-01", "unique_mmsi_cargo")
    all_base, _ = window_mean("2026-01-15", "2026-02-27", "unique_mmsi_all")
    all_event, _ = window_mean("2026-02-28", "2026-03-06", "unique_mmsi_all")
    all_post, _ = window_mean("2026-04-25", "2026-05-01", "unique_mmsi_all")

    print("\n=== Percent drops vs pre-event baseline ===")
    print(f"  cargo-only:  event-week {100*(cargo_event-cargo_base)/max(cargo_base,1e-9):+6.1f}%, "
          f"post-event {100*(cargo_post-cargo_base)/max(cargo_base,1e-9):+6.1f}%")
    print(f"  all-types:   event-week {100*(all_event-all_base)/max(all_base,1e-9):+6.1f}%, "
          f"post-event {100*(all_post-all_base)/max(all_base,1e-9):+6.1f}%")

    elapsed = time.time() - t_start
    print(f"\nWall-clock: {elapsed:.1f}s")

    # Lineage sidecar
    inputs = [
        {"source": "parent_dataset_id:gfw_ais_presence_hormuz_hourly",
         "sha256": "see ../../Data/manifest.json gfw_ais_presence_hormuz_hourly entry",
         "role": "Global Fishing Watch 4Wings v3 vessel-presence in Hormuz polygon, hourly"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="gfw_hormuz_daily_unique_mmsi",
        inputs=inputs,
        produced_by="code/01_acquire/filter_gfw_hormuz_daily.py",
        pap_version="exploratory",
        seed=None,  # Deterministic aggregation; no RNG.
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
