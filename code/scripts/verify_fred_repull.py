"""Digit-exact FRED re-pull verification for the flagship paper.

Verification ONLY. Fetches the exact FRED series the flagship uses, applies the
paper's event-window logic (pre-anchor = last close <= 2026-02-27; event mean =
mean close 2026-03-02..03-06), and compares digit-exact against the committed
values baked into the replication package. Reports MATCH / MISMATCH per series.
Changes no committed number. A mismatch is a SURFACED finding, not a patch.

The FRED API key is read from the environment (FRED_API_KEY) and never written
to disk or printed. Run:
    FRED_API_KEY=<key> python3 code/scripts/verify_fred_repull.py

Only FRED-sourced series are in scope. TTF/JKM/wheat/iron/gold are Yahoo-sourced
and r=4.30%/y is a literature constant (model.py) -- both out of scope here.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from datetime import date

PRE_CUTOFF = date(2026, 2, 27)
EVENT_FIRST = date(2026, 3, 2)
EVENT_LAST = date(2026, 3, 6)

# series_id -> (label, committed_pre_anchor, committed_event_mean, committed_dlog)
FRED_SERIES = {
    # commodity panel (native FRED daily levels)
    "DCOILBRENTEU": ("Brent (brent_daily)", 71.32, 85.282, 0.17878661930519577),
    "DCOILWTICO": ("WTI (wti_daily)", 66.96, 78.368, 0.15732025458853746),
    "DDFUELNYH": ("Diesel NYH (diesel_daily)", 2.686, 3.3609999999999998, 0.22418545064192266),
    "DHHNGSP": ("Henry Hub (henry_hub_daily)", 2.99, 2.992, 0.0006686727096356619),
    # FX placebo (native FRED quoting; compare the RAW pre / event-mean levels)
    "DEXCAUS": ("CAD/USD (fx_cad_usd_fred)", 1.3632, 1.3664, None),
    "DEXUSEU": ("USD/EUR (fx_usd_eur_fred)", 1.1822, 1.16246, None),
    "DEXJPUS": ("JPY/USD (fx_jpy_usd_fred)", 156.05, 157.464, None),
}


def fetch(series_id: str, key: str) -> list[tuple[date, float]]:
    """Fetch daily observations over the analysis window via the keyed JSON API."""
    url = (
        "https://api.stlouisfed.org/fred/series/observations"
        f"?series_id={series_id}&api_key={key}&file_type=json"
        "&observation_start=2026-02-15&observation_end=2026-03-10"
    )
    last = ""
    for attempt in range(1, 7):
        proc = subprocess.run(
            ["curl", "-s", "--max-time", "40", url],
            capture_output=True, text=True,
        )
        try:
            payload = json.loads(proc.stdout)
        except Exception as e:  # noqa: BLE001
            last = f"unparseable ({e})"
            time.sleep(5)
            continue
        if "observations" not in payload:
            last = payload.get("error_message", "no observations")
            time.sleep(5)
            continue
        out = []
        for o in payload["observations"]:
            v = o["value"]
            if v in (".", ""):
                continue
            y, m, d = (int(x) for x in o["date"].split("-"))
            out.append((date(y, m, d), float(v)))
        out.sort()
        return out
    raise RuntimeError(f"{series_id}: fetch failed; last={last}")


def window_stats(obs: list[tuple[date, float]]) -> dict:
    pre = [(d, v) for d, v in obs if d <= PRE_CUTOFF]
    ev = [(d, v) for d, v in obs if EVENT_FIRST <= d <= EVENT_LAST]
    pre_date, pre_val = pre[-1]
    ev_mean = sum(v for _, v in ev) / len(ev)
    return {
        "pre_date": pre_date, "pre_val": pre_val,
        "event_rows": ev, "event_mean": ev_mean, "n_event": len(ev),
    }


def approx(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def main() -> int:
    key = os.environ.get("FRED_API_KEY", "")
    if len(key) != 32 or not key.isalnum() or not key.islower():
        print("FATAL: FRED_API_KEY missing/malformed in env (need 32-char lowercase alnum).")
        return 2

    print(f"Digit-exact FRED re-pull verification  |  keyed API  |  window "
          f"pre<= {PRE_CUTOFF}, event {EVENT_FIRST}..{EVENT_LAST}\n")
    header = f"{'series':13} {'pre_anchor (fresh vs committed)':38} {'event_mean (fresh vs committed)':40} verdict"
    print(header)
    print("-" * len(header))

    all_match = True
    mismatches = []
    for sid, (label, c_pre, c_evt, c_dlog) in FRED_SERIES.items():
        try:
            obs = fetch(sid, key)
            st = window_stats(obs)
        except Exception as e:  # noqa: BLE001
            print(f"{sid:13} FETCH ERROR: {e}")
            all_match = False
            mismatches.append((sid, label, "fetch failed", str(e)))
            continue

        f_pre, f_evt = st["pre_val"], st["event_mean"]
        pre_ok = approx(f_pre, c_pre, 1e-9)
        # committed event means were stored rounded (float32 for some yfinance,
        # but FRED are float64); require agreement to 1e-6 on the mean of 5 obs.
        evt_ok = approx(round(f_evt, 6), round(c_evt, 6), 1e-6)
        dlog_ok = True
        f_dlog = math.log(f_evt / f_pre)
        if c_dlog is not None:
            dlog_ok = approx(round(f_dlog, 9), round(c_dlog, 9), 1e-6)
        ok = pre_ok and evt_ok and dlog_ok
        all_match &= ok
        verdict = "MATCH" if ok else "MISMATCH"
        print(f"{sid:13} {f_pre:>12.5f} vs {c_pre:<12.5f} {'OK' if pre_ok else 'XX':4}"
              f" {f_evt:>13.6f} vs {c_evt:<13.6f} {'OK' if evt_ok else 'XX':4} {verdict}")
        print(f"{'':13}   pre_date={st['pre_date']}  n_event={st['n_event']}  "
              f"event_rows={[(d.isoformat(), v) for d, v in st['event_rows']]}")
        print(f"{'':13}   dlog fresh={f_dlog:.12f}"
              + (f"  committed={c_dlog:.12f}  {'OK' if dlog_ok else 'XX'}" if c_dlog is not None else "  (dlog not stored for FX raw)"))
        if not ok:
            mismatches.append((sid, label,
                               f"committed pre={c_pre} evt={c_evt}",
                               f"fresh pre={f_pre} evt={f_evt}"))

    print("\n" + "=" * 60)
    if all_match:
        print("VERDICT: ALL MATCH -- FRED numbers digit-verified at source.")
    else:
        print(f"VERDICT: {len(mismatches)} MISMATCH(es) -- SURFACE for PI ruling:")
        for sid, label, c, f in mismatches:
            print(f"  - {sid} {label}: {c}  |  {f}")
    print("=" * 60)
    return 0 if all_match else 1


if __name__ == "__main__":
    sys.exit(main())
