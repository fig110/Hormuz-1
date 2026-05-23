# Provenance: Yahoo Finance daily futures proxies — TTF, CBOT Wheat, JKM, Gold (COMEX), Iron Ore (NYMEX TIO)

- **bibkey**: `yfinance_ttf_wheat_jkm_gold_ironore_2026`
- **citation**: Yahoo Finance via yfinance library (2026). Daily front-month futures closes, accessed 2026-05-24.
- **tickers**:
  - `TTF=F` — ICE Dutch TTF Natural Gas (€/MWh)
  - `ZW=F` — CBOT Wheat (cents/bu)
  - `JKM=F` — Platts JKM LNG NYMEX-listed futures (USD/MMBtu)
  - `GC=F` — COMEX Gold (USD/oz, front-month)
  - `TIO=F` — NYMEX TSI Iron Ore 62% Fe CFR China (USD/t)
- **fetch_date**: 2026-05-24
- **snippet**: "Yahoo Finance / yfinance: personal and research use; redistribution restricted"
- **cited_by**: papers/flagship/PHASE1_ACQUISITION.md (TTF, CBOT wheat, JKM, gold, iron-ore rows of the cross-sectional dose-response panel)

Five futures-proxy series acquired via yfinance. Each is a CME / NYMEX /
ICE settlement-listed contract that settles to (or directly assesses) the
underlying physical benchmark. License posture extends the inherited
Appendix A §A.6 STOXX 600 caveat (gratis-not-libre) to these symbols.
Acquisition scripts in `code/01_acquire/commodities/`.

**Phase 0 → Phase 1 acquisition pivots:**
- **Gold**: Phase 0 acquirability table named FRED `GOLDAMGBD228NLBM`
  (LBMA AM fixing). That series has been discontinued by FRED with no
  replacement (verified 2026-05-24: HTTP 404). Pivoted to COMEX gold
  via `GC=F` — same proxy pattern as JKM/AMMF (CME-cleared settlement).
- **Iron ore**: Phase 0 acquirability table named SGX `FEF=F`. yfinance
  and stooq both return 0 rows for FEF=F (2026-05-24). Pivoted to NYMEX
  TSI Iron Ore 62% Fe CFR China via `TIO=F` — same underlying physical
  assessment, CME-cleared, publicly settled. 64/66 event-window coverage.

**Event-window means (2026-02-28 → 2026-03-06)** for sanity:
TTF €50.34/MWh (pre €34.56, +46% — consistent with the +76% Phase-0 first-
week framing under daily-mean smoothing); JKM $15.09/MMBtu (pre $10.93,
+38%); CBOT wheat 581 cents/bu (pre 539, +8% — consistent with the
+6-7% Phase-0 reading); gold $5,146/oz (pre $4,979, +3.4% initial spike
before the larger month-end decline); iron ore $100.45/t (pre $102.47,
~flat — consistent with low Hormuz exposure).

The Platts JKM, ICE TTF, and Platts IODEX/TSI iron-ore *assessments*
themselves are paywalled and non-redistributable per their respective
PRA terms; the CME-listed / ICE-listed futures contracts that settle to
those assessments are publicly priced, and that is the daily proxy used
here (ratified by Phase 0 Decision B).
