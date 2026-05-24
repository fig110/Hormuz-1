"""
PRELIMINARY exposure-share table s_c for the nine clean Phase-1 commodities.

This is the *minimal* single-definition share construction for the
go/no-go preliminary cross-section. The real multi-definition Phase 2
exposure-share construction comes later. Every row cites the Phase 0
provenance file that anchors its value (or flags the no-cited-share basis).

Two share definitions are returned:
  PRIMARY:  "Hormuz-direct physical-flow share of the priced underlying,
            measured as fraction of global consumption / global supply."
            (uses IEA OMR 12 Mar 2026 ~20% crude consumption framing,
             IFPRI ~20% LNG, ~0% for non-Hormuz-transited commodities.)
  ALTERNATIVE: "Hormuz share of global seaborne / cross-region trade."
            (uses IEA OMR's ~35% global seaborne crude trade and the
             Kiel Policy Brief's 25% LNG framing; higher s_c values
             reflecting that seaborne trade is more Hormuz-concentrated
             than total consumption.)

Both are defensible. The alternative is the primary sensitivity check
asked for in the Phase 2+3 preliminary prompt.

Every share is either CITED (anchored to a Phase 0 provenance file
under docs/verification/) or FLAGGED (defensible by construction;
explicitly marked).
"""
from __future__ import annotations
import pandas as pd
from pathlib import Path

# Each row carries (s_primary, s_alternative, citation_or_flag).
SHARE_TABLE = [
    # commodity, dataset_id, s_primary, s_alternative, basis, citation_file
    ("brent", "brent_daily_fred", 0.20, 0.35,
     "primary: ~20% of global petroleum consumption transits Hormuz "
     "(IEA OMR 12 Mar 2026); alternative: ~35% of global seaborne crude trade",
     "docs/verification/iea_omr_march_2026.md"),
    ("wti", "wti_daily_fred", 0.05, 0.10,
     "primary: US-domestic-priced crude; direct Hormuz exposure is small "
     "(US imports from Persian Gulf ≈ 5% of US consumption); alternative: "
     "slightly higher to reflect global-price arbitrage through seaborne trade. "
     "Both are defensible-by-construction; FLAG for PI: no single primary "
     "Phase-0 provenance file pins WTI's Hormuz share — value chosen to reflect "
     "the documented Brent-WTI spread widening ($4 → $25 in Q1 2026, EIA TIE "
     "id=67424) which would not occur if WTI had the same Hormuz exposure as Brent.",
     "docs/verification/eia_brent_wti_q1_2026.md [FLAG: WTI share defensible-by-construction]"),
    ("henry_hub", "henry_hub_daily_fred", 0.00, 0.00,
     "U.S. domestic natural gas with no LNG import exposure to Hormuz; "
     "by construction. Phase 0 EIA TIE id=67604 confirms HH responded "
     "−9% post-event (consistent with U.S. supply backed up, not "
     "Hormuz-shock-priced).",
     "docs/verification/eia_henry_hub_jkm_ttf_2026.md"),
    ("diesel", "diesel_daily_fred", 0.10, 0.20,
     "primary: refined-product NY Harbor pricing with global-arbitrage "
     "transmission; midway between WTI (0.05) and Brent (0.20). alternative: "
     "matches Brent's seaborne share to reflect refined-product seaborne trade "
     "vulnerability flagged in the IEA OMR. FLAG: no single Phase-0 source "
     "pins diesel's Hormuz exposure quantitatively.",
     "docs/verification/iea_omr_march_2026.md [FLAG: diesel share defensible-by-construction]"),
    ("ttf_jun26", "ttf_jun26_daily_analysis", 0.20, 0.25,
     "primary: ~20% LNG transits Hormuz (IFPRI 2026); alternative: "
     "~25% LNG transits Hormuz (Kiel Policy Brief No. 206, citing EIA 2024). "
     "Uses the roll-clean TTFM26 analysis primitive per §9 PI direction.",
     "docs/verification/ifpri_hormuz_fertilizer_shares_2026.md + "
     "docs/verification/kiel_policy_brief_206_hormuz_2026.md"),
    ("jkm", "jkm_daily_proxy", 0.25, 0.30,
     "primary: ~20-25% LNG via Hormuz to Asia (Qatar→Asia is the principal "
     "Hormuz LNG corridor; weighted toward upper bracket); alternative: "
     "~30% Asian-LNG-from-Gulf share. Carries the ROLL-UNVERIFIED caveat "
     "from §9.4 (no fixed-contract Yahoo symbol resolvable; naive Δlog "
     "may contain ~3-5 pp roll injection).",
     "docs/verification/ifpri_hormuz_fertilizer_shares_2026.md + "
     "docs/verification/kiel_policy_brief_206_hormuz_2026.md [ROLL-UNVERIFIED]"),
    ("cbot_wheat", "cbot_wheat_daily_yfinance", 0.00, 0.00,
     "Wheat trade through Hormuz is not material at the global cross-sectional "
     "scale (Phase 0 evidence: wheat rose 2-7% post-Hormuz vs grain shocks of "
     "70%+ in 2022). By construction.",
     "docs/verification/ifpri_hormuz_fertilizer_shares_2026.md "
     "[FLAG: wheat ~0 by construction; not in IFPRI's named fertilizer/LNG shares]"),
    ("iron_ore", "iron_ore_daily_proxy", 0.00, 0.00,
     "Iron ore trade is not routed through Hormuz at a material global share. "
     "By construction. Low-dose control.",
     "[FLAG: iron-ore ~0 by construction; no primary-source Hormuz iron-ore share]"),
    ("gold", "gold_daily_comex", 0.00, 0.00,
     "Gold trades globally and is not transit-dependent on Hormuz; UAE is a "
     "trading hub but does not depend on Hormuz physical flow. By construction. "
     "Low-dose anchor. Phase 0 Claim 1's gold finding (-13% in March) tests "
     "the safe-haven channel, not the dose-response channel — different test.",
     "docs/verification/morgan_stanley_gower_gold_2026.md [FLAG: gold ~0 by construction]"),
]


def build_shares() -> pd.DataFrame:
    rows = [
        {"commodity": c, "dataset_id": did, "s_primary": sp, "s_alternative": sa,
         "basis": b, "citation": ct}
        for (c, did, sp, sa, b, ct) in SHARE_TABLE
    ]
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = build_shares()
    print(df.to_string(index=False))
    OUT = Path(__file__).resolve().parents[2] / "code" / "08_cross_commodity" / "outputs" / "exposure_shares_preliminary.csv"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"\nwrote {OUT}")
