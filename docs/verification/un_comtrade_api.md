# Provenance: UN Comtrade Public API

- **bibkey**: `un_comtrade_api`
- **citation**: United Nations Statistics Division (2026). UN Comtrade Database, Public API (preview tier).
- **url**: https://comtradeapi.un.org/public/v1/preview/C/A/HS
- **fetch_date**: 2026-07-15
- **snippet**: public preview endpoint, no API key required; annual HS-code bilateral trade-flow data (`reporterCode`, `partnerCode`, `cmdCode`, `flowCode`).
- **cited_by**: `papers/followon/latex/sections/panama.tex` (§4, exposure-share magnitude corroboration), `sections/limitations.tex` (§9).

Used in this program to obtain bilateral trade-flow magnitudes (US export values to Asia-Pacific partners, by HS code) as corroborating context for the Panama exposure set. Query log with full query strings, timestamps, and response hashes: `results/exploratory/followon_scoping/comtrade_queries_log_v2.md`. The magnitudes obtained are not converted into a chokepoint-routing share in this paper (§9); Panama's exposure signs remain defensible-by-construction.
