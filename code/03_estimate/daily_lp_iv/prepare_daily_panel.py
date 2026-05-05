"""
Prepare the daily LP-IV panel: assemble X_t + 6 daily outcomes into a
single date-indexed panel.

Inputs:
  parent  master_block_a_daily.parquet                   →  brent_fred, ovx, vix
  this    data/processed/transit_collapse_intensity_daily.parquet  →  X_PortWatch_tanker, X_PortWatch_total
  this    data/raw/A/move_index.csv                      →  MOVE Close
  this    data/raw/B/stoxx600_daily.csv                  →  STOXX 600 Close
  this    data/raw/A/eurusd_daily.csv                    →  EUR/USD OBS_VALUE

Output:
  data/processed/daily_lp_iv_panel.parquet
    columns: date_utc, X_PortWatch_tanker, X_PortWatch_total, brent_fred,
             ovx, vix, move_close, stoxx600_close, eurusd

Per Session 4.11 Stage 2 brief: data-assembly only (no estimation in
this script). Lineage sidecar lists all 4 inputs.

Run: python3 code/03_estimate/daily_lp_iv/prepare_daily_panel.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

INPUTS = {
    "parent_daily": PARENT_DATA / "processed" / "master_block_a_daily.parquet",
    "this_x": REPO / "data" / "processed" / "transit_collapse_intensity_daily.parquet",
    "this_move": REPO / "data" / "raw" / "A" / "move_index.csv",
    "this_stoxx": REPO / "data" / "raw" / "B" / "stoxx600_daily.csv",
    "this_eurusd": REPO / "data" / "raw" / "A" / "eurusd_daily.csv",
}

OUT = REPO / "data" / "processed" / "daily_lp_iv_panel.parquet"
EVENT_DATE = pd.Timestamp("2026-02-28")
PRE_EVENT_START = pd.Timestamp("2024-01-01")


def parent_sha256(parent_id: str) -> str:
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256", "parent_no_sha")
    return "parent_id_not_found"


def this_sha256(dataset_id: str) -> str:
    import yaml
    mfp = REPO / "data" / "raw" / "manifest.yaml"
    data = yaml.safe_load(mfp.read_text()) or {"files": []}
    for e in data.get("files", []):
        if e.get("dataset_id") == dataset_id:
            return e["sha256"]
    return "unknown"


def load_parent_daily() -> pd.DataFrame:
    df = pd.read_parquet(INPUTS["parent_daily"])
    df["date_utc"] = pd.to_datetime(df["date_utc"])
    return df[["date_utc", "brent_fred", "ovx", "vix"]].rename(
        columns={"brent_fred": "brent_fred", "ovx": "ovx", "vix": "vix"}
    )


def load_x_t() -> pd.DataFrame:
    df = pd.read_parquet(INPUTS["this_x"])
    df["date"] = pd.to_datetime(df["date"])
    return df[["date", "X_PortWatch_tanker", "X_PortWatch_total",
                "n_tanker", "n_total"]].rename(columns={"date": "date_utc"})


def load_move() -> pd.DataFrame:
    """MOVE CSV is yfinance-format with multi-row header."""
    raw = pd.read_csv(INPUTS["this_move"], skiprows=[1, 2], parse_dates=[0])
    raw = raw.rename(columns={raw.columns[0]: "date_utc",
                              "Close": "move_close"})
    return raw[["date_utc", "move_close"]].sort_values("date_utc")


def load_stoxx600() -> pd.DataFrame:
    raw = pd.read_csv(INPUTS["this_stoxx"], skiprows=[1, 2], parse_dates=[0])
    raw = raw.rename(columns={raw.columns[0]: "date_utc",
                              "Close": "stoxx600_close"})
    return raw[["date_utc", "stoxx600_close"]].sort_values("date_utc")


def load_eurusd() -> pd.DataFrame:
    df = pd.read_csv(INPUTS["this_eurusd"], parse_dates=["TIME_PERIOD"])
    return df[["TIME_PERIOD", "OBS_VALUE"]].rename(
        columns={"TIME_PERIOD": "date_utc", "OBS_VALUE": "eurusd"}
    )


def main():
    print("Loading inputs …")
    pdaily = load_parent_daily()
    print(f"  parent daily: {len(pdaily)} rows, {pdaily['date_utc'].min().date()} → {pdaily['date_utc'].max().date()}")
    x = load_x_t()
    print(f"  X_t (this-repo): {len(x)} rows, {x['date_utc'].min().date()} → {x['date_utc'].max().date()}")
    move = load_move()
    print(f"  MOVE: {len(move)} rows, {move['date_utc'].min().date()} → {move['date_utc'].max().date()}")
    stoxx = load_stoxx600()
    print(f"  STOXX 600: {len(stoxx)} rows, {stoxx['date_utc'].min().date()} → {stoxx['date_utc'].max().date()}")
    eur = load_eurusd()
    print(f"  EUR/USD: {len(eur)} rows, {eur['date_utc'].min().date()} → {eur['date_utc'].max().date()}")

    # Outer-join on date; restrict to PRE_EVENT_START → latest
    panel = (
        pdaily
        .merge(x, on="date_utc", how="outer")
        .merge(move, on="date_utc", how="outer")
        .merge(stoxx, on="date_utc", how="outer")
        .merge(eur, on="date_utc", how="outer")
        .sort_values("date_utc")
        .reset_index(drop=True)
    )
    panel = panel[panel["date_utc"] >= PRE_EVENT_START].copy()
    panel["is_post_event"] = panel["date_utc"] >= EVENT_DATE

    panel.to_parquet(OUT, index=False)
    print(f"\nWrote {OUT.relative_to(REPO)}: {len(panel)} rows × {len(panel.columns)} cols")

    # Diagnostics
    pre = panel[~panel["is_post_event"]]
    post = panel[panel["is_post_event"]]
    print(f"\n=== DIAGNOSTICS ===")
    print(f"Pre-event rows  ({PRE_EVENT_START.date()} → 2026-02-27): {len(pre)}")
    print(f"Post-event rows (2026-02-28 → latest):                    {len(post)}")
    print(f"Total panel rows:                                         {len(panel)}")
    print()
    print(f"Per-column post-event non-null fraction:")
    out_cols = ["X_PortWatch_tanker", "X_PortWatch_total", "brent_fred",
                "ovx", "vix", "move_close", "stoxx600_close", "eurusd"]
    for c in out_cols:
        nn = post[c].notna().sum()
        pct = nn / len(post) * 100 if len(post) else 0
        print(f"  {c:25s}  {nn:3d}/{len(post)} ({pct:.1f}%)")

    # X_t distribution check
    x_pre = pre["X_PortWatch_tanker"].dropna()
    x_event_window = post[post["date_utc"] <= pd.Timestamp("2026-04-30")]["X_PortWatch_tanker"].dropna()
    print()
    print(f"=== X_t DISTRIBUTION CHECK (Amendment 6 X̄ = 3.27) ===")
    print(f"Pre-event mean X_t: {x_pre.mean():.4f} (expected ≈ 0)")
    print(f"Pre-event std  X_t: {x_pre.std():.4f}")
    print(f"Event-window mean X_t: {x_event_window.mean():.4f} (expected ≈ 3.27)")
    print(f"Event-window max X_t:  {x_event_window.max():.4f}")
    print(f"Event-window min X_t:  {x_event_window.min():.4f}")

    # Drop-warning for any outcome with >5% missing in post-event
    print()
    print("=== OUTCOMES TO POSSIBLY DROP FROM HEADLINE LP-IV ===")
    drop_warnings = []
    for c in out_cols:
        if c.startswith("X_") or c.startswith("n_"):
            continue
        nn = post[c].notna().sum()
        if nn < len(post) * 0.95:
            drop_warnings.append(f"  {c}: post-event {nn}/{len(post)} = {nn/len(post)*100:.1f}% (< 95% threshold)")
    if drop_warnings:
        for w in drop_warnings:
            print(w)
    else:
        print("  None — all outcomes have ≥95% post-event coverage.")

    # Lineage
    inputs = [
        {"source": "this_repo_dataset_id:transit_collapse_intensity_daily",
         "sha256": "see_lineage_sidecar_at_data_processed",
         "role": "X_t LP-IV instrument (PortWatch_tanker headline + PortWatch_total sensitivity)"},
        {"source": "parent_dataset_id:fred_brent_dcoilbrenteu",
         "sha256": parent_sha256("fred_brent_dcoilbrenteu"),
         "role": "daily Brent crude USD/bbl (FRED)"},
        {"source": "parent_dataset_id:fred_ovx",
         "sha256": parent_sha256("fred_ovx"),
         "role": "CBOE Oil Volatility daily index"},
        {"source": "parent_dataset_id:fred_vix",
         "sha256": parent_sha256("fred_vix"),
         "role": "CBOE VIX daily index"},
        {"source": "this_repo_dataset_id:move_index",
         "sha256": this_sha256("move_index"),
         "role": "ICE BofA MOVE Treasury Volatility (yfinance ^MOVE)"},
        {"source": "this_repo_dataset_id:stoxx600_daily",
         "sha256": this_sha256("stoxx600_daily"),
         "role": "STOXX 600 broad equity (yfinance ^STOXX)"},
        {"source": "this_repo_dataset_id:eurostat_eurusd_daily",
         "sha256": this_sha256("eurostat_eurusd_daily"),
         "role": "ECB EUR/USD reference rate daily"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT,
        artifact_id="daily_lp_iv_panel",
        inputs=inputs,
        produced_by="code/03_estimate/daily_lp_iv/prepare_daily_panel.py",
        pap_version="exploratory",
        seed=20260501,
    )
    _lineage_mod.update_consumed_by("fred_brent_dcoilbrenteu", "daily_lp_iv_panel", scope="parent")
    _lineage_mod.update_consumed_by("fred_ovx", "daily_lp_iv_panel", scope="parent")
    _lineage_mod.update_consumed_by("fred_vix", "daily_lp_iv_panel", scope="parent")
    for ds in ("move_index", "stoxx600_daily", "eurostat_eurusd_daily"):
        _lineage_mod.update_consumed_by(ds, "daily_lp_iv_panel", scope="this_repo")


if __name__ == "__main__":
    main()
