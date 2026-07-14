"""GATE A — anticipation placebo (PI-approved 2026-07-14).

Question: is there an exposed-vs-unexposed contrast BEFORE the 2026-02-28 closure
that would contaminate the pre-anchor (last close <= 2026-02-27)?

Spec (PI ruling, verbatim intent):
  - Same 8-commodity JKM-free panel as the frozen headline
    (results/frozen/flagship_headline_8panel/): exposed = {brent, wti, diesel,
    ttf_jun26}; unexposed = {henry_hub, cbot_wheat, iron_ore, gold}.
  - Placebo window Delta-log: anchor = last close <= 2026-02-19;
    placebo mean = mean close 2026-02-20 -> 2026-02-27 (mirror of the event
    construction: anchor = last close <= 2026-02-27, event mean 03-02 -> 03-06).
  - Binary contrast beta = mean(exposed) - mean(unexposed); exact randomization
    inference over all C(8,4) = 70 label assignments, two-sided.
  - Additionally: individual daily log-returns for Brent and TTF on 2026-02-25,
    02-26, 02-27, each compared with the commodity's pre-event daily-return SD
    (2026-01-02 -> 2026-02-19) — a single hot headline day contaminates the
    anchor even if the week-average contrast is flat.

Pre-committed decision rule:
  FLAT      -> placebo RI p >= 0.10 AND every Brent/TTF daily return
               2/25-2/27 within 2 SD of its pre-event daily volatility.
  NOT FLAT  -> anything else. HALT and surface to PI (remedy is PI's call).

Reads committed artifacts only; writes results/exploratory/flagship_anticipation_gate/.
Run: python3 code/scripts/gate_anticipation_placebo.py
"""
from __future__ import annotations

import itertools
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "flagship_anticipation_gate"
OUT.mkdir(parents=True, exist_ok=True)

RAW = REPO / "data" / "raw" / "commodities"
PANEL8 = {
    "brent": "brent_daily.parquet",
    "wti": "wti_daily.parquet",
    "diesel": "diesel_daily.parquet",
    "ttf_jun26": "ttf_jun26_daily.parquet",
    "henry_hub": "henry_hub_daily.parquet",
    "cbot_wheat": "cbot_wheat_daily.parquet",
    "iron_ore": "iron_ore_daily.parquet",
    "gold": "gold_daily.parquet",
}
EXPOSED = {"brent", "wti", "diesel", "ttf_jun26"}

PLACEBO_ANCHOR_CUTOFF = pd.Timestamp("2026-02-19")
PLACEBO_FIRST = pd.Timestamp("2026-02-20")
PLACEBO_LAST = pd.Timestamp("2026-02-27")
VOL_START = pd.Timestamp("2026-01-02")
HOT_DAYS = [pd.Timestamp("2026-02-25"), pd.Timestamp("2026-02-26"),
            pd.Timestamp("2026-02-27")]
# frozen event-window binary beta for scale comparison (binary_8panel.csv)
EVENT_BETA = 0.2485


def load(name: str) -> pd.DataFrame:
    df = pd.read_parquet(RAW / PANEL8[name])
    df["d"] = pd.to_datetime(df["date"])
    return df.sort_values("d")


def placebo_dlog(df: pd.DataFrame) -> float:
    pre = df[df["d"] <= PLACEBO_ANCHOR_CUTOFF]
    win = df[(df["d"] >= PLACEBO_FIRST) & (df["d"] <= PLACEBO_LAST)]
    return float(np.log(win["value"].mean() / pre.iloc[-1]["value"]))


def binary_ri(y: np.ndarray, mask: np.ndarray) -> tuple[float, float, int]:
    n, k = len(y), int(mask.sum())
    beta_obs = y[mask].mean() - y[~mask].mean()
    betas = []
    for combo in itertools.combinations(range(n), k):
        m = np.zeros(n, dtype=bool)
        m[list(combo)] = True
        betas.append(y[m].mean() - y[~m].mean())
    betas = np.asarray(betas)
    p = float(np.mean(np.abs(betas) >= abs(beta_obs) - 1e-12))
    return float(beta_obs), p, len(betas)


def main() -> None:
    rows = []
    for c in PANEL8:
        rows.append({"commodity": c, "exposed": int(c in EXPOSED),
                     "dlog_placebo": placebo_dlog(load(c))})
    panel = pd.DataFrame(rows)
    y = panel["dlog_placebo"].values
    mask = panel["exposed"].values.astype(bool)
    beta, p, n_part = binary_ri(y, mask)

    panel.to_csv(OUT / "placebo_panel.csv", index=False)

    # hot-day check: Brent and TTF daily log-returns vs pre-event SD
    hot_rows = []
    for c in ["brent", "ttf_jun26"]:
        df = load(c)
        df["ret"] = np.log(df["value"]).diff()
        pre = df[(df["d"] >= VOL_START) & (df["d"] <= PLACEBO_ANCHOR_CUTOFF)]
        sd = float(pre["ret"].std(ddof=1))
        for day in HOT_DAYS:
            r = df[df["d"] == day]
            ret = float(r["ret"].iloc[0]) if len(r) else np.nan
            hot_rows.append({"commodity": c, "date": day.date().isoformat(),
                             "ret": ret, "pre_event_sd": sd,
                             "z": ret / sd if np.isfinite(ret) else np.nan,
                             "exceeds_2sd": bool(np.isfinite(ret) and abs(ret) > 2 * sd)})
    hot = pd.DataFrame(hot_rows)
    hot.to_csv(OUT / "hot_day_check.csv", index=False)

    any_hot = bool(hot["exceeds_2sd"].any())
    flat = (p >= 0.10) and not any_hot
    verdict = "FLAT" if flat else "NOT FLAT"

    lines = [
        "GATE A — anticipation placebo (8-panel, JKM-free)",
        "=" * 60,
        f"placebo window: {PLACEBO_FIRST.date()} -> {PLACEBO_LAST.date()}"
        f" vs anchor <= {PLACEBO_ANCHOR_CUTOFF.date()}",
        f"binary beta_placebo = {beta:+.4f}   (event-window beta = {EVENT_BETA:+.4f};"
        f" ratio = {beta / EVENT_BETA:+.3f})",
        f"exact RI p (two-sided, {n_part} partitions) = {p:.4f}",
        "",
        "hot-day check (Brent / TTF, 2/25-2/27, vs pre-event daily SD):",
        hot.to_string(index=False),
        "",
        f"any day exceeds 2 SD: {any_hot}",
        f"VERDICT: {verdict}",
    ]
    (OUT / "gate_a_report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
