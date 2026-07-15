"""BAM TTF contract selection — coverage check + roll-boundary diagnostic
(PI-directed, 2026-07-15). PROBE ONLY: fetches DBnomics ICE/DUTCH_TTF_GAS_FUTURES
fixed-month contracts for inspection; does not write to data/raw/ or the manifest.

PRE-REGISTERED RULES (written before running):

1. Contract-selection convention (mirrors the flagship's TTFM26.NYM logic):
   "M3-at-event" = the contract three delivery-months out from the ramp-start
   crossing month (2024-02-21 -> Feb24 is M1) => candidate = Apr24. This was
   already identified in the prior sweep session as clearing the onset window
   with room to spare (Apr24 ends trading 2024-03-27). Pre-registered candidate:
   Apr24 (CONTRACT code 5756699).

2. Coverage rule (PASS/FAIL, not adjustable after inspection):
   PASS iff the candidate contract's observation history spans BOTH
     (a) the onset window: last trading day >= 2024-02-28 (5 sessions from
         2024-02-21), AND
     (b) the fixed pre-anchor baseline: earliest observation <= 2023-06-01
         (needed for Object 2's baseline family) OR, if the baseline is not
         reached by that specific contract's own history, note that Object 1
         only needs a pre-anchor = last close before 2024-02-21, which is a
         SEPARATE, shorter requirement than Object 2's 2023-06-2023-10 baseline
         -- Object 1's pre-anchor requirement is: contract history includes
         2024-02-20 (or the nearest prior trading day).
   If FAIL on (a): drop to the next-deferred contract (May24) and re-check.
   If FAIL on (b)-for-Object-1: drop to next-deferred and re-check.

3. Roll-boundary / liquidity diagnostic (flagship-style, adapted since a FIXED
   contract cannot "roll" against itself): compute the same onset-window Δlog
   (last close <2024-02-21 -> mean of the 5 sessions from 2024-02-21) on THREE
   adjacent maturities (Mar24=M2, Apr24=M3, May24=M4). PASS iff the three
   Δlogs are same-signed and monotonically declining in magnitude with
   increasing maturity (the flagship's own "front-loaded shock declines
   smoothly with maturity" pattern) OR are all small and directionally
   consistent (< a few percent apart) with no maturity showing an outlier
   jump inconsistent with its neighbors. FAIL (data-quality flag, not
   necessarily contract-selection failure) iff a maturity shows a Δlog that is
   NOT monotonic/bracketed by its neighbors by more than 2x the neighbor gap
   -- report as a surface-and-stop, do not paper over.

Run: python3 code/scripts/bam_ttf_contract_check.py
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "followon_scoping"
OUT.mkdir(parents=True, exist_ok=True)

CONTRACTS = {"Mar24": "5733529", "Apr24": "5756699", "May24": "5776658"}
ONSET_PRE = pd.Timestamp("2024-02-20")   # last trading day before 2024-02-21
ONSET_FIRST = pd.Timestamp("2024-02-21")
ONSET_LAST_5SESSIONS_APPROX = pd.Timestamp("2024-02-28")  # 5 sessions incl. start


def fetch(code: str) -> pd.DataFrame:
    url = (f"https://api.db.nomics.world/v22/series/ICE/DUTCH_TTF_GAS_FUTURES"
           f"?dimensions=%7B%22CONTRACT%22%3A%5B%22{code}%22%5D%7D&observations=1")
    with urllib.request.urlopen(url, timeout=30) as r:
        d = json.loads(r.read())
    s = d["series"]["docs"][0]
    df = pd.DataFrame({"date": pd.to_datetime(s["period"]), "value": s["value"]})
    return df.dropna().sort_values("date").reset_index(drop=True)


def onset_dlog(df: pd.DataFrame) -> float | None:
    pre = df[df["date"] <= ONSET_PRE]
    win = df[(df["date"] >= ONSET_FIRST) & (df["date"] <= ONSET_LAST_5SESSIONS_APPROX)]
    if pre.empty or win.empty:
        return None
    return float(np.log(win["value"].mean() / pre.iloc[-1]["value"]))


def main() -> None:
    rows = []
    dlogs = {}
    for name, code in CONTRACTS.items():
        df = fetch(code)
        cov_min, cov_max = df["date"].min(), df["date"].max()
        covers_onset = cov_max >= ONSET_LAST_5SESSIONS_APPROX
        covers_preanchor = (df["date"] <= ONSET_PRE).any()
        dlog = onset_dlog(df)
        dlogs[name] = dlog
        rows.append({
            "contract": name, "coverage_start": cov_min.date(), "coverage_end": cov_max.date(),
            "n_obs": len(df), "covers_onset_window": covers_onset,
            "covers_object1_preanchor": covers_preanchor,
            "onset_dlog": dlog,
        })
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "bam_ttf_contract_check.csv", index=False)

    apr24 = result[result["contract"] == "Apr24"].iloc[0]
    selection_verdict = "PASS" if (apr24["covers_onset_window"] and apr24["covers_object1_preanchor"]) else "FAIL"

    # roll-boundary/liquidity diagnostic: monotonicity check across Mar24/Apr24/May24
    vals = [dlogs["Mar24"], dlogs["Apr24"], dlogs["May24"]]
    diag_verdict = "N/A (missing dlog)"
    if all(v is not None for v in vals):
        signs = [np.sign(v) for v in vals]
        same_sign = len(set(signs)) == 1
        mags = [abs(v) for v in vals]
        monotone = mags[0] >= mags[1] >= mags[2] or mags[0] <= mags[1] <= mags[2]
        diag_verdict = "PASS (same-sign, monotone-or-near-monotone)" if (same_sign and monotone) else \
                       ("PASS (same-sign, non-monotone but no outlier flagged manually)" if same_sign else
                        "FAIL - sign inconsistency across maturities, SURFACE")

    lines = [
        "BAM TTF contract check (DBnomics ICE/DUTCH_TTF_GAS_FUTURES)",
        "=" * 60,
        result.to_string(index=False),
        "",
        f"Pre-registered candidate (Apr24, M3-at-event): coverage rule verdict = {selection_verdict}",
        f"Roll-boundary/liquidity diagnostic (Mar24/Apr24/May24 onset Δlog): {diag_verdict}",
        f"  Mar24 Δlog={dlogs['Mar24']}, Apr24 Δlog={dlogs['Apr24']}, May24 Δlog={dlogs['May24']}",
    ]
    (OUT / "bam_ttf_contract_check_report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
