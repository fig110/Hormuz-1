"""E2 estimator — gold real-rate decomposition, full diagnostics (the deciding gate).

Reads the committed, provenance-hashed series (gold from the compendium copy; the
FRED real-rate series persisted by code/scripts/fetch_e2_fred_series.py) — estimation
is DECOUPLED from fetch (CLAUDE.md §7). If a FRED parquet is absent it FAILS LOUD
naming it; it never live-fetches silently and never fabricates.

Pipeline (anti-laziness half (a) — full window, full regression, full attribution):
  LEVEL CHECK  : what DFII10 (10y real yield) actually did over the event window.
  DESCRIPTIVE  : corr(Δlog gold, Δreal) over estimation window and event window.
  REGRESSION   : Δlog(gold) = a + b·Δreal10 + c·Δbe10 over the PRE-EVENT window,
                 OLS with classical AND Newey-West (HAC) SEs, R², n.
  ATTRIBUTION  : event-window gold move decomposed into real-rate / breakeven /
                 residual components using fitted b, c and the cumulative
                 (event-mean − pre-anchor) changes; share explained by real rates.
  ROBUSTNESS   : same with 5y analogues (DFII5/T5YIE) and adding ΔDGS2 as a control.

Honesty bounds (carried into the JSON + the written verdict):
  - This is gold→real-rate ACCOUNTING. It does NOT establish the real-rate move was
    CAUSED by the energy shock; the energy→real-rate link is a separate inference one
    event cannot prove.
  - E2 is an accounting/bounding exercise, not a point-identified decomposition
    (blueprint honesty guardrails).

Run:  python3 code/experiments/E2_estimate.py
Writes: results/E2_real_rate_decomposition.json
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parents[2]  # gold_pivot/
GOLD_PARQUET = HERE / "data" / "raw" / "commodities" / "gold_daily.parquet"
FRED_DIR = HERE / "data" / "raw" / "fred_real_rates"
RESULTS = HERE / "results"

PRE_ANCHOR = pd.Timestamp("2026-02-27")
EVENT_FIRST = pd.Timestamp("2026-03-02")
EVENT_LAST = pd.Timestamp("2026-03-06")
EST_START = pd.Timestamp("2025-09-01")
EST_END = pd.Timestamp("2026-02-26")


def _load_value_series(path: Path, label: str) -> pd.Series:
    if not path.is_file():
        raise SystemExit(
            f"\nDATA UNAVAILABLE — missing committed series: {label}\n  expected: {path}\n"
            f"  Run: FRED_API_KEY=... python3 code/scripts/fetch_e2_fred_series.py\n"
            f"  NO value is substituted.\n"
        )
    df = pd.read_parquet(path)
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")["value"].astype(float).sort_index()


def event_change(s: pd.Series, *, log: bool) -> dict:
    pre = s[s.index <= PRE_ANCHOR]
    ev = s[(s.index >= EVENT_FIRST) & (s.index <= EVENT_LAST)]
    if pre.empty or ev.empty:
        raise SystemExit(f"series does not cover the event window: {s.name}")
    pre_val, ev_val = float(pre.iloc[-1]), float(ev.mean())
    move = float(np.log(ev_val / pre_val)) if log else (ev_val - pre_val)
    return {"pre": pre_val, "event_mean": ev_val, "move": move, "n_event": int(len(ev))}


def ols_with_hac(y: np.ndarray, X: np.ndarray, names: list[str], L: int = 5) -> dict:
    """OLS with classical and Newey-West HAC (Bartlett, lag L) standard errors."""
    n, k = X.shape
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    dof = n - k
    s2 = float(resid @ resid) / dof
    cov_classical = s2 * XtX_inv
    # Newey-West HAC
    S = (X * resid[:, None]).T @ (X * resid[:, None])
    for lag in range(1, L + 1):
        w = 1.0 - lag / (L + 1.0)
        Xr = X * resid[:, None]
        Gamma = Xr[lag:].T @ Xr[:-lag]
        S += w * (Gamma + Gamma.T)
    cov_hac = XtX_inv @ S @ XtX_inv
    se_cl = np.sqrt(np.diag(cov_classical))
    se_hac = np.sqrt(np.diag(cov_hac))
    tss = float(((y - y.mean()) ** 2).sum())
    rss = float(resid @ resid)
    r2 = 1.0 - rss / tss
    r2_adj = 1.0 - (rss / dof) / (tss / (n - 1))
    return {
        "n": int(n), "k": int(k), "dof": int(dof),
        "r2": r2, "r2_adj": r2_adj,
        "coef": {nm: float(b) for nm, b in zip(names, beta)},
        "se_classical": {nm: float(se) for nm, se in zip(names, se_cl)},
        "se_hac_nw": {nm: float(se) for nm, se in zip(names, se_hac)},
        "t_hac": {nm: float(b / se) for nm, b, se in zip(names, beta, se_hac)},
        "_beta": beta,
    }


def build_panel(gold: pd.Series, extra: dict[str, pd.Series]) -> pd.DataFrame:
    cols = {"dlog_gold": np.log(gold).diff()}
    for nm, s in extra.items():
        cols[nm] = s.diff()
    return pd.concat(cols, axis=1, sort=False).dropna()


def attribute(reg: dict, names_x: list[str], ev_moves: dict, ev_gold: float) -> dict:
    """Decompose the event-window gold move using fitted slopes × cumulative changes.
    Intercept handled transparently: reported both excluded and as daily-drift×horizon."""
    coef = reg["coef"]
    comps = {nm: coef[nm] * ev_moves[nm] for nm in names_x}
    predicted_channels = sum(comps.values())
    residual_excl_intercept = ev_gold - predicted_channels
    share = {nm: (comps[nm] / ev_gold if ev_gold != 0 else float("nan")) for nm in names_x}
    return {
        "event_gold_move_dlog": ev_gold,
        "cumulative_regressor_changes": {nm: ev_moves[nm] for nm in names_x},
        "components": comps,
        "predicted_from_channels": predicted_channels,
        "residual_excl_intercept": residual_excl_intercept,
        "share_explained": share,
        "share_real_rate": share.get("d_real10", share.get("d_real5")),
    }


def main() -> int:
    gold = _load_value_series(GOLD_PARQUET, "gold_daily (compendium copy)")
    real10 = _load_value_series(FRED_DIR / "DFII10_daily.parquet", "DFII10")
    be10 = _load_value_series(FRED_DIR / "T10YIE_daily.parquet", "T10YIE")
    real5 = _load_value_series(FRED_DIR / "DFII5_daily.parquet", "DFII5")
    be5 = _load_value_series(FRED_DIR / "T5YIE_daily.parquet", "T5YIE")
    dgs2 = _load_value_series(FRED_DIR / "DGS2_daily.parquet", "DGS2")

    # ---- LEVEL CHECK (the honesty check on the real-rate move itself) ----
    lvl_real10 = event_change(real10, log=False)
    lvl_be10 = event_change(be10, log=False)
    ev_gold = event_change(gold, log=True)
    level_check = {
        "DFII10_real10_pp": lvl_real10,
        "T10YIE_be10_pp": lvl_be10,
        "gold_dlog": ev_gold,
        "real_yield_rose": bool(lvl_real10["move"] > 0),
        "note": ("10y real yield change over event window in percentage points; "
                 "POSITIVE => rose (consistent with the 'gold fell as real rates rose' reading); "
                 "NEGATIVE => the rising-real-rate reading cannot hold regardless of fit."),
    }

    # ---- PRIMARY regression: dlog_gold = a + b*d_real10 + c*d_be10 ----
    panel = build_panel(gold, {"d_real10": real10, "d_be10": be10})
    est = panel[(panel.index >= EST_START) & (panel.index <= EST_END)]
    if len(est) < 30:
        raise SystemExit("need >=30 pre-event daily obs in 2025-09..2026-02")
    Xcols = ["const", "d_real10", "d_be10"]
    X = np.column_stack([np.ones(len(est)), est["d_real10"], est["d_be10"]])
    y = est["dlog_gold"].to_numpy()
    reg = ols_with_hac(y, X, Xcols)

    # descriptive correlations
    desc = {
        "corr_dloggold_dreal10_est": float(est["dlog_gold"].corr(est["d_real10"])),
        "corr_dloggold_dbe10_est": float(est["dlog_gold"].corr(est["d_be10"])),
        "est_window": f"{EST_START.date()}..{EST_END.date()}",
        "n_est_daily_obs": int(len(est)),
    }

    ev_moves = {"d_real10": lvl_real10["move"], "d_be10": lvl_be10["move"]}
    attrib = attribute(reg, ["d_real10", "d_be10"], ev_moves, ev_gold["move"])

    # intercept-as-drift transparency: event mean is ~ horizon trading days past pre-anchor
    horizon_days = 3  # mean event day ~ 3 trading days after the 2026-02-27 anchor
    drift = reg["coef"]["const"] * horizon_days
    attrib["intercept_daily"] = reg["coef"]["const"]
    attrib["intercept_drift_over_horizon"] = drift
    attrib["residual_incl_drift"] = attrib["residual_excl_intercept"] - drift

    # ---- ROBUSTNESS A: 5y analogues ----
    panel5 = build_panel(gold, {"d_real5": real5, "d_be5": be5})
    est5 = panel5[(panel5.index >= EST_START) & (panel5.index <= EST_END)]
    X5 = np.column_stack([np.ones(len(est5)), est5["d_real5"], est5["d_be5"]])
    reg5 = ols_with_hac(est5["dlog_gold"].to_numpy(), X5, ["const", "d_real5", "d_be5"])
    ev_moves5 = {"d_real5": event_change(real5, log=False)["move"],
                 "d_be5": event_change(be5, log=False)["move"]}
    attrib5 = attribute(reg5, ["d_real5", "d_be5"], ev_moves5, ev_gold["move"])

    # ---- ROBUSTNESS B: add ΔDGS2 control to the 10y spec ----
    panelc = build_panel(gold, {"d_real10": real10, "d_be10": be10, "d_dgs2": dgs2})
    estc = panelc[(panelc.index >= EST_START) & (panelc.index <= EST_END)]
    Xc = np.column_stack([np.ones(len(estc)), estc["d_real10"], estc["d_be10"], estc["d_dgs2"]])
    regc = ols_with_hac(estc["dlog_gold"].to_numpy(), Xc, ["const", "d_real10", "d_be10", "d_dgs2"])
    ev_movesc = {"d_real10": lvl_real10["move"], "d_be10": lvl_be10["move"],
                 "d_dgs2": event_change(dgs2, log=False)["move"]}
    attribc = attribute(regc, ["d_real10", "d_be10", "d_dgs2"], ev_movesc, ev_gold["move"])

    # strip numpy arrays before serialising
    for r in (reg, reg5, regc):
        r.pop("_beta", None)

    out = {
        "experiment": "E2 — gold real-rate decomposition (deciding gate)",
        "produced_at": datetime.now(timezone.utc).isoformat(),
        "windows": {
            "pre_anchor": str(PRE_ANCHOR.date()),
            "event_window": f"{EVENT_FIRST.date()}..{EVENT_LAST.date()} (mean)",
            "estimation_window": f"{EST_START.date()}..{EST_END.date()} (pre-event)",
        },
        "inputs_sha_note": "gold=compendium copy; FRED series=data/raw/fred_real_rates/*.parquet (sidecar provenance)",
        "level_check": level_check,
        "descriptive": desc,
        "primary_regression_10y": reg,
        "primary_attribution_10y": attrib,
        "robustness_5y": {"regression": reg5, "attribution": attrib5},
        "robustness_dgs2_control": {"regression": regc, "attribution": attribc},
        "honesty_bounds": [
            "Gold->real-rate ACCOUNTING only; does NOT establish the real-rate move was CAUSED by the energy shock.",
            "energy->real-rate is a separate inference one event cannot prove.",
            "Accounting/bounding exercise, not a point-identified decomposition (blueprint guardrails).",
        ],
        "decision_rule": ("CONFIRM if the real-rate component explains the BULK (>~0.5) of the event-window "
                          "gold move AND the level check shows real yields rose; DISCONFIRM if not; "
                          "PARTIAL if mixed."),
    }

    RESULTS.mkdir(exist_ok=True)
    out_path = RESULTS / "E2_real_rate_decomposition.json"
    out_path.write_text(json.dumps(out, indent=2))

    # console summary
    print(f"LEVEL CHECK: 10y real yield {lvl_real10['move']:+.3f} pp "
          f"({lvl_real10['pre']:.2f}->{lvl_real10['event_mean']:.3f}); "
          f"rose={level_check['real_yield_rose']}")
    print(f"            10y breakeven {lvl_be10['move']:+.3f} pp; gold {ev_gold['move']*100:+.2f}% (event mean)")
    print(f"\nPRIMARY OLS (n={reg['n']}, R2={reg['r2']:.3f}, R2adj={reg['r2_adj']:.3f}):")
    for nm in Xcols:
        print(f"  {nm:10s} b={reg['coef'][nm]:+.5f}  SE_cl={reg['se_classical'][nm]:.5f}  "
              f"SE_HAC={reg['se_hac_nw'][nm]:.5f}  t_HAC={reg['t_hac'][nm]:+.2f}")
    print(f"  corr(dloggold,dreal10)={desc['corr_dloggold_dreal10_est']:+.3f}")
    print(f"\nATTRIBUTION (event gold move {ev_gold['move']:+.4f} dlog):")
    for nm in ["d_real10", "d_be10"]:
        print(f"  {nm:10s} comp={attrib['components'][nm]:+.5f}  share={attrib['share_explained'][nm]:+.3f}")
    print(f"  predicted_from_channels={attrib['predicted_from_channels']:+.5f}  "
          f"residual(excl intercept)={attrib['residual_excl_intercept']:+.5f}")
    print(f"  SHARE explained by REAL RATE = {attrib['share_real_rate']:+.3f}")
    print(f"\nROBUSTNESS 5y: share_real={attrib5['share_real_rate']:+.3f}  (R2={reg5['r2']:.3f})")
    print(f"ROBUSTNESS +DGS2: share_real={attribc['share_real_rate']:+.3f}  (R2={regc['r2']:.3f})")
    print(f"\nwrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
