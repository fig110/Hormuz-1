"""
Construct the LP-IV instrument X_t (transit-collapse intensity).

Per Amendment 3 §3.5 / Session 4.8 PI brief, X_t = -log(transits_t / baseline)
with four robustness variants, one headline parquet, eight-chokepoint placebo
comparison parquet, lineage sidecar, and diagnostic plots.

Spec details: code/02_impute/transit_intensity/MODEL.md
SEED: 20260501

Run: python3 code/02_impute/transit_intensity/construct_X.py
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "code" / "utils"))
import lineage as _lineage_mod

PARENT_DATA = REPO / ".." / ".." / "Data"
PORTWATCH_CSV = PARENT_DATA / "raw" / "block_a_chokepoint" / "portwatch" / "portwatch_chokepoints_daily.csv"
PARENT_MANIFEST = PARENT_DATA / "manifest.json"

OUT_DIR = REPO / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_HORMUZ = OUT_DIR / "transit_collapse_intensity_daily.parquet"
OUT_OTHER = OUT_DIR / "transit_collapse_intensity_daily_other_chokepoints.parquet"

DIAG_DIR = REPO / "results" / "exploratory" / "transit_intensity"
DIAG_DIR.mkdir(parents=True, exist_ok=True)

# Pinned constants (MODEL.md §2)
HORMUZ_BASELINE_START = pd.Timestamp("2025-12-01")
HORMUZ_BASELINE_END = pd.Timestamp("2026-02-27")
PRE_EVENT_CORR_START = pd.Timestamp("2024-01-01")
PRE_EVENT_CORR_END = pd.Timestamp("2025-12-31")
EVENT_START = pd.Timestamp("2026-02-28")

EIGHT_CHOKEPOINTS = [
    "Strait of Hormuz",
    "Suez Canal",
    "Bab el-Mandeb Strait",
    "Bosporus Strait",
    "Panama Canal",
    "Malacca Strait",
    "Gibraltar Strait",
    "Dover Strait",
]


# ───────────────────────────── helpers ──────────────────────────────


def parent_sha256(parent_id: str) -> str:
    data = json.loads(PARENT_MANIFEST.read_text())
    for d in data.get("datasets", []):
        if (d.get("dataset_id") or d.get("id")) == parent_id:
            return d.get("sha256", "parent_no_sha")
    return "parent_id_not_found"


# GFW aggregation moved to code/02_impute/trapped_vessel_index/construct_TVI.py
# per Amendment 5 (Session 4.9). The polygon-presence and SAR signals do not
# belong in the X_t variant set because they measure different constructs from
# PortWatch's gate-crossings (Session 4.8 surface-and-stop finding).


def compute_X(transits: pd.Series, baseline: float) -> tuple[pd.Series, pd.Series]:
    """Return (X, floor_active) where X = -log(max(transits,1)/baseline)."""
    floored = transits.where(transits > 0, 1)
    X = -np.log(floored / baseline)
    floor_active = (transits == 0)
    return X, floor_active


# ───────────────────────────── main ──────────────────────────────


def build_hormuz_panel() -> pd.DataFrame:
    print("Loading PortWatch chokepoint daily counts …")
    pw = pd.read_csv(PORTWATCH_CSV, parse_dates=["date"])
    hormuz_pw = pw[pw["portname"] == "Strait of Hormuz"].copy()
    hormuz_pw = hormuz_pw[["date", "n_tanker", "n_total", "n_cargo"]].sort_values("date").reset_index(drop=True)
    print(f"  PortWatch Hormuz: {len(hormuz_pw)} rows, {hormuz_pw['date'].min().date()} → {hormuz_pw['date'].max().date()}")

    df = hormuz_pw.copy()
    df["chokepoint"] = "Strait of Hormuz"

    # Baselines from PortWatch pre-event window
    bw = df[(df["date"] >= HORMUZ_BASELINE_START) & (df["date"] <= HORMUZ_BASELINE_END)]
    baselines = {
        "n_tanker": float(bw["n_tanker"].mean()),
        "n_total": float(bw["n_total"].mean()),
    }
    print(f"\nBaselines (Hormuz, {HORMUZ_BASELINE_START.date()}→{HORMUZ_BASELINE_END.date()}):")
    for k, v in baselines.items():
        print(f"  {k:30s}  baseline = {v:.2f}/day")

    # Two X variants per Amendment 5 §5.3 Decision 1.
    df["X_PortWatch_tanker"], df["floor_pw_tanker"] = compute_X(df["n_tanker"], baselines["n_tanker"])
    df["X_PortWatch_total"], df["floor_pw_total"] = compute_X(df["n_total"], baselines["n_total"])

    # Sensitivity correlation (sanity): tanker vs total internal consistency
    pre = df[(df["date"] >= PRE_EVENT_CORR_START) & (df["date"] <= PRE_EVENT_CORR_END)]
    corr_pre = float(pre[["X_PortWatch_tanker", "X_PortWatch_total"]].corr().iloc[0, 1])
    print(f"\nInternal consistency (X_PortWatch_tanker vs X_PortWatch_total), pre-event 2024+2025: {corr_pre:.3f}")
    return df, baselines, corr_pre


def build_other_chokepoint_panel() -> pd.DataFrame:
    """Same X^(PortWatch_tanker) construction for the 8 headline chokepoints."""
    pw = pd.read_csv(PORTWATCH_CSV, parse_dates=["date"])
    rows = []
    for cp in EIGHT_CHOKEPOINTS:
        sub = pw[pw["portname"] == cp].sort_values("date").copy()
        if sub.empty:
            print(f"  WARN: {cp} not in PortWatch data")
            continue
        # Generic 2024 baseline for non-Hormuz chokepoints (full-year mean)
        if cp == "Strait of Hormuz":
            bw = sub[(sub["date"] >= HORMUZ_BASELINE_START) & (sub["date"] <= HORMUZ_BASELINE_END)]
        else:
            bw = sub[(sub["date"] >= pd.Timestamp("2024-01-01")) & (sub["date"] <= pd.Timestamp("2024-12-31"))]
        baseline_tanker = float(bw["n_tanker"].mean()) if len(bw) > 0 else float("nan")
        sub["X_PortWatch_tanker"], sub["floor_pw_tanker"] = compute_X(sub["n_tanker"], baseline_tanker)
        sub["chokepoint"] = cp
        sub["baseline_n_tanker"] = baseline_tanker
        rows.append(sub[["chokepoint", "date", "n_tanker", "n_total",
                          "X_PortWatch_tanker", "floor_pw_tanker", "baseline_n_tanker"]])
    return pd.concat(rows, ignore_index=True)


def write_diagnostics(hormuz_df: pd.DataFrame, baselines: dict,
                      corr_pre: float, other_df: pd.DataFrame) -> None:
    print("\nWriting diagnostics …")
    # 1. 2-variant overlay (per Amendment 5 — only the 2 PortWatch variants now)
    diag_subset = hormuz_df[(hormuz_df["date"] >= pd.Timestamp("2025-10-01"))
                             & (hormuz_df["date"] <= pd.Timestamp("2026-04-30"))][
        ["date", "X_PortWatch_tanker", "X_PortWatch_total"]
    ]
    diag_subset.to_csv(DIAG_DIR / "hormuz_2_variants.csv", index=False)

    # 2. Headline n_tanker raw counts annotated
    head = hormuz_df[(hormuz_df["date"] >= pd.Timestamp("2025-12-01"))
                       & (hormuz_df["date"] <= pd.Timestamp("2026-04-30"))][
        ["date", "n_tanker", "n_total"]
    ]
    head.to_csv(DIAG_DIR / "hormuz_n_tanker_event_annotated.csv", index=False)

    # 3. Pairwise correlation table
    pre = hormuz_df[(hormuz_df["date"] >= PRE_EVENT_CORR_START)
                      & (hormuz_df["date"] <= PRE_EVENT_CORR_END)]
    evt = hormuz_df[(hormuz_df["date"] >= EVENT_START)]
    cols_X = ["X_PortWatch_tanker", "X_PortWatch_total"]
    pre_corr = pre[cols_X].corr().round(3)
    evt_corr = evt[cols_X].corr().round(3)
    with open(DIAG_DIR / "pairwise_corr_table.csv", "w") as f:
        f.write("# Pre-event window 2024-01-01 → 2025-12-31\n")
        pre_corr.to_csv(f)
        f.write("\n# Event window 2026-02-28 →\n")
        evt_corr.to_csv(f)
        f.write(f"\n# raw transit-count corr PortWatch n_tanker vs GFW AIS, pre-event: {corr_pre:.4f}\n")

    # 4. Eight-chokepoint X overlay 2026-Q1
    ev_other = other_df[(other_df["date"] >= pd.Timestamp("2026-01-01"))
                          & (other_df["date"] <= pd.Timestamp("2026-04-30"))][
        ["chokepoint", "date", "X_PortWatch_tanker", "n_tanker", "baseline_n_tanker"]
    ]
    ev_other.to_csv(DIAG_DIR / "eight_chokepoints_X_tanker.csv", index=False)

    print(f"  wrote {len(list(DIAG_DIR.glob('*.csv')))} diagnostic files in {DIAG_DIR.relative_to(REPO)}")


def main():
    hormuz_df, baselines, corr_pre = build_hormuz_panel()

    print("\nBuilding OOS / placebo chokepoint panel …")
    other_df = build_other_chokepoint_panel()
    print(f"  {len(other_df)} rows × {other_df['chokepoint'].nunique()} chokepoints")

    # Write outputs
    hormuz_df.to_parquet(OUT_HORMUZ, index=False)
    print(f"\nWrote {OUT_HORMUZ.relative_to(REPO)}: {len(hormuz_df)} rows")
    other_df.to_parquet(OUT_OTHER, index=False)
    print(f"Wrote {OUT_OTHER.relative_to(REPO)}: {len(other_df)} rows")

    # Diagnostics
    write_diagnostics(hormuz_df, baselines, corr_pre, other_df)

    # Lineage sidecar — PortWatch only per Amendment 5 §5.3 Decision 1
    inputs = [
        {"source": "parent_dataset_id:imf_portwatch_chokepoints_daily",
         "sha256": parent_sha256("imf_portwatch_chokepoints_daily"),
         "role": "PortWatch n_tanker, n_total, n_cargo daily counts (sole input)"},
    ]
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_HORMUZ,
        artifact_id="transit_collapse_intensity_daily",
        inputs=inputs,
        produced_by="code/02_impute/transit_intensity/construct_X.py",
        pap_version="exploratory",
        seed=20260501,
    )
    _lineage_mod.write_lineage_header(
        artifact_path=OUT_OTHER,
        artifact_id="transit_collapse_intensity_daily_other_chokepoints",
        inputs=inputs,
        produced_by="code/02_impute/transit_intensity/construct_X.py",
        pap_version="exploratory",
        seed=20260501,
    )
    _lineage_mod.update_consumed_by("imf_portwatch_chokepoints_daily",
                                    "transit_collapse_intensity_daily", scope="parent")
    _lineage_mod.update_consumed_by("imf_portwatch_chokepoints_daily",
                                    "transit_collapse_intensity_daily_other_chokepoints", scope="parent")

    # Summary
    print("\n=== SUMMARY ===")
    print(f"Pre-event 2025-Q4 mean (Hormuz):")
    pre_q4 = hormuz_df[(hormuz_df["date"] >= pd.Timestamp("2025-10-01"))
                          & (hormuz_df["date"] <= pd.Timestamp("2025-12-31"))]
    for col in ["n_tanker", "n_total"]:
        print(f"  {col:25s}  {pre_q4[col].mean():.2f}/day")
    print(f"\nMarch 2026 mean (Hormuz):")
    mar = hormuz_df[(hormuz_df["date"] >= pd.Timestamp("2026-03-01"))
                       & (hormuz_df["date"] <= pd.Timestamp("2026-03-31"))]
    for col in ["n_tanker", "n_total"]:
        print(f"  {col:25s}  {mar[col].mean():.2f}/day")
    print(f"\nApril 2026 mean (Hormuz):")
    apr = hormuz_df[(hormuz_df["date"] >= pd.Timestamp("2026-04-01"))
                       & (hormuz_df["date"] <= pd.Timestamp("2026-04-30"))]
    for col in ["n_tanker", "n_total"]:
        print(f"  {col:25s}  {apr[col].mean():.2f}/day")
    print(f"\nPortWatch tanker vs total internal consistency (pre-event): {corr_pre:.3f}")


if __name__ == "__main__":
    main()
