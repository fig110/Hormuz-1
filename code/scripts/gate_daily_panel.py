"""GATE B — within-window daily panel (PI-approved 2026-07-14; publication contingent).

Question: does exploiting daily variation in X_t inside the event window add
information beyond the binary pre/post contrast, or does the near-step character
of X_t make s_c*X_t collapse to s_c*post?

Spec:
  Daily log-returns r_ct for the 8-commodity JKM-free panel, balanced on the
  intersection of trading dates, window 2026-02-02 -> 2026-03-20.
  Two-way fixed effects (day + commodity) absorbed by iterative demeaning.
  Regressors (s_c = s_consumption; X_t = daily X_PortWatch_tanker; the return-form
  regressor is the DAILY CHANGE of the level regressor, Delta(s_c*X_t) and
  Delta(s_c*post), matching the outcome in first differences):
    Spec 1: r_ct on Delta(s_c * X_t)                     (the proposed panel)
    Spec 2: r_ct on Delta(s_c * post_t)                  (binary-contrast analogue)
    Spec 3: r_ct on BOTH                                 (does X_t survive post?)
  Inference: Webb-6 wild-cluster bootstrap, cluster = commodity (J = 8),
  B = 10,000, seed = 20260501 (code/07_readiness/wild_cluster.py, unchanged).

Pre-committed decision rule:
  COLLAPSE -> in Spec 3 the Delta(s_c*X_t) term has p_wild >= 0.10 once
              Delta(s_c*post) is included; the daily panel adds no information
              beyond the binary contrast. (One robustness sentence; no new claim.)
  PASS     -> Spec 3 Delta(s_c*X_t) p_wild < 0.05 with positive sign.
              HALT and surface to PI; NOT added to the paper without PI ruling.
  BORDERLINE -> anything else; HALT and surface.

Reads committed artifacts only; writes results/exploratory/flagship_dailypanel_gate/.
Run: python3 code/scripts/gate_daily_panel.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "code" / "07_readiness"))
from wild_cluster import wild_cluster_bootstrap  # noqa: E402

OUT = REPO / "results" / "exploratory" / "flagship_dailypanel_gate"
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
SHARES_CSV = (REPO / "papers" / "flagship" / "replication" / "code" /
              "08_cross_commodity" / "outputs" / "table_real_cross_section.csv")
XT_PARQUET = REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet"

WIN_START = pd.Timestamp("2026-02-02")
WIN_END = pd.Timestamp("2026-03-20")
POST_START = pd.Timestamp("2026-02-28")
SEED = 20260501
N_BOOT = 10_000


def two_way_demean(df: pd.DataFrame, cols: list[str],
                   unit: str = "commodity", time: str = "d",
                   tol: float = 1e-12, max_iter: int = 200) -> pd.DataFrame:
    out = df.copy()
    for _ in range(max_iter):
        delta = 0.0
        for by in (unit, time):
            m = out.groupby(by)[cols].transform("mean")
            delta = max(delta, float(m.abs().values.max()))
            out[cols] = out[cols].values - m.values
        if delta < tol:
            break
    return out


def fit(dm: pd.DataFrame, reg_cols: list[str], seed: int) -> dict:
    X = np.column_stack([np.ones(len(dm))] + [dm[c].values for c in reg_cols])
    y = dm["ret"].values.astype(float)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    codes = pd.Categorical(dm["commodity"]).codes
    res = {"n": len(dm), "regs": {}}
    for j, c in enumerate(reg_cols, start=1):
        rng = np.random.default_rng(seed)
        wcb = wild_cluster_bootstrap(X, y, coef, resid, codes, x_col_idx=j,
                                     n_boot=N_BOOT, rng=rng)
        res["regs"][c] = {"beta": float(coef[j]), "se_wild": wcb["se_wild"],
                          "t_wild": wcb["t_wild"], "p_wild": wcb["p_wild"],
                          "ci_lo": wcb["ci_lo_wild"], "ci_hi": wcb["ci_hi_wild"],
                          "G": wcb["G"]}
    res["r2"] = 1.0 - float((resid ** 2).sum()) / max(float(((y - y.mean()) ** 2).sum()), 1e-12)
    return res


def main() -> None:
    shares = pd.read_csv(SHARES_CSV).set_index("commodity")["s_consumption"]
    xt = pd.read_parquet(XT_PARQUET)
    xt["d"] = pd.to_datetime(xt["date"])
    xt = xt.set_index("d")["X_PortWatch_tanker"]

    frames = []
    for c, f in PANEL8.items():
        df = pd.read_parquet(RAW / f)
        df["d"] = pd.to_datetime(df["date"])
        df = df.sort_values("d")
        df["ret"] = np.log(df["value"]).diff()
        df = df[(df["d"] >= WIN_START) & (df["d"] <= WIN_END)][["d", "ret"]].dropna()
        df["commodity"] = c
        frames.append(df)
    long = pd.concat(frames)

    # balanced panel on the intersection of trading dates
    counts = long.groupby("d")["commodity"].nunique()
    common = counts[counts == len(PANEL8)].index
    long = long[long["d"].isin(common)].copy()

    long["s"] = long["commodity"].map(shares).astype(float)
    # level regressors on each date, then daily change matched to the return dates
    dates = sorted(common)
    xt_lvl = {d: float(xt.asof(d)) for d in dates}
    post_lvl = {d: float(d >= POST_START) for d in dates}
    prev = {dates[i]: dates[i - 1] for i in range(1, len(dates))}
    long = long[long["d"].isin(prev)].copy()
    long["d_sx"] = long.apply(
        lambda r: r["s"] * (xt_lvl[r["d"]] - xt_lvl[prev[r["d"]]]), axis=1)
    long["d_spost"] = long.apply(
        lambda r: r["s"] * (post_lvl[r["d"]] - post_lvl[prev[r["d"]]]), axis=1)

    long.to_csv(OUT / "daily_panel.csv", index=False)
    dm = two_way_demean(long, ["ret", "d_sx", "d_spost"])

    s1 = fit(dm, ["d_sx"], SEED)
    s2 = fit(dm, ["d_spost"], SEED)
    s3 = fit(dm, ["d_sx", "d_spost"], SEED)

    # collinearity diagnostic: correlation of the two within-transformed regressors
    corr = float(np.corrcoef(dm["d_sx"], dm["d_spost"])[0, 1])

    p3 = s3["regs"]["d_sx"]["p_wild"]
    b3 = s3["regs"]["d_sx"]["beta"]
    if p3 >= 0.10:
        verdict = "COLLAPSE"
    elif p3 < 0.05 and b3 > 0:
        verdict = "PASS — HALT for PI (not to be added without ruling)"
    else:
        verdict = "BORDERLINE — HALT for PI"

    lines = ["GATE B — within-window daily panel (8-panel, JKM-free)", "=" * 64,
             f"window {WIN_START.date()} -> {WIN_END.date()}; balanced days = "
             f"{len(prev)}; obs = {s1['n']}; clusters J = 8; B = {N_BOOT}; seed = {SEED}",
             f"within-transform corr(D(s*Xt), D(s*post)) = {corr:+.4f}", ""]
    for name, res in [("Spec 1: D(s*Xt) only", s1), ("Spec 2: D(s*post) only", s2),
                      ("Spec 3: both", s3)]:
        lines.append(name + f"   [R2_within = {res['r2']:.4f}]")
        for c, r in res["regs"].items():
            lines.append(f"  {c:8s} beta = {r['beta']:+.4f}  SE_wild = {r['se_wild']:.4f}"
                         f"  t = {r['t_wild']:+.3f}  p_wild = {r['p_wild']:.4f}"
                         f"  95%CI = [{r['ci_lo']:+.4f}, {r['ci_hi']:+.4f}]")
        lines.append("")
    lines.append(f"decision rule input: Spec-3 D(s*Xt) p_wild = {p3:.4f}, beta = {b3:+.4f}")
    lines.append(f"VERDICT: {verdict}")
    (OUT / "gate_b_report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
