"""
Assemble gold_pivot/ as a self-contained, provenance-verified compendium.

One concern: COPY each reused input/code/result from its committed source in the
main repo into gold_pivot/, byte-for-byte, and verify the copy is SHA-256
identical to the source. Originals are never edited, moved, or deleted; this
script only writes new files under gold_pivot/. For each copied DATA file it
writes a `<file>.provenance.md` sidecar (origin path, source SHA-256, role); for
each copied CODE file it writes a `<file>.provenance.md` sidecar (we do NOT add a
header to the code itself, so the copy stays byte-identical to the frozen source
and the hash check holds). It emits gold_pivot/data/_manifest.tsv listing every
copied artifact -> source path -> sha256, the input to data/PROVENANCE.md.

NO data value is fabricated, interpolated, or substituted. NO experiment is run.

Run: python3 code/scripts/build_gold_pivot_compendium.py
"""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GP = REPO / "gold_pivot"

# (source_rel, dest_rel, kind, role) — kind in {data, code, result, figure}
COPY_PLAN: list[tuple[str, str, str, str]] = [
    # --- transit-collapse intensity X_t (derived series + construction code) ---
    ("data/processed/transit_collapse_intensity_daily.parquet",
     "data/processed/transit_collapse_intensity_daily.parquet", "data",
     "E0.6 X_t transit-collapse intensity (event-window mean 3.48); severity measure + s_c*X_t scaling"),
    ("code/02_impute/transit_intensity/construct_X.py",
     "code/reused/construct_X.py", "code",
     "Construction of X_t = -log(n_t / n_bar) from PortWatch tanker counts"),
    ("code/02_impute/transit_intensity/MODEL.md",
     "code/reused/construct_X.MODEL.md", "code",
     "X_t construction spec / documentation"),
    # --- nine-commodity daily price panel (raw) ---
    ("data/raw/commodities/brent_daily.parquet", "data/raw/commodities/brent_daily.parquet", "data", "Brent crude daily (FRED DCOILBRENTEU); commodity panel + gas-placebo crude ref"),
    ("data/raw/commodities/wti_daily.parquet", "data/raw/commodities/wti_daily.parquet", "data", "WTI crude daily (FRED DCOILWTICO); commodity panel"),
    ("data/raw/commodities/diesel_daily.parquet", "data/raw/commodities/diesel_daily.parquet", "data", "NY Harbor ULSD diesel daily (FRED DDFUELNYH); commodity panel"),
    ("data/raw/commodities/henry_hub_daily.parquet", "data/raw/commodities/henry_hub_daily.parquet", "data", "Henry Hub gas daily (FRED DHHNGSP); gas-placebo s=0 leg"),
    ("data/raw/commodities/ttf_jun26_daily.parquet", "data/raw/commodities/ttf_jun26_daily.parquet", "data", "TTF roll-clean Jun-2026 (Yahoo TTFM26.NYM); European-LNG leg"),
    ("data/raw/commodities/jkm_daily.parquet", "data/raw/commodities/jkm_daily.parquet", "data", "JKM naive front-month (Yahoo JKM=F, ROLL-UNVERIFIED); Asian-LNG leg"),
    ("data/raw/commodities/cbot_wheat_daily.parquet", "data/raw/commodities/cbot_wheat_daily.parquet", "data", "CBOT wheat daily (Yahoo ZW=F); zero-exposure control"),
    ("data/raw/commodities/iron_ore_daily.parquet", "data/raw/commodities/iron_ore_daily.parquet", "data", "NYMEX TSI iron ore 62% Fe (Yahoo TIO=F); zero-exposure control"),
    ("data/raw/commodities/gold_daily.parquet", "data/raw/commodities/gold_daily.parquet", "data", "E0.4 COMEX gold front-month (Yahoo GC=F); event-window -1.6% / March -11.1%"),
    # --- FX (raw) ---
    ("data/raw/fx/fx_jpy_usd_fred.parquet", "data/raw/fx/fx_jpy_usd_fred.parquet", "data", "E0.5 USD/JPY (FRED DEXJPUS); yen -0.9%"),
    ("data/raw/fx/fx_usd_eur_fred.parquet", "data/raw/fx/fx_usd_eur_fred.parquet", "data", "E0.5 USD/EUR (FRED DEXUSEU); euro -1.7%"),
    ("data/raw/fx/fx_cad_usd_fred.parquet", "data/raw/fx/fx_cad_usd_fred.parquet", "data", "E0.5 USD/CAD (FRED DEXCAUS); CAD +0.2%"),
    ("data/raw/fx/fx_usd_gbp_fred.parquet", "data/raw/fx/fx_usd_gbp_fred.parquet", "data", "E6 USD/GBP (FRED DEXUSUK); six-currency cross-section"),
    ("data/raw/fx/fx_chf_usd_fred.parquet", "data/raw/fx/fx_chf_usd_fred.parquet", "data", "E6 USD/CHF (FRED DEXSZUS); six-currency cross-section"),
    ("data/raw/fx/fx_usd_aud_fred.parquet", "data/raw/fx/fx_usd_aud_fred.parquet", "data", "E6 USD/AUD (FRED DEXUSAL); six-currency cross-section"),
    # --- term-structure (raw) ---
    ("data/raw/brent_term_structure_daily.parquet", "data/raw/term_structure/brent_term_structure_daily.parquet", "data", "E0.3 Brent M1+M3 daily closes (Yahoo BZ=F/BZN26.NYM)"),
    ("data/raw/wti_term_structure_daily.parquet", "data/raw/term_structure/wti_term_structure_daily.parquet", "data", "E0.3 WTI M1+M3 daily closes (Yahoo CL=F/CLN26.NYM)"),
    ("data/raw/ttf_term_structure_daily.parquet", "data/raw/term_structure/ttf_term_structure_daily.parquet", "data", "E0.3 TTF M3+M4 daily closes (Yahoo TTFM26/TTFN26.NYM)"),
    # --- reused code (estimation) ---
    ("code/07_readiness/wild_cluster.py", "code/reused/wild_cluster.py", "code", "Webb-6 wild-cluster bootstrap (CGM 2008) primitive"),
    ("code/scripts/audit_wild_cluster.py", "code/reused/audit_wild_cluster.py", "code", "WCR/wildboottest external cross-check + null-DGP size sim"),
    ("code/08_cross_commodity/estimate_real.py", "code/reused/estimate_real.py", "code", "E0.1 cross-commodity regression + gas placebo (decoupled estimate/plot)"),
    ("code/08_cross_commodity/estimate_phase4_term_structure.py", "code/reused/estimate_phase4_term_structure.py", "code", "E0.3 term-structure event study"),
    ("code/09_structural/model.py", "code/reused/model.py", "code", "E10 Alquist-Kilian single-period structural overlay (robustness appendix)"),
    ("code/09_structural/model_part2.py", "code/reused/model_part2.py", "code", "E10 two-period (theta,lambda) channel decomposition (robustness appendix)"),
    ("code/10_fx/compute_fx_placebo.py", "code/reused/compute_fx_placebo.py", "code", "E0.5 FX event-window move computation"),
    ("code/10_fx/acquire_fx.py", "code/reused/acquire_fx.py", "code", "FX acquisition (FRED H.10) — curl-retry fetcher"),
    ("code/10_fx/plot_fx_placebo.py", "code/reused/plot_fx_placebo.py", "code", "FX placebo figure"),
    # --- reused exposure shares + result outputs ---
    ("code/08_cross_commodity/outputs/exposure_shares_real.csv", "results/reused/exposure_shares_real.csv", "result", "Hormuz exposure shares s_c (Table 2)"),
    ("code/08_cross_commodity/outputs/table_real_cross_section.csv", "results/reused/table_real_cross_section.csv", "result", "E0.1 nine-commodity panel + event-window returns"),
    ("code/08_cross_commodity/outputs/table_real_definition_sensitivity.csv", "results/reused/table_real_definition_sensitivity.csv", "result", "E0.1 beta=+0.4074 R2=0.806 WCR p across 3 share defs"),
    ("code/08_cross_commodity/outputs/regression_real_s_consumption.txt", "results/reused/regression_real_s_consumption.txt", "result", "E0.1 headline regression report"),
    ("code/08_cross_commodity/outputs/gas_placebo_real.csv", "results/reused/gas_placebo_real.csv", "result", "E0.2 HH +0.1% / TTF +41.6% / JKM +34.1%"),
    ("code/08_cross_commodity/outputs/audit_wild_cluster_real.csv", "results/reused/audit_wild_cluster_real.csv", "result", "E0.1 4-way inference comparison (WCR p 0.0087/0.0078/0.0075)"),
    ("code/08_cross_commodity/outputs/audit_wild_cluster_null_sim.csv", "results/reused/audit_wild_cluster_null_sim.csv", "result", "E0.1 null-DGP size simulation (11.6/7.6/6.4%)"),
    ("code/08_cross_commodity/outputs/table_real_flagged_swing.csv", "results/reused/table_real_flagged_swing.csv", "result", "E0.1 leave-one-out swing robustness"),
    ("code/08_cross_commodity/outputs/table_phase4_term_structure_event_study.csv", "results/reused/table_phase4_term_structure_event_study.csv", "result", "E0.3 term-structure spreads at reference windows"),
    ("code/08_cross_commodity/outputs/table_phase4_term_structure_dose_response.csv", "results/reused/table_phase4_term_structure_dose_response.csv", "result", "E0.3 spread delta vs s_consumption"),
    ("code/10_fx/outputs/fx_placebo_event_window.csv", "results/reused/fx_placebo_event_window.csv", "result", "E0.5 FX event-window moves (CAD/EUR/JPY)"),
    ("code/10_fx/outputs/fx_placebo_summary.txt", "results/reused/fx_placebo_summary.txt", "result", "E0.5 FX summary"),
    ("code/09_structural/outputs/calibration_parameters.csv", "results/reused/calibration_parameters.csv", "result", "E10 single-period calibration (robustness)"),
    ("code/09_structural/outputs/calibration_parameters_part2.csv", "results/reused/calibration_parameters_part2.csv", "result", "E10 two-period grid (robustness)"),
    ("code/09_structural/outputs/structural_objects.csv", "results/reused/structural_objects.csv", "result", "E10 convenience yields (robustness)"),
    ("code/09_structural/outputs/decomposition_per_commodity.csv", "results/reused/decomposition_per_commodity.csv", "result", "E10 channel decomposition (robustness)"),
    # --- figures reused as paper exhibits ---
    ("code/08_cross_commodity/outputs/fig_real_doseresponse_s_consumption.pdf", "paper/figures/fig_doseresponse.pdf", "figure", "Figure 1 exposure-return scatter (E0.1)"),
    ("code/08_cross_commodity/outputs/fig_real_gas_placebo.pdf", "paper/figures/fig_gas_placebo.pdf", "figure", "Figure (E0.2) gas placebo bar chart"),
    ("code/08_cross_commodity/outputs/fig_phase4_term_structure.pdf", "paper/figures/fig_term_structure.pdf", "figure", "Figure (E0.3) three-panel spread"),
    ("code/10_fx/outputs/fig_fx_placebo.pdf", "paper/figures/fig_fx_placebo.pdf", "figure", "Figure (E0.5) FX placebo"),
    # --- provenance files for cited institutional sources / shares ---
    ("docs/verification/iea_omr_march_2026.md", "data/provenance_sources/iea_omr_march_2026.md", "data", "IEA OMR Mar-2026 (largest-disruption claim; Brent/diesel shares)"),
    ("docs/verification/iea_400mb_release_march_11_2026.md", "data/provenance_sources/iea_400mb_release_march_11_2026.md", "data", "IEA 400mb release 11-Mar-2026"),
    ("docs/verification/kiel_policy_brief_206_hormuz_2026.md", "data/provenance_sources/kiel_policy_brief_206_hormuz_2026.md", "data", "Kiel PB 206 (LNG shares)"),
    ("docs/verification/ifpri_hormuz_fertilizer_shares_2026.md", "data/provenance_sources/ifpri_hormuz_fertilizer_shares_2026.md", "data", "IFPRI (LNG/fertilizer shares)"),
    ("docs/verification/hormuz_closure_feb28_2026.md", "data/provenance_sources/hormuz_closure_feb28_2026.md", "data", "Closure event 28-Feb-2026 (citable contemporaneous sources)"),
    ("docs/verification/eia_brent_wti_q1_2026.md", "data/provenance_sources/eia_brent_wti_q1_2026.md", "data", "EIA Brent-WTI spread Q1 2026"),
    ("docs/verification/morgan_stanley_gower_gold_2026.md", "data/provenance_sources/morgan_stanley_gower_gold_2026.md", "data", "Gold real-rate channel (Gower 2026)"),
    ("docs/verification/ranaldo_soderlind_2010.md", "data/provenance_sources/ranaldo_soderlind_2010.md", "data", "Yen safe-haven prior"),
    ("docs/verification/habib_stracca_2012.md", "data/provenance_sources/habib_stracca_2012.md", "data", "Safe-haven currency prior"),
    ("docs/verification/kilian_2009_aer.md", "data/provenance_sources/kilian_2009_aer.md", "data", "Oil supply-shock decomposition"),
    ("docs/verification/alquist_kilian_2010_jae.md", "data/provenance_sources/alquist_kilian_2010_jae.md", "data", "Inventory-demand structural anchor"),
    ("docs/verification/opec_apr5_2026.md", "data/provenance_sources/opec_apr5_2026.md", "data", "OPEC+ 5-Apr-2026 (out-of-window confound)"),
]


def sha256_of(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def main() -> int:
    manifest_lines = ["dest\tsource\tkind\tsha256\trole"]
    n_copied = 0
    mismatches = []
    for src_rel, dest_rel, kind, role in COPY_PLAN:
        src = REPO / src_rel
        dest = GP / dest_rel
        if not src.is_file():
            print(f"SURFACE-AND-STOP: source missing -> {src_rel}")
            mismatches.append((src_rel, "MISSING SOURCE"))
            continue
        src_hash = sha256_of(src)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        dest_hash = sha256_of(dest)
        if src_hash != dest_hash:
            print(f"SURFACE-AND-STOP: copy hash mismatch -> {dest_rel}")
            mismatches.append((dest_rel, "HASH MISMATCH"))
            continue
        n_copied += 1
        manifest_lines.append(f"{dest_rel}\t{src_rel}\t{kind}\t{src_hash}\t{role}")
        # provenance sidecar (data + code; not figures/results to avoid clutter —
        # those are in the manifest + PROVENANCE.md)
        if kind in ("data", "code"):
            side = dest.with_suffix(dest.suffix + ".provenance.md")
            side.write_text(
                f"# Provenance — {dest.name}\n\n"
                f"- **copied_from** (main repo): `{src_rel}`\n"
                f"- **sha256**: `{src_hash}`\n"
                f"- **kind**: {kind}\n"
                f"- **role in gold_pivot**: {role}\n"
                f"- **copy verified**: byte-identical to source at assembly time "
                f"(source sha256 == copy sha256)\n"
                f"- **note**: copied verbatim; the original in the main repo is "
                f"untouched. Code copies carry no inserted header so the copy "
                f"stays hash-identical to the frozen source.\n"
            )
    (GP / "data").mkdir(parents=True, exist_ok=True)
    (GP / "data" / "_manifest.tsv").write_text("\n".join(manifest_lines) + "\n")

    print(f"\ncopied {n_copied}/{len(COPY_PLAN)} artifacts, all hash-verified")
    if mismatches:
        print("\n*** SURFACE-AND-STOP events ***")
        for d, why in mismatches:
            print(f"  {d}: {why}")
        return 1
    print("manifest -> gold_pivot/data/_manifest.tsv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
