"""
Assemble the self-contained flagship replication package at
papers/flagship/replication/, by COPYING (never moving/editing) the producing
code, data inputs, and committed outputs for every manuscript exhibit.

The package MIRRORS the repo subtree (code/<partition>/…, data/…) so the scripts'
`REPO = Path(__file__).resolve().parents[N]` resolves to the package root and they
run in place. Every copy is verified sha256(copy)==sha256(source); a MANIFEST.tsv
records dest/source/kind/sha256. Originals are never touched.

Run: python3 code/scripts/build_flagship_replication.py
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / "papers" / "flagship" / "replication"

# code (scripts + their import deps), mirrored under the package
CODE = [
    "code/utils/lineage.py",
    "code/02_impute/transit_intensity/construct_X.py",
    "code/02_impute/transit_intensity/MODEL.md",
    "code/05_figures/fig_event_chronology.py",
    "code/07_readiness/wild_cluster.py",
    "code/scripts/audit_wild_cluster.py",
    "code/08_cross_commodity/estimate_real.py",
    "code/08_cross_commodity/estimate_phase4_term_structure.py",
    "code/08_cross_commodity/exposure_shares_real.py",
    "code/09_structural/model.py",
    "code/09_structural/model_part2.py",
    "code/09_structural/inputs/calibration_inputs.csv",
    "code/10_fx/compute_fx_placebo.py",
    "code/10_fx/acquire_fx.py",
    "code/10_fx/plot_fx_placebo.py",
]
# data inputs (mirrored)
DATA = [
    "data/processed/transit_collapse_intensity_daily.parquet",
    *[f"data/raw/commodities/{c}_daily.parquet" for c in
      ["brent", "wti", "diesel", "henry_hub", "ttf_jun26", "jkm", "cbot_wheat", "iron_ore", "gold"]],
    *[f"data/raw/fx/{c}.parquet" for c in
      ["fx_jpy_usd_fred", "fx_usd_eur_fred", "fx_cad_usd_fred",
       "fx_usd_gbp_fred", "fx_chf_usd_fred", "fx_usd_aud_fred"]],
    "data/raw/brent_term_structure_daily.parquet",
    "data/raw/wti_term_structure_daily.parquet",
    "data/raw/ttf_term_structure_daily.parquet",
]
# committed outputs (mirrored back into code/<partition>/outputs/) — the paper's numbers/figures
OUTPUTS = [
    *[f"code/08_cross_commodity/outputs/{f}" for f in [
        "table_real_cross_section.csv", "table_real_definition_sensitivity.csv",
        "regression_real_s_consumption.txt", "regression_real_s_seaborne.txt",
        "regression_real_s_central.txt", "gas_placebo_real.csv",
        "audit_wild_cluster_real.csv", "audit_wild_cluster_null_sim.csv",
        "table_real_flagged_swing.csv", "table_phase4_term_structure_event_study.csv",
        "table_phase4_term_structure_dose_response.csv", "exposure_shares_real.csv",
        "fig_real_doseresponse_s_consumption.pdf", "fig_real_gas_placebo.pdf",
        "fig_phase4_term_structure.pdf"]],
    *[f"code/09_structural/outputs/{f}" for f in [
        "calibration_parameters.csv", "calibration_parameters_part2.csv",
        "structural_objects.csv", "decomposition_per_commodity.csv",
        "scatter_overlay.csv", "spread_fit.csv",
        "fig_structural_scatter_overlay.pdf", "fig_part2_decomposition.pdf",
        "fig_part2_sensitivity.pdf"]],
    *[f"code/10_fx/outputs/{f}" for f in [
        "fx_placebo_event_window.csv", "fx_placebo_summary.txt", "fig_fx_placebo.pdf"]],
    "papers/flagship/latex/figures/fig_event_chronology.pdf",
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    man = ["dest\tsource\tkind\tsha256"]
    problems, n = [], 0
    for kind, group in (("code", CODE), ("data", DATA), ("output", OUTPUTS)):
        for rel in group:
            src = REPO / rel
            # fig_event_chronology lives under papers/…/figures; re-home it in the package
            dest_rel = ("figures/fig_event_chronology.pdf"
                        if rel.endswith("fig_event_chronology.pdf") else rel)
            dest = PKG / dest_rel
            if not src.is_file():
                problems.append((rel, "SOURCE MISSING"))
                continue
            h = sha(src)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            if sha(dest) != h:
                problems.append((dest_rel, "HASH MISMATCH"))
                continue
            n += 1
            man.append(f"{dest_rel}\t{rel}\t{kind}\t{h}")
    (PKG).mkdir(parents=True, exist_ok=True)
    (PKG / "MANIFEST.tsv").write_text("\n".join(man) + "\n")
    print(f"copied {n}/{len(CODE)+len(DATA)+len(OUTPUTS)} files, all hash-verified")
    if problems:
        print("\n*** SURFACE-AND-STOP ***")
        for d, why in problems:
            print(f"  {d}: {why}")
        return 1
    print(f"MANIFEST -> {PKG/'MANIFEST.tsv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
