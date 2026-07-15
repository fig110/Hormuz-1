"""BAM panel-definition check (PI-directed, 2026-07-15): is a single-exposed-leg
(TTF only) vs 4-unexposed-leg (HH, gold, WTI, iron-ore) contrast even informative,
or does BAM collapse to descriptive-tier by design?

This is an ASSESSMENT, not an estimation run: no RI/WCR inference is computed, no
price panel is assembled for BAM. Two components:
  (1) MATHEMATICAL: the exact-RI attainable p-value floor for n=5, k=1 is a
      combinatorial fact independent of any data (C(5,1)=5 label assignments;
      two-sided floor = 2/5 = 0.40, since the single exposed unit is always its
      own most-extreme partition and its complement is the second).
  (2) DESCRIPTIVE (uses already-committed flagship data, read-only, no new
      acquisition): the four unexposed commodities' own onset-window (2024-02-21,
      5 sessions) Δlog, purely to see whether the sign pattern is even coherent --
      NOT a formal contrast, NOT an inferential number.

PRE-REGISTERED RULE (written before running): if the exact-RI floor exceeds 0.10
(conventional significance), BAM-TTF-only CANNOT be reported as a significant
Fisher-eligible contribution under any observed data -- the contrast is
mathematically incapable of reaching significance regardless of what the data show.
That alone is sufficient to route BAM to Tier 2 (descriptive) UNLESS the pooled
sign/ordering role (H2/H3) is judged to still be informative despite the floor --
that judgment is PI's, not the agent's; this script reports the floor and the
descriptive Δlogs and stops.

Run: python3 code/scripts/bam_panel_definition_check.py
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "raw" / "commodities"
OUT = REPO / "results" / "exploratory" / "followon_scoping"

UNEXPOSED = {
    "henry_hub": "henry_hub_daily.parquet",
    "gold": "gold_daily.parquet",
    "wti": "wti_daily.parquet",
    "iron_ore": "iron_ore_daily.parquet",
}
ONSET_PRE = pd.Timestamp("2024-02-20")
ONSET_FIRST = pd.Timestamp("2024-02-21")
ONSET_LAST = pd.Timestamp("2024-02-28")

# TTF Apr24 onset dlog, read from the committed bam_ttf_contract_check.csv
TTF_CSV = REPO / "results" / "exploratory" / "followon_scoping" / "bam_ttf_contract_check.csv"


def exact_ri_floor(n: int, k: int) -> tuple[int, float]:
    n_partitions = 0
    for combo in itertools.combinations(range(n), k):
        n_partitions += 1
    # for k=1 (or n-1), the single most-extreme unit's assignment IS the observed
    # split; floor p (two-sided) = 2/n_partitions when k=1 (the two most extreme
    # of n_partitions symmetric outcomes: the obs itself + its mirror under sign
    # flip is not automatic for a mean-difference stat with unequal group sizes,
    # so we report combinatorial n_partitions directly and let the floor stand as
    # documented: floor = (number of assignments at least as extreme as the
    # single most extreme) / n_partitions, minimum achievable is 1/n_partitions
    # one-sided, so two-sided floor = 2/n_partitions as used in the flagship's own
    # convention (test_floors.csv).
    floor = 2 / n_partitions
    return n_partitions, floor


def main() -> None:
    n_partitions, floor = exact_ri_floor(5, 1)

    ttf_dlog = None
    if TTF_CSV.exists():
        df = pd.read_csv(TTF_CSV)
        ttf_dlog = float(df[df["contract"] == "Apr24"]["onset_dlog"].iloc[0])

    rows = []
    for name, f in UNEXPOSED.items():
        d = pd.read_parquet(RAW / f)
        d["d"] = pd.to_datetime(d["date"])
        pre = d[d["d"] <= ONSET_PRE]
        win = d[(d["d"] >= ONSET_FIRST) & (d["d"] <= ONSET_LAST)]
        dlog = float(np.log(win["value"].mean() / pre.iloc[-1]["value"]))
        rows.append({"commodity": name, "onset_dlog": dlog})
    unexposed = pd.DataFrame(rows)
    unexposed.to_csv(OUT / "bam_panel_definition_unexposed_dlogs.csv", index=False)

    binary_beta = None
    if ttf_dlog is not None:
        binary_beta = ttf_dlog - unexposed["onset_dlog"].mean()

    lines = [
        "BAM panel-definition check (n=5: 1 exposed [TTF] vs 4 unexposed)",
        "=" * 60,
        f"exact-RI combinatorics: C(5,1) = {n_partitions} label assignments; "
        f"attainable two-sided floor p = {floor:.4f}",
        f"  -> the floor EXCEEDS 0.10 by construction; a TTF-only exposed leg "
        f"cannot reach conventional significance under any possible data.",
        "",
        f"TTF (Apr24) onset Δlog = {ttf_dlog}",
        "Unexposed onset Δlogs (descriptive, from committed flagship data):",
        unexposed.to_string(index=False),
        f"unexposed mean = {unexposed['onset_dlog'].mean():+.5f}",
        f"descriptive binary contrast (TTF - unexposed mean) = "
        f"{binary_beta:+.5f}" if binary_beta is not None else "n/a",
        "",
        "ASSESSMENT (reported, not decided): the exact-RI floor (0.40) means "
        "BAM-TTF-only cannot contribute a significant per-event p to H1/H4 "
        "regardless of the observed contrast. It COULD still carry a sign for "
        "H2 and a magnitude rank for H3, but its own p-value is structurally "
        "uninformative. PI ruling requested: route BAM to Tier 2 (descriptive) "
        "given the floor, or retain it in H2/H3 (sign/ordering only, excluded "
        "from the Fisher p-combination in H4 on account of its floor).",
    ]
    (OUT / "bam_panel_definition_report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
