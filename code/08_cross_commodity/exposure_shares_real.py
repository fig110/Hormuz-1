"""
REAL Phase 2 — multi-definition exposure shares s_c for the locked nine-series panel.

Sibling to exposure_shares.py (which holds the PRELIMINARY single-definition
construction and is retained as the audit-trail artifact). This script
produces a per-commodity shares table under three defensible
primary-sourced definitions, each cited to a docs/verification/ provenance
file. The Phase 3 cross-section in estimate_real.py runs against each
definition independently and reports β-sensitivity across definitions.

Three share definitions (per session-prompt spec):
  - s_consumption: Hormuz share of global consumption of the priced
    underlying. Crude anchored to IEA OMR March 2026 "~20% of refinery
    use outside the Middle East". LNG anchored to IFPRI ~20%.
  - s_seaborne:    Hormuz share of global seaborne / cross-region trade
    in the priced commodity. Crude anchored to IEA OMR "~35% of global
    seaborne crude trade". LNG ~25% (Kiel Policy Brief 206).
  - s_central:     simple midpoint between consumption and seaborne; the
    candidate paper headline definition (PI sign-off pending).

For commodities the primaries do not anchor quantitatively
(WTI, diesel, JKM-corridor-specific), the value is FLAGGED
"defensible-by-construction" with the basis explicitly written into
the `basis` column. For the four ~0 commodities (HH, wheat, iron-ore,
gold), the basis is "by construction".

Run: python3 code/08_cross_commodity/exposure_shares_real.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "code" / "utils"))
from lineage import write_lineage_header  # noqa: E402

OUT = HERE / "outputs"
OUT.mkdir(parents=True, exist_ok=True)

# Each entry:
#   (commodity, dataset_id, s_consumption, s_seaborne, basis_short,
#    citations [list of provenance bibkeys])
SHARE_TABLE = [
    ("brent", "brent_daily_fred",
     0.20, 0.35,
     "IEA OMR Mar-2026: ~20% of refinery use outside ME passes Hormuz "
     "(consumption); ~35% of global seaborne crude trade (seaborne).",
     ["iea_omr_march_2026", "kiel_policy_brief_206_hormuz_2026"]),
    ("wti", "wti_daily_fred",
     0.05, 0.10,
     "US-domestic Cushing-priced crude. Persian Gulf imports ≈ 5% of US "
     "consumption (EIA TIE id=67424 brent–WTI spread Q1 2026 widening "
     "from $4 to $25 attributable to weak WTI Hormuz exposure). Seaborne "
     "leg slightly higher via global-price arbitrage. FLAG: no Phase-0 "
     "primary pins WTI's Hormuz share directly; values defensible-by-"
     "construction.",
     ["eia_brent_wti_q1_2026"]),
    ("diesel", "diesel_daily_fred",
     0.10, 0.20,
     "Refined product (NY Harbor ULSD). IEA OMR Mar-2026 documents "
     "refined-product flows of 3.3 mb/d via Hormuz (no direct denominator "
     "given, but corresponds to ~13% of seaborne refined-product trade). "
     "Consumption-share set at 0.10 (between WTI 0.05 and Brent 0.20); "
     "seaborne-share set at 0.20 to reflect global-arbitrage on diesel "
     "specifically. FLAG: no single Phase-0 primary pins diesel's Hormuz "
     "share quantitatively.",
     ["iea_omr_march_2026"]),
    ("henry_hub", "henry_hub_daily_fred",
     0.00, 0.00,
     "US-domestic Henry Hub natural gas; no LNG import exposure to Hormuz "
     "by construction. EIA TIE id=67604 confirms HH responded −9% "
     "post-event (consistent with HH not Hormuz-shock-priced).",
     ["eia_henry_hub_jkm_ttf_2026"]),
    ("ttf_jun26", "ttf_jun26_daily_analysis",
     0.20, 0.25,
     "European LNG (TTFM26 roll-clean Jun-2026 analysis primitive). IFPRI "
     "Blog Apr-2026: LNG \"estimated 20%\" (consumption definition); "
     "Kiel Policy Brief 206 Mar-2026: \"around 25% of LNG passes Hormuz\" "
     "(seaborne / LNG-trade definition). Both global LNG shares; TTF "
     "treated as indirect-exposure LNG via global LNG price arbitrage.",
     ["ifpri_hormuz_fertilizer_shares_2026",
      "kiel_policy_brief_206_hormuz_2026"]),
    ("jkm", "jkm_daily_proxy",
     0.25, 0.30,
     "Asian-LNG-from-Gulf direct exposure. Qatar→Asia is the principal "
     "Hormuz LNG corridor; the Asian LNG seaborne corridor is more "
     "Hormuz-concentrated than the global LNG share. Consumption-share "
     "0.25 (upper-end of the 20–25% global LNG bracket per IFPRI/Kiel); "
     "seaborne-share 0.30 (above-global to reflect Qatar→Asia "
     "corridor concentration). Carries the ROLL-UNVERIFIED caveat from "
     "§9.4 (no fixed-contract Yahoo symbol resolvable; naive Δlog may "
     "contain ~3–5 pp roll injection). FLAG: corridor-specific share is "
     "defensible-by-construction; the global LNG share is the cited "
     "primary anchor.",
     ["ifpri_hormuz_fertilizer_shares_2026",
      "kiel_policy_brief_206_hormuz_2026"]),
    ("cbot_wheat", "cbot_wheat_daily_yfinance",
     0.00, 0.00,
     "Wheat trade through Hormuz is not material at global scale "
     "(US/EU/Black-Sea/Australia origins, non-Hormuz routing). By "
     "construction. Phase 0: wheat rose 2-7% post-Hormuz vs grain "
     "shocks 70%+ in 2022, consistent with ~0 dose-response exposure. "
     "FLAG: no IFPRI/AFBF/Kiel quantitative Hormuz wheat-share; ~0 by "
     "construction.",
     ["ifpri_hormuz_fertilizer_shares_2026"]),
    ("iron_ore", "iron_ore_daily_proxy",
     0.00, 0.00,
     "Iron ore: Australia/Brazil → Asia routing, not Hormuz-routed. By "
     "construction. Low-dose control. FLAG: no primary-source Hormuz "
     "iron-ore share; ~0 by construction.",
     []),
    ("gold", "gold_daily_comex",
     0.00, 0.00,
     "Gold trades globally and is not transit-dependent on Hormuz; UAE "
     "is a trading hub but does not depend on Hormuz physical flow. By "
     "construction. Phase 0 Claim 1 (Gower 2026, MS Insights 2026-05-05) "
     "confirms gold's post-Hormuz behaviour was monetary-policy-driven, "
     "not Hormuz-physical-flow-driven (mechanism-confirmed).",
     ["morgan_stanley_gower_gold_2026"]),
]


def build_shares_real() -> pd.DataFrame:
    rows = []
    for (c, did, sc, ss, b, cits) in SHARE_TABLE:
        rows.append({
            "commodity": c,
            "dataset_id": did,
            "s_consumption": sc,
            "s_seaborne": ss,
            "s_central": round((sc + ss) / 2.0, 4),
            "basis": b,
            "citations": "; ".join(cits) if cits else "(no primary; ~0 by construction)",
        })
    return pd.DataFrame(rows)


def main() -> int:
    df = build_shares_real()
    print("REAL Phase 2 — multi-definition exposure-share table:")
    print(df[["commodity", "dataset_id", "s_consumption", "s_seaborne",
              "s_central"]].to_string(index=False))
    print("\nCitations + basis:")
    for _, r in df.iterrows():
        print(f"\n  {r['commodity']:12s} {r['citations']}")
        print(f"    basis: {r['basis']}")

    out_csv = OUT / "exposure_shares_real.csv"
    df.to_csv(out_csv, index=False)

    inputs = [
        {"source": "docs/verification/iea_omr_march_2026.md",
         "sha256": "see docs/verification/",
         "role": "crude consumption + seaborne shares (Brent 20%/35%)"},
        {"source": "docs/verification/kiel_policy_brief_206_hormuz_2026.md",
         "sha256": "see docs/verification/",
         "role": "LNG share ~25% (seaborne); ~21% consumption"},
        {"source": "docs/verification/ifpri_hormuz_fertilizer_shares_2026.md",
         "sha256": "see docs/verification/",
         "role": "LNG share ~20% (consumption)"},
        {"source": "docs/verification/eia_henry_hub_jkm_ttf_2026.md",
         "sha256": "see docs/verification/",
         "role": "HH −9% confirms US-domestic disconnection"},
        {"source": "docs/verification/eia_brent_wti_q1_2026.md",
         "sha256": "see docs/verification/",
         "role": "Brent–WTI spread $4→$25 anchors low WTI Hormuz share"},
        {"source": "docs/verification/morgan_stanley_gower_gold_2026.md",
         "sha256": "see docs/verification/",
         "role": "Gold mechanism: monetary-policy-driven not Hormuz-flow-driven"},
    ]
    write_lineage_header(
        artifact_path=out_csv,
        artifact_id="flagship_exposure_shares_real",
        inputs=inputs,
        produced_by="code/08_cross_commodity/exposure_shares_real.py",
        pap_version="exploratory",
        seed=None,
    )
    print(f"\nwrote {out_csv} + .lineage.yaml")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
