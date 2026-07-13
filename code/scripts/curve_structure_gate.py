"""FLAGSHIP CURVE-STRUCTURE GATE — prompt physical scarcity vs deferred expectations.

Runs on COMMITTED futures-curve contracts only (Brent M1/M3/M6, WTI M1/M3, TTF
M3/M4). Tests whether the futures curve reveals a clean prompt-vs-deferred
structure at the 28 Feb 2026 closure and a partial reversal at the 11 Mar IEA
release. Computes, per benchmark:
  - daily front-minus-deferred spread (positive = backwardation);
  - measured (not calibrated) annualized convenience yield via the paper's Eq (3),
    using the front contract as the spot proxy;
  - front-level vs deferred-level move (did deferred stay anchored?);
  - SD magnitudes of the closure spike and release reversal vs the pre-event normal.

HONESTY BOUND (baked in): this is the PAPER futures curve's prompt-vs-deferred
structure (front vs deferred contracts). It is NOT a physical-vs-paper arbitrage
wedge (Dated Brent / EFP / OSP), which we cannot source. Never dress it as one.

Fail-loud: TTF has NO front (M1) contract in the committed data, so its
prompt-vs-deferred test is DEGENERATE (M3/M4 adjacent deferred pair only); this is
reported, not substituted. No proprietary data fetched; nothing fabricated.

Run: python3 code/scripts/curve_structure_gate.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "papers" / "flagship" / "replication" / "data" / "raw"
OUT = REPO / "results" / "exploratory" / "flagship_curve_gate"
OUT.mkdir(parents=True, exist_ok=True)

# event chronology
PRE_ANCHOR = pd.Timestamp("2026-02-27")
CLOSURE = pd.Timestamp("2026-02-28")
EVENT_LO, EVENT_HI = pd.Timestamp("2026-03-02"), pd.Timestamp("2026-03-13")
RELEASE = pd.Timestamp("2026-03-11")
NORMAL_LO, NORMAL_HI = pd.Timestamp("2025-12-01"), pd.Timestamp("2026-02-20")

# AK Eq (3) literature anchors (same as the paper's §5): annualized carry
R = 0.043            # risk-free, /yr
CBAR = 0.06          # physical storage, 0.5%/month -> /yr
CARRY = R + CBAR     # (r + cbar), /yr


def conv_yield_annual(front, deferred, h_years):
    """Measured annualized convenience yield: psi = (r+cbar) + (logS - logF)/h,
    with S = front (spot proxy), F = deferred, from logF-logS = (r+cbar)h - psi_h."""
    return CARRY + (np.log(front) - np.log(deferred)) / h_years


def stats_block(df, dcol, spread, front, deferred, h_years, label):
    d = pd.to_datetime(df[dcol])
    s = pd.Series(spread.values, index=d).sort_index()
    f = pd.Series(front.values, index=d).sort_index()
    g = pd.Series(deferred.values, index=d).sort_index()
    cy = pd.Series(conv_yield_annual(front.values, deferred.values, h_years), index=d).sort_index()

    normal = s[(s.index >= NORMAL_LO) & (s.index <= NORMAL_HI)]
    n_mean, n_sd = float(normal.mean()), float(normal.std(ddof=1))
    dnorm = normal.diff().dropna()
    dsd = float(dnorm.std(ddof=1))

    pre_s = float(s[s.index <= PRE_ANCHOR].iloc[-1])
    ev = s[(s.index >= EVENT_LO) & (s.index <= EVENT_HI)]
    peak_date = ev.idxmax()
    peak_s = float(ev.max())
    rel_s = float(s[s.index <= RELEASE].iloc[-1]) if (s.index <= RELEASE).any() else np.nan
    # nearest actual release-day value
    rel_row = s[s.index == RELEASE]
    rel_s = float(rel_row.iloc[0]) if len(rel_row) else rel_s

    pre_f, pre_g = float(f[f.index <= PRE_ANCHOR].iloc[-1]), float(g[g.index <= PRE_ANCHOR].iloc[-1])
    peak_f, peak_g = float(f[f.index == peak_date].iloc[0]), float(g[g.index == peak_date].iloc[0])
    cy_pre = float(cy[cy.index <= PRE_ANCHOR].iloc[-1])
    cy_peak = float(cy[cy.index == peak_date].iloc[0])
    cy_rel = float(cy[cy.index == RELEASE].iloc[0]) if len(cy[cy.index == RELEASE]) else np.nan

    front_pct = 100 * (peak_f / pre_f - 1)
    def_pct = 100 * (peak_g / pre_g - 1)
    spike_sd_level = (peak_s - n_mean) / n_sd if n_sd else np.nan
    spike_sd_move = (peak_s - pre_s) / dsd if dsd else np.nan
    reversal = peak_s - rel_s
    reversal_sd = reversal / dsd if dsd else np.nan

    return {
        "benchmark": label,
        "normal_spread_mean": n_mean, "normal_spread_sd": n_sd, "normal_daily_change_sd": dsd,
        "pre_spread": pre_s, "peak_date": peak_date.date().isoformat(), "peak_spread": peak_s,
        "release_spread": rel_s,
        "front_pct_pre_to_peak": front_pct, "deferred_pct_pre_to_peak": def_pct,
        "deferred_anchored_ratio": (def_pct / front_pct) if front_pct else np.nan,
        "spike_widening": peak_s - pre_s,
        "spike_SD_vs_normal_level": spike_sd_level,
        "spike_SD_vs_daily_change": spike_sd_move,
        "release_reversal": reversal, "release_reversal_SD": reversal_sd,
        "conv_yield_pp_pre": 100 * cy_pre, "conv_yield_pp_peak": 100 * cy_peak,
        "conv_yield_pp_release": 100 * cy_rel,
    }


def daily_series(df, dcol, spread, front, deferred, h_years, label):
    """Committed daily object: date, front-minus-deferred spread, measured
    annualized convenience yield. Plotting READS this; it does not recompute."""
    d = pd.to_datetime(df[dcol])
    out = pd.DataFrame({
        "date": d.values,
        "benchmark": label,
        "spread_front_minus_deferred": spread.values,
        "conv_yield_annual_pp": 100 * conv_yield_annual(front.values, deferred.values, h_years),
    })
    return out.sort_values("date")


def main():
    rows = []
    daily = []
    # ---- Brent: M1 spot-proxy, M3 and M6 deferred ----
    b = pd.read_parquet(RAW / "brent_term_structure_daily.parquet")
    # front-minus-deferred = -(deferred - front)
    rows.append(stats_block(b, "date", -b["m3_minus_m1"], b["brent_m1_close"], b["brent_m3_close"],
                            2/12, "Brent M1-M3"))
    rows.append(stats_block(b, "date", -b["m6_minus_m1"], b["brent_m1_close"], b["brent_m6_close"],
                            5/12, "Brent M1-M6"))
    daily.append(daily_series(b, "date", -b["m3_minus_m1"], b["brent_m1_close"], b["brent_m3_close"], 2/12, "Brent M1-M3"))
    daily.append(daily_series(b, "date", -b["m6_minus_m1"], b["brent_m1_close"], b["brent_m6_close"], 5/12, "Brent M1-M6"))
    # ---- WTI: M1 spot-proxy, M3 deferred (front-minus-deferred already positive) ----
    w = pd.read_parquet(RAW / "wti_term_structure_daily.parquet")
    rows.append(stats_block(w, "date", w["m1_minus_m3"], w["wti_m1_close"], w["wti_m3_close"],
                            2/12, "WTI M1-M3"))
    daily.append(daily_series(w, "date", w["m1_minus_m3"], w["wti_m1_close"], w["wti_m3_close"], 2/12, "WTI M1-M3"))
    # ---- TTF: NO front contract -- M3/M4 adjacent deferred pair (DEGENERATE test) ----
    t = pd.read_parquet(RAW / "ttf_term_structure_daily.parquet")
    # front-minus-deferred for the M3/M4 pair is m3_minus_m4 (M3 is the nearer leg),
    # matching the committed phase-4 study's convention. NOTE: still degenerate --
    # M3 is not a prompt month, so this is not a true prompt-vs-deferred test.
    rows.append(stats_block(t, "date", t["m3_minus_m4"], t["ttf_m3_close"], t["ttf_m4_close"],
                            1/12, "TTF M3-M4 (no front; degenerate)"))

    res = pd.DataFrame(rows)
    res.to_csv(OUT / "curve_gate_series.csv", index=False)
    pd.concat(daily, ignore_index=True).to_csv(OUT / "curve_gate_daily.csv", index=False)

    L = ["FLAGSHIP CURVE-STRUCTURE GATE — prompt scarcity vs deferred expectations",
         "=" * 74,
         "Committed contracts only. Spread = front-minus-deferred (positive = backwardation).",
         f"Carry (r+cbar) = {CARRY:.3f}/yr; convenience yield MEASURED via Eq (3), annualized.",
         f"Normal window {NORMAL_LO.date()}..{NORMAL_HI.date()}; pre-anchor {PRE_ANCHOR.date()}; "
         f"release {RELEASE.date()}.", ""]
    for r in rows:
        L.append(f"--- {r['benchmark']} ---")
        L.append(f"  (a) FRONT spike pre->peak ({r['peak_date']}): {r['front_pct_pre_to_peak']:+.1f}%   "
                 f"DEFERRED move: {r['deferred_pct_pre_to_peak']:+.1f}%  "
                 f"(deferred/front ratio = {r['deferred_anchored_ratio']:.2f})")
        L.append(f"  (b) spread pre={r['pre_spread']:+.3f} -> peak={r['peak_spread']:+.3f}  "
                 f"(widening {r['spike_widening']:+.3f}); normal mean={r['normal_spread_mean']:+.3f}, "
                 f"sd={r['normal_spread_sd']:.3f}")
        L.append(f"  (c) release reversal peak->release: {r['release_reversal']:+.3f}  "
                 f"(release spread={r['release_spread']:+.3f})")
        L.append(f"  (d) SD magnitudes: spike {r['spike_SD_vs_normal_level']:+.1f} SD vs normal level, "
                 f"{r['spike_SD_vs_daily_change']:+.1f} SD vs daily-change; reversal "
                 f"{r['release_reversal_SD']:+.1f} SD (daily-change units)")
        L.append(f"  conv. yield (annualized pp): pre={r['conv_yield_pp_pre']:+.1f}  "
                 f"peak={r['conv_yield_pp_peak']:+.1f}  release={r['conv_yield_pp_release']:+.1f}")
        L.append("")

    text = "\n".join(L)
    (OUT / "curve_gate_report.txt").write_text(text + "\n")
    print(text)
    print("wrote", OUT / "curve_gate_series.csv")


if __name__ == "__main__":
    main()
