"""
GATE 1 — the haven-flip test (apply the pre-committed decision rule to the
estimated net-directional connectedness; produce the verdict).

Reads the committed gate1_net_directional.csv (written by gate1_estimate.R) and,
for GOLD (GOLD_GCF) and JPY (DEXJPUS), characterises net-directional connectedness
(NET = TO minus FROM; >0 transmitter, <0 receiver/haven-like) in each stress
window, then asks whether the HORMUZ window shows a flip toward transmitter that
is DISTINCT from the other episodes.

Pre-committed, transparent rule (no post-hoc tuning):
  For each asset a in {gold, JPY} and episode e, compute
     mean_NET(a,e)              over the episode window, and
     delta(a,e) = mean_NET(a,e) - mean_NET_pre(a,e)   (pre = 60 trading days before)
  flip(a,e) = (delta(a,e) > 0)  [moved toward transmitter] .
  HORMUZ-SPECIFIC if, for BOTH assets, delta(a,Hormuz) is positive AND strictly
  larger than delta(a, e) for every other episode e (Hormuz stands out, not just moves).
  Verdict:
    CONFIRM     — both assets flip at Hormuz AND Hormuz is the standout for both.
    DISCONFIRM  — gold/JPY at Hormuz behave like the other crises (no standout flip;
                  e.g. they flip the same or more in Ukraine/Israel-Hamas/COVID).
    BORDERLINE  — partial (one asset stands out, the other not; or flip present but
                  not the clear standout).
The verdict is computed from the numbers and written with the full per-episode table.

NO data is fabricated. If the net-directional CSV is absent (estimation not run),
STOP LOUD — do not synthesise. This is ONE event: the table compares one dated
episode against others; it is associational, never an identified causal effect.

Usage: python3 gate1_gate_test.py [net_directional_csv]
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

CONN = Path(__file__).resolve().parents[2]
DEFAULT = CONN / "results" / "gate1_net_directional.csv"
GOLD, JPY = "GOLD_GCF", "DEXJPUS"
PRE_DAYS = 60

# episode windows (datable stress episodes for the comparison)
EPISODES = {
    "COVID_2020":       ("2020-02-20", "2020-03-31"),
    "RUSSIA_UKRAINE_2022": ("2022-02-24", "2022-03-15"),
    "ISRAEL_HAMAS_2023":   ("2023-10-07", "2023-10-31"),
    "RED_SEA_2023_24":     ("2023-12-15", "2024-02-29"),
    "HORMUZ_2026":         ("2026-02-28", "2026-03-13"),
}


def stop_loud(msg: str):
    raise SystemExit(f"\n{'='*70}\n{msg}\n{'='*70}\n")


def episode_stats(net: pd.DataFrame, col: str) -> pd.DataFrame:
    rows = []
    s = net[col]
    for ep, (a, b) in EPISODES.items():
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        win = s[(s.index >= a) & (s.index <= b)]
        pre = s[s.index < a].tail(PRE_DAYS)
        mean_ep = float(win.mean()) if len(win) else float("nan")
        mean_pre = float(pre.mean()) if len(pre) else float("nan")
        rows.append({"episode": ep, "n_window": int(len(win)),
                     "mean_NET": mean_ep, "mean_NET_pre60": mean_pre,
                     "delta_vs_pre": mean_ep - mean_pre})
    return pd.DataFrame(rows).set_index("episode")


def verdict(g: pd.DataFrame, j: pd.DataFrame) -> tuple[str, str]:
    others = [e for e in EPISODES if e != "HORMUZ_2026"]
    def standout(tbl):
        dH = tbl.loc["HORMUZ_2026", "delta_vs_pre"]
        do = tbl.loc[others, "delta_vs_pre"]
        return (dH > 0) and bool((dH > do).all())  # positive AND larger than every other
    g_so, j_so = standout(g), standout(j)
    g_flip = g.loc["HORMUZ_2026", "delta_vs_pre"] > 0
    j_flip = j.loc["HORMUZ_2026", "delta_vs_pre"] > 0
    if g_so and j_so:
        v = "CONFIRM"
        why = "Both gold and JPY flip toward transmitter at Hormuz AND Hormuz is the standout vs all other episodes."
    elif (not g_flip) and (not j_flip):
        v = "DISCONFIRM"
        why = "Neither gold nor JPY flips toward transmitter at Hormuz beyond its pre-window level — no Hormuz-specific haven break."
    elif g_so or j_so:
        v = "BORDERLINE"
        why = f"Only one asset stands out at Hormuz (gold standout={g_so}, JPY standout={j_so}); not a clean joint haven-flip."
    else:
        v = "DISCONFIRM"
        why = "Gold/JPY at Hormuz move like the other crises (flip present but not distinct from Ukraine/Israel-Hamas/COVID/Red Sea)."
    return v, why


def main(argv):
    path = Path(argv[0]) if argv else DEFAULT
    if not path.is_file():
        stop_loud(f"MISSING INPUT — net-directional series not found: {path}\n"
                  f"Run gate1_fetch.py then gate1_estimate.R first. NO data synthesised.")
    net = pd.read_csv(path, parse_dates=["date"]).set_index("date")
    for c in (GOLD, JPY):
        if c not in net.columns:
            stop_loud(f"node {c} missing from {path.name}; columns={list(net.columns)}")
    g, j = episode_stats(net, GOLD), episode_stats(net, JPY)
    v, why = verdict(g, j)

    out = CONN / "results" / "GATE1_VERDICT.md"
    lines = ["# GATE 1 — haven-flip verdict\n",
             f"**VERDICT: {v}**\n\n{why}\n",
             "_One dated event compared against other episodes — associational, not an identified causal effect._\n",
             "\n## Gold (GOLD_GCF) net-directional connectedness by episode\n",
             g.round(3).to_markdown(),
             "\n## JPY (DEXJPUS) net-directional connectedness by episode\n",
             j.round(3).to_markdown(),
             f"\n(NET = TO − FROM; >0 transmitter, <0 receiver/haven-like. pre = {PRE_DAYS} trading days before each window.)\n"]
    out.write_text("\n".join(lines))
    print("\n".join(lines))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
