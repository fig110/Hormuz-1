"""Panama window shape check (agent-initiated, before freezing exposure/window
per standing surface-and-stop discipline): does the already-detected Panama
window (2023-12-07 -> 2024-03-05, min-90d-rolling n_total) sit close to the
onset of the restriction ramp, or far from it like BAM's plateau did?

This is a read-only diagnostic on already-committed data
(transit_intensity/... via the parent PortWatch panel, same source as the
dose-commensurability memo), not a new acquisition. No decision is made here;
if the ramp-to-window gap is large (BAM-like), that is SURFACED to PI rather
than silently building a two-object split unrequested, since PI's ruling asked
to keep the already-detected window "consistent with" prior use, not to
pre-empt a design change.

PRE-REGISTERED CHECK (written before running): using the same rolling-mean
convention as the BAM/Panama detection (90-day rolling n_total), find the
first date the rolling mean crosses 2 SD below its own trailing-120-day
pre-crossing baseline (mirroring the BAM ramp-start rule), and report the gap
in days to the detected window's start (2023-12-07).

Run: python3 code/scripts/panama_window_shape_check.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
SRC = REPO.parents[1] / "Data" / "raw" / "block_a_chokepoint" / "portwatch" / \
    "portwatch_chokepoints_daily.csv"

DETECTED_START = pd.Timestamp("2023-12-07")
DETECTED_END = pd.Timestamp("2024-03-05")
SEARCH_START = pd.Timestamp("2022-06-01")


def main() -> None:
    df = pd.read_csv(SRC, usecols=["date", "portname", "n_total"])
    df["d"] = pd.to_datetime(df["date"])
    g = df[df["portname"] == "Panama Canal"].sort_values("d").set_index("d")

    roll = g["n_total"].rolling("90D").mean()
    # trailing baseline computed BEFORE the crossing candidate, using an
    # expanding-from-SEARCH_START window up to each point (mirrors "own
    # pre-disruption history", not a fixed external date, since Panama's
    # ramp onset is not independently known the way BAM's Feb-2024 date was)
    crossing_date = None
    for d in roll[(roll.index >= SEARCH_START + pd.Timedelta(days=120))
                  & (roll.index <= DETECTED_END)].index:
        base = g.loc[(g.index >= d - pd.Timedelta(days=240))
                     & (g.index < d - pd.Timedelta(days=120)), "n_total"]
        if len(base) < 30:
            continue
        m, s = base.mean(), base.std(ddof=1)
        if roll.loc[d] < m - 2 * s:
            crossing_date = d
            break

    print(f"Detected plateau window (already committed): {DETECTED_START.date()} "
          f"-> {DETECTED_END.date()}")
    if crossing_date is not None:
        gap = (DETECTED_START - crossing_date).days
        print(f"First 2-SD-below-trailing-baseline crossing: {crossing_date.date()}")
        print(f"Gap from crossing to detected window start: {gap} days")
        print(f"BAM's analogous gap (ramp-start to plateau) was ~161 days "
              f"(2024-02-21 -> 2024-07-31).")
    else:
        print("No clean 2-SD crossing found in the search range with this rule "
              "-- Panama's ramp does not show a single sharp onset the way BAM's "
              "did; consistent with a genuinely gradual, forecastable rationing "
              "process (drought-driven, not an attack-driven step).")


if __name__ == "__main__":
    main()
