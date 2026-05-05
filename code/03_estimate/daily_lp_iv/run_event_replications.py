"""
OOS replication of daily LP-IV across Suez 2021 / BAM 2024 / RU-UA 2022.

SKELETON (Session 4.11 Stage 2 S10): prints "ready to run" and lists
the inputs / event windows. Estimation runs only with --run flag.

For each OOS event:
  - Pin chokepoint X_t from the per-chokepoint event-window panel
    (data/processed/transit_collapse_intensity_daily_other_chokepoints.parquet)
  - Pin event window from code/01_acquire/event_dates.yaml
  - Re-fit the same LP-IV outcome × horizon grid as the Hormuz spec
  - Output to results/exploratory/daily_lp_iv/<event>/lp_iv_estimates.parquet

Run: python3 code/03_estimate/daily_lp_iv/run_event_replications.py
Run (Session 6): python3 code/03_estimate/daily_lp_iv/run_event_replications.py --run
"""
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[3]
EVENT_DATES = REPO / "code" / "01_acquire" / "event_dates.yaml"
PER_CHOKEPOINT = REPO / "data" / "processed" / "transit_collapse_intensity_daily_other_chokepoints.parquet"
PANEL = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"

EVENTS = [
    ("suez_2021", "Suez Canal", "Suez Ever Given grounding (2021-03-23 → 2021-03-29)"),
    ("bab_el_mandeb_2024", "Bab el-Mandeb Strait", "Houthi disruption (2024-11-01 → 2025-02-28)"),
    ("russia_ukraine_gas_2022", "Bosporus Strait", "Russia-Ukraine gas / grain corridor (2022-02-24 → 2022-09-30)"),
]


def main():
    if "--run" not in sys.argv:
        print("=== Daily LP-IV OOS replications — SKELETON MODE ===")
        if EVENT_DATES.exists():
            with open(EVENT_DATES) as f:
                ev = yaml.safe_load(f)
            print(f"Event date file: {EVENT_DATES.relative_to(REPO)}")
            for ev_name, _, _ in EVENTS:
                meta = ev.get("events", {}).get(ev_name)
                if meta:
                    print(f"  {ev_name}: {meta.get('event_start')} → {meta.get('event_end')}")
        if PER_CHOKEPOINT.exists():
            import pandas as pd
            df = pd.read_parquet(PER_CHOKEPOINT)
            cps = df["chokepoint"].unique()
            print(f"\nPer-chokepoint X_t panel: {PER_CHOKEPOINT.relative_to(REPO)}")
            print(f"  available chokepoints: {sorted(cps)}")
        if PANEL.exists():
            print(f"\nDaily LP-IV outcomes panel: {PANEL.relative_to(REPO)}")
        print()
        print(f"Events to replicate ({len(EVENTS)}):")
        for ev_name, cp, desc in EVENTS:
            print(f"  {ev_name:30s} → chokepoint '{cp}'")
            print(f"    {desc}")
        print()
        print("READY TO RUN. Add --run flag to execute the OOS replications in Session 6.")
        return 0

    print("ERROR: --run mode for OOS replications is the Session 6 estimation work.")
    print("       Build out the per-event LP-IV loop in Session 6 modelled on")
    print("       estimate_lp_iv.py, with chokepoint-specific X_t lookup from")
    print("       transit_collapse_intensity_daily_other_chokepoints.parquet.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
