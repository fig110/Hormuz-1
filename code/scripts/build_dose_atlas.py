"""Four-event dose atlas — consolidated exhibit (PI-authorized, 2026-07-15).

Assembles the already-measured dose-commensurability figures
(dose_commensurability_metrics.csv, commit 590890a) with each event's final
tier and inferential result (this session) into one committed reference
table. No new measurement; a consolidation only, read-only against prior
committed artifacts.

Run: python3 code/scripts/build_dose_atlas.py
"""
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "results" / "exploratory" / "followon_scoping"

dose = pd.read_csv(OUT / "dose_commensurability_metrics.csv")

TIER_INFO = {
    "hormuz_2026": {
        "shock_type": "supply cut",
        "anticipated": "no (Gate A placebo FLAT, flagship commit d0fc2a5)",
        "tier": "1 (inferential, primary)",
        "exposed_set": "energy complex (Brent/WTI/diesel/TTF)",
        "n_panel": 8,
        "result": "beta=+0.2485, exact RI p=0.0286 (floor, 2/70)",
    },
    "suez_2021": {
        "shock_type": "blockage (total, brief)",
        "anticipated": "no",
        "tier": "2 (descriptive)",
        "exposed_set": "crude/products (diesel/gasoil leg only, weekly)",
        "n_panel": None,
        "result": "no Fisher-eligible leg (TTF unresolvable for 2021; diesel/gasoil descriptive-only per weekly-instrument rule)",
    },
    "bam_2024": {
        "shock_type": "rerouting (transit-time/cost)",
        "anticipated": "yes (gradual diversion, priced incrementally)",
        "tier": "2 (descriptive)",
        "exposed_set": "TTF only (gasoil descriptive-only)",
        "n_panel": 5,
        "result": "exact-RI floor 2/5=0.40 by construction -- collapses to triviality",
    },
    "panama_drought": {
        "shock_type": "capacity rationing (partial, sustained)",
        "anticipated": "yes (drought-driven, forecastable)",
        "tier": "1 (inferential, standalone -- NULL result)",
        "exposed_set": "ag/energy (henry_hub/propane/corn/soybean)",
        "n_panel": 8,
        "result": "beta=+0.0346 (correct sign), exact RI p=0.7714, WCR p=0.7443 -- NOT SIGNIFICANT",
    },
}

rows = []
for _, r in dose.iterrows():
    info = TIER_INFO[r["event"]]
    rows.append({
        "event": r["event"], "chokepoint": r["chokepoint"],
        "window": f"{r['start']} -> {r['end']}", "shock_type": info["shock_type"],
        "anticipated": info["anticipated"], "tier": info["tier"],
        "n_tanker_pct_loss": r["n_tanker_pct_loss"], "n_tanker_z_mean": r["n_tanker_z_mean"],
        "n_total_pct_loss": r["n_total_pct_loss"], "n_total_z_mean": r["n_total_z_mean"],
        "exposed_set": info["exposed_set"], "n_panel": info["n_panel"],
        "inferential_result": info["result"],
    })
atlas = pd.DataFrame(rows)
atlas.to_csv(OUT / "dose_atlas_final.csv", index=False)
with pd.option_context("display.width", 250, "display.max_colwidth", 60):
    print(atlas.to_string(index=False))
