# Provenance: DBnomics / ICE Dutch TTF Gas Futures dataset

- **bibkey**: `dbnomics_ice_ttf_futures`
- **citation**: DBnomics (2026). ICE — Dutch TTF Gas Futures (`DUTCH_TTF_GAS_FUTURES`). Intercontinental Exchange, republished via DBnomics.
- **url**: https://api.db.nomics.world/v22/series/ICE/DUTCH_TTF_GAS_FUTURES
- **fetch_date**: 2026-07-15
- **snippet**: dataset `DUTCH_TTF_GAS_FUTURES`, provider `ICE`, dimension `CONTRACT` individually codes each fixed-delivery-month contract (e.g. `5756699` = "Apr24").
- **cited_by**: `papers/followon/latex/sections/design.tex` (§2, outcome-instrument sweep), `sections/descriptive.tex` (§5, BAM TTF Apr24 contract selection).

DBnomics (`api.db.nomics.world`, no API key) aggregates and republishes official/commercial data providers, including ICE's own fixed-month futures contract history. Used in this program as the source for a roll-clean fixed-maturity TTF contract for the Bab-el-Mandeb 2024 onset window, verified via `code/scripts/bam_ttf_contract_check.py` (coverage + roll-boundary diagnostic, both PASS).
