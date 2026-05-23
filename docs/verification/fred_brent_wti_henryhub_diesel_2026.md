# Provenance: FRED daily commodity series — Brent, WTI, Henry Hub, ULSD diesel

- **bibkey**: `fred_brent_wti_henryhub_diesel_2026`
- **citation**: U.S. Energy Information Administration via Federal Reserve Bank of St. Louis FRED (2026). Daily commodity price series, accessed 2026-05-24.
- **urls**:
  - https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU (Brent, $/bbl)
  - https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILWTICO (WTI, $/bbl)
  - https://fred.stlouisfed.org/graph/fredgraph.csv?id=DHHNGSP (Henry Hub, $/MMBtu)
  - https://fred.stlouisfed.org/graph/fredgraph.csv?id=DDFUELNYH (ULSD NY Harbor, $/gal)
- **fetch_date**: 2026-05-24
- **snippet**: "Daily, Not Seasonally Adjusted" (FRED series header)
- **cited_by**: papers/flagship/PHASE1_ACQUISITION.md (Brent, WTI, Henry Hub, diesel rows of the cross-sectional dose-response panel)

Four daily commodity series acquired from FRED's fredgraph CSV endpoint
(no API key required). Each is U.S. government data (EIA-sourced via FRED)
and public domain. Acquisition scripts: `code/01_acquire/commodities/brent.py`,
`wti.py`, `henry_hub.py`, `diesel.py`. Output parquets under
`data/raw/commodities/`. Manifest dataset IDs: `brent_daily_fred`,
`wti_daily_fred`, `henry_hub_daily_fred`, `diesel_daily_fred`. Event-window
coverage (2026-02-01 → 2026-05-04) 63-64/66 trading days for each (95-97%).
Mean values in the event week (2026-02-28 → 2026-03-06): Brent $85.28/bbl
(pre-event $69.94), WTI $78.37/bbl ($63.31), Henry Hub $2.99/MMBtu ($6.40
pre-event, reflecting January winter spike then post-event decline
consistent with Phase 0 Claim 2's −9% framing), diesel $3.36/gal ($2.44).
Signs and magnitudes match Phase 0 verification.
