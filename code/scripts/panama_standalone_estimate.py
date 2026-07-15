"""Panama standalone exact-RI contrast (PI-authorized, 2026-07-15).

Load-bearing object per PI ruling: "Panama's real value is not its contribution
to a weak Fisher p ... frame Panama that way: a standalone replication of the
method, reported on its own terms (its own exact-RI contrast), with the Fisher
pooling as a secondary, caveated addendum."

Specification (pre-registered here, before running):
  Panel: n=8, per Amendment A3.2 (docs/followon/pap_amendments.md).
    Exposed  (predicted +): henry_hub, propane, corn, soybean
    Unexposed (predicted ~0): brent, ttf, gold, iron_ore
  Event window: 2023-12-07 -> 2024-03-05 (rule-derived, min-90d-rolling n_total;
    verified onset-adjacent per A3.0, gap=-10 days -- NOT a delayed plateau).
  Pre-anchor: last close on or before 2023-12-06.
  dlog = log( mean(close, window) / pre-anchor close ).
  Primary inference: exact randomization inference on the binary exposed/
    unexposed contrast, two-sided, over all C(8,4)=70 label assignments
    (flagship convention, ties tolerance 1e-12).
  Corroborating inference: restricted-null wild-cluster bootstrap (Webb 6-point,
    J=8 clusters, B=10,000, seed=20260501), reusing code/07_readiness/
    wild_cluster.py unchanged (flagship convention; WCU not reported, per the
    flagship's own small-G pathology finding).
  Leave-one-out sensitivity on corn and soybean (ROLL-UNVERIFIED legs), per PI
    instruction mirroring the flagship's JKM LOO treatment: does dropping either
    flip the sign or move beta by >20%?

Outputs (results/exploratory/followon_scoping/):
  panama_standalone_panel.csv
  panama_standalone_binary_ri.csv
  panama_standalone_wcr.txt
  panama_standalone_loo.csv

Run: python3 code/scripts/panama_standalone_estimate.py
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from wild_cluster import wild_cluster_bootstrap  # noqa: E402

RAW = REPO / "data" / "raw" / "commodities"
OUT = REPO / "results" / "exploratory" / "followon_scoping"

WINDOW_START = pd.Timestamp("2023-12-07")
WINDOW_END = pd.Timestamp("2024-03-05")
PRE_ANCHOR = pd.Timestamp("2023-12-06")
SEED = 20260501
N_BOOT = 10_000

EXPOSED = {"henry_hub": ("parquet", "henry_hub_daily.parquet"),
           "propane": ("fred", "DPROPANEMBTX"),
           "corn": ("yfinance", "ZC=F"),
           "soybean": ("yfinance", "ZS=F")}
UNEXPOSED = {"brent": ("parquet", "brent_daily.parquet"),
             "ttf": ("parquet", "ttf_daily.parquet"),
             "gold": ("parquet", "gold_daily.parquet"),
             "iron_ore": ("parquet", "iron_ore_daily.parquet")}
FLAGGED_LOO = {"corn", "soybean"}


def load_series(kind: str, ref: str) -> pd.DataFrame:
    if kind == "parquet":
        df = pd.read_parquet(RAW / ref)
        df["d"] = pd.to_datetime(df["date"])
        return df[["d", "value"]].sort_values("d")
    if kind == "fred":
        import io
        import urllib.request
        r = urllib.request.urlopen(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={ref}", timeout=30)
        df = pd.read_csv(io.BytesIO(r.read()))
        df.columns = ["date", "value"]
        df = df[df["value"] != "."]
        df["value"] = df["value"].astype(float)
        df["d"] = pd.to_datetime(df["date"])
        return df[["d", "value"]].sort_values("d")
    if kind == "yfinance":
        d = yf.download(ref, interval="1d", start="2023-10-01", end="2024-04-01",
                        auto_adjust=False, progress=False, threads=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        out = d[["Close"]].reset_index()
        out.columns = ["d", "value"]
        out["d"] = pd.to_datetime(out["d"])
        return out.sort_values("d")
    raise ValueError(kind)


def event_dlog(df: pd.DataFrame) -> float:
    pre = df[df["d"] <= PRE_ANCHOR]
    win = df[(df["d"] >= WINDOW_START) & (df["d"] <= WINDOW_END)]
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
    for name, (kind, ref) in {**EXPOSED, **UNEXPOSED}.items():
        df = load_series(kind, ref)
        rows.append({"commodity": name, "exposed": int(name in EXPOSED),
                     "dlog": event_dlog(df)})
    panel = pd.DataFrame(rows)
    panel.to_csv(OUT / "panama_standalone_panel.csv", index=False)
    print(panel.to_string(index=False))

    y = panel["dlog"].values
    mask = panel["exposed"].values.astype(bool)
    beta, p, n_part = binary_ri(y, mask)
    ri_row = pd.DataFrame([{"beta": beta, "p_two_sided": p, "n_partitions": n_part,
                            "floor_p": 2 / n_part}])
    ri_row.to_csv(OUT / "panama_standalone_binary_ri.csv", index=False)
    print(f"\nbinary contrast beta = {beta:+.4f}, exact RI p = {p:.4f} "
          f"(floor = {2/n_part:.4f}, {n_part} partitions)")

    X = np.column_stack([np.ones(len(panel)), mask.astype(float)])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    clusters = np.arange(len(panel))
    rng = np.random.default_rng(SEED)
    wcb = wild_cluster_bootstrap(X, y, coef, resid, clusters, x_col_idx=1,
                                 n_boot=N_BOOT, rng=rng)
    wcr_lines = [
        "Panama standalone -- restricted-null wild-cluster bootstrap (corroborating)",
        f"beta = {coef[1]:+.4f}, SE_wild = {wcb['se_wild']:.4f}, "
        f"t_wild = {wcb['t_wild']:+.3f}, p_wild = {wcb['p_wild']:.4f}",
        f"95% CI = [{wcb['ci_lo_wild']:+.4f}, {wcb['ci_hi_wild']:+.4f}]",
        f"J = {wcb['G']}, B = {wcb['n_boot']}, seed = {SEED}",
    ]
    (OUT / "panama_standalone_wcr.txt").write_text("\n".join(wcr_lines) + "\n")
    print("\n".join(wcr_lines))

    loo_rows = []
    for drop in FLAGGED_LOO:
        sub = panel[panel["commodity"] != drop]
        y2 = sub["dlog"].values
        m2 = sub["exposed"].values.astype(bool)
        b2 = y2[m2].mean() - y2[~m2].mean()
        delta_pct = 100 * (b2 - beta) / abs(beta)
        loo_rows.append({"dropped": drop, "beta_loo": b2, "delta_pct": delta_pct,
                         "sign_flip": bool(np.sign(b2) != np.sign(beta))})
    loo = pd.DataFrame(loo_rows)
    loo.to_csv(OUT / "panama_standalone_loo.csv", index=False)
    print("\nLOO sensitivity (ROLL-UNVERIFIED legs):")
    print(loo.to_string(index=False))


if __name__ == "__main__":
    main()
