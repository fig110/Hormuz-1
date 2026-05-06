# Data Acquisition Log

All download attempts, access requests, and failures are logged here.
Format: ISO 8601 date | Status | Series | Notes

---

## Access Requests Submitted

| Date | Series | Source | Request Type | Expected Response |
|------|--------|--------|--------------|-------------------|
| — | EU-SILC microdata | Eurostat | Data access request (safe room) | 4–8 weeks |
| — | AIS historical (pre-2024) | EMSA | Formal data request | 4–12 weeks |
| — | AIS historical | MarineCadastre | Download (public) | Immediate |

---

## Pending Confirmations

- **Hormuz 2026 event start date**: Confirm from AIS data / EMSA / Lloyd's Intelligence once acquired.
- **Bab-el-Mandeb disruption start**: Confirm from UKMTO MDAT archive.
- **North Sea placebo event**: Identify from UKMTO log; must not affect Hormuz.
- **Gulf of Mexico placebo event**: Identify from UKMTO/USCG log; must not affect Hormuz.
- **Suez 2021 SCA report**: Locate and cite the official SCA incident report for provenance.

---

## Download Failures and Errors

*(None yet — log failures here as: Date | URL | Error code | Fallback attempted)*

---

## Notes

- EMSA AIS data requires formal institutional agreement; submit as soon as PI details are confirmed.
- MarineCadastre historical data (AIS) is publicly available; start there for Suez 2021 OOS event.
- BBKI series from Bundesbank is NOT to be acquired (deprecated; use WAI instead — CLAUDE.md §3).
- Bundesbank WAI: Deutsche Bundesbank online statistics database; series code to confirm.

| 2026-05-02 | move_index | https://fred.stlouisfed.org/graph/fredgraph.csv?id=MOVE&vintage_date=2026-04-30&cosd=2019-01-01 | 404 Client Error: Not Found for url: https://fred.stlouisfed.org/graph/fredgraph.csv?id=MOVE&vintage_date=2026-04-30&cosd=2019-01-01 | — |

| 2026-05-02 | stoxx600 | https://stooq.com/q/d/l/?s=^stoxx&i=d | Error tokenizing data. C error: Expected 1 fields in line 6, saw 2
 | — |

| 2026-05-02 | eurostat_ipi | https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/sts_inpr_m/?format=SDMX-CSV&lang=en&geo=EA&s_adj=SCA&unit=I21&nace_r2=C | ('Connection broken: IncompleteRead(1019 bytes read, 3053 more expected)', IncompleteRead(1019 bytes read, 3053 more expected)) | — |

| 2026-05-02 | eurostat_ipi | https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/sts_inpr_m/?format=SDMX-CSV&lang=en&geo=EA&s_adj=SCA&unit=I21&nace_r2=C&startPeriod=2018-01 | 413 Client Error: Request Entity Too Large for url: https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/sts_inpr_m/?format=SDMX-CSV&lang=en&geo=EA&s_adj=SCA&unit=I21&nace_r2=C&startPeriod=2018-01 | — |

| 2026-05-02 | eia_spr | https://fred.stlouisfed.org/graph/fredgraph.csv?id=WCSSTUS1&cosd=2019-01-01 | HTTPSConnectionPool(host='fred.stlouisfed.org', port=443): Read timed out. (read timeout=30) | — |

| 2026-05-04 | eurocoin | Banca d'Italia + CEPR CSV endpoints | All URLs failed — likely registration required or URL changed | Check https://eurocoin.cepr.org for current download link |

| 2026-05-04 | figaro_eu_i_23 | Eurostat FIGARO API | All URLs failed — API may require additional parameters or dataset code changed | Check https://ec.europa.eu/eurostat/web/national-accounts/data/database for current FIGARO code |

| 2026-05-04 | tiva_2023 | OECD Data Explorer SDMX API | All URLs failed — OECD API may require different dataset code or headers | Try https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_TiVA%40DF_TiVA&df[ag]=OECD.SDD.NAD for browser download |

| 2026-05-04 | itraxx_crossover | IHS Markit / S&P Global iTraxx portal | Institutional registration required; Cloudflare protection on download pages | PI decision required: (1) obtain institutional access, or (2) use ECB SDW EURIBOR-OIS or sovereign CDS proxy per data-engineer-agent fallback note |

| 2026-05-04 | eni_wer_2025 | eni.com/assets/documents/ (multiple PDF paths tried) | PDF not found at expected URL patterns | Manual download from https://www.eni.com/en-IT/media/publications/world-energy-review.html — save as data/raw/D/eni_wer_2025.pdf then run register_eni_wer.py |

| 2026-05-04 | eni_wer_2025 | eni.com/assets/documents/ (multiple PDF paths tried) | PDF not found at expected URL patterns | Manual download from https://www.eni.com/en-IT/media/publications/world-energy-review.html — save as data/raw/D/eni_wer_2025.pdf then run register_eni_wer.py |

| 2026-05-04 | figaro_eu_i_23 | Eurostat FIGARO API | All URLs failed — API may require additional parameters or dataset code changed | Check https://ec.europa.eu/eurostat/web/national-accounts/data/database for current FIGARO code |

---

## Session 3.5 — PI Decisions (2026-05-04)

| Date | Series | Decision | Reason | Next action |
|---|---|---|---|---|
| 2026-05-04 | eurocoin | **DEFERRED** | Parent repo Eurostat IPI is primary monthly activity proxy; Eurocoin is appendix-only robustness check | Fetch on referee request; PENDING entry retained in manifest.yaml |
| 2026-05-04 | itraxx_crossover | **DROPPED** | Institutional registration friction; credit/risk dimensions covered by MOVE index (ICE BofA), OVX (CBOE oil vol), and VIX (S&P 500 vol) already acquired | Removed from manifest.yaml. Add [INHERITED-LIMITATION: iTraxx Crossover replaced by MOVE/OVX/VIX composite — see ../../Data/source_feasibility_report.md] in data appendix scaffold when paper/ opens |
| 2026-05-04 | figaro_eu_i_23 | **DEFERRED** | Parent repo OECD ICIO 2025 + ADB MRIO 2024 cover network IO primitives for Block C; FIGARO adds cross-check value only | Fetch via Eurostat CIRCABC when Block C estimation is active; PENDING entry retained |
| 2026-05-04 | tiva_2023 | **DEFERRED** | Same rationale as figaro_eu_i_23 — ICIO/MRIO cover the primary TiVA decomposition | Fetch via OECD Data Explorer when Block C estimation is active; PENDING entry retained |
| 2026-05-04 | eni_wer_2025 | **DEFERRED** | Manual fetch at write-up time only if §5 calibration requires refinery topology parameters | Manual download from eni.com required when needed; PENDING entry retained |

## Session 3.5 — Manifest Duplicate Resolution (2026-05-04)

4 pre-existing entries removed from data/raw/manifest.yaml (duplicated parent-repo data):

| Removed entry | Parent dataset_id | Resolution |
|---|---|---|
| ovx_index (OVXCLS) | fred_ovx | Reference via parent_dataset_id in estimation metadata |
| brent_daily (DCOILBRENTEU) | fred_brent_dcoilbrenteu | Reference via parent_dataset_id in estimation metadata |
| vix_index (VIXCLS) | fred_vix | Reference via parent_dataset_id in estimation metadata |
| hicp_ea_cp00 (prc_hicp_manr) | eurostat_hicp_prc_hicp_manr | Reference via parent_dataset_id in estimation metadata |

## Session 3.5 — Brent Intraday Investigation (2026-05-04)

**Finding:** data/raw/A/brent_intraday_5m.csv contains CL=F (WTI crude, NYMEX) — NOT BZ=F (Brent, ICE).

Sampling diagnostics:
- Median interval: 300s (5 minutes) — genuine 5-min bars, no resampling
- p5/p95 interval: both 300s
- Gaps > 1h: 49 (overnight/weekend closes — normal futures behaviour)
- Coverage: 2026-02-23 05:00 UTC to 2026-05-04 18:20 UTC (70 calendar days, 13538 rows)

Root cause: yfinance BZ=F returned empty DataFrame on 2026-05-04. Fetcher silently fell
back to CL=F. Manifest source_url corrected in Session 3.5 to document CL=F.

**PI decision required:** Blueprint §6.2.3 uses this series for war-risk premium imputation.
Options:
  (a) Re-fetch BZ=F from network/VPN with ICE futures access
  (b) Accept CL=F — add explicit [INHERITED-LIMITATION] note in imputation appendix
  (c) Use parent-repo fred_brent_dcoilbrenteu (daily Brent) for imputation; intraday only for Defense 3 window test

## Session 3.7 — Final Acquisition Cleanup (2026-05-05)

### brent_intraday.py dead-code removal
- Removed silent CL=F (WTI) fallback branch entirely.
- Removed sys.exit(1) deprecation guard (the dead code it guarded is gone).
- File now contains only the BZ=F path with hardened retry-with-backoff (3 attempts, 5/30/120s) and structured failure logging to acquisition_log.md.
- Consolidated: deleted code/01_acquire/fetch_brent_intraday.py (Session 3.6 temporary name); brent_intraday.py is now the single canonical hardened fetcher.
- Updated references in code/01_acquire/register_brent_intraday.py and code/01_acquire/validate_brent_intraday.py to point at brent_intraday.py.
- Idempotency confirmed: re-ran 2026-05-05 — produced 13289 BZ=F rows (sha256=871f6652ceb4beca…) covering 2026-02-23 05:00 → 2026-05-04 20:55 UTC; rolling-window growth vs Session 3.6's 13275 rows is expected behaviour.
- `grep -i "CL=F\|fallback\|wti" code/01_acquire/brent_intraday.py` returns nothing.

### acquire_freely_available.py — DELETED
File removed. Rationale:
1. Not referenced from anywhere — no Makefile target, no other script imports/calls it, no docs cite it.
2. Mixes fetch + register concerns (one of the canonical CLAUDE.md §12 violations).
3. Bundles many series in one script — violates CLAUDE.md §12 "one concern per script".
4. Uses deprecated `tag:` manifest schema instead of `dataset_id:`.
5. Would re-introduce the 4 parent-repo duplicate manifest entries (ovx_index, brent_daily, vix_index, hicp_ea_cp00) that Session 3.5 explicitly removed under CLAUDE.md §7.
6. Would re-introduce iTraxx (DROPPED in Session 3.5) and Eurocoin (DEFERRED in Session 3.5) as PENDING entries.
7. Superseded by the per-series `<series>.py` fetcher + `register_<series>.py` pattern established in Session 3.

**Orphan files left on disk** (untracked, not registered in manifest, created by acquire_freely_available.py):
- `data/raw/A/brent_daily.csv` — parent-repo duplicate (CLAUDE.md §7 forbids re-listing)
- `data/raw/A/move_index.csv` — see note below
- `data/raw/A/ovx_index.csv` — parent-repo duplicate
- `data/raw/A/vix_index.csv` — parent-repo duplicate
- `data/raw/B/eurostat_ipi.csv` — parent-repo duplicate
- `data/raw/B/hicp_ea_cp00.csv` — parent-repo duplicate
- `data/raw/B/stoxx600.csv` — superseded by `data/raw/B/stoxx600_daily.csv` (yfinance ^STOXX, registered)

The orphan files are not committed and not registered. They have no effect on the verifier or downstream code. Disposition is a separate question for PI (delete from disk vs keep as scratch).

**MOVE index follow-up (note for PI):** parent-repo `failed_sources.md` lists `fred_move` as failed (ICE BofA proprietary). The deleted script's `acquire_fred("MOVE", …)` call apparently succeeded — `data/raw/A/move_index.csv` exists on disk. If MOVE is in fact retrievable via the FRED CSV endpoint, it is a genuine GAP series that should be re-acquired through a dedicated `code/01_acquire/move.py` + `register_move.py` pair in a follow-up session. Not done in this session — the deleted script's output is not in a registerable schema, and re-fetching via a proper per-series script is the cleaner path.

---

### 2026-05-06 | Session 7.6 Stage 1 | ECB EURO STOXX 50 acquisition — FAILED

**Goal:** Replace Yahoo Finance STOXX 600 with ECB SDW EURO STOXX 50 daily series for redistribution-clean sourcing of the equity outcome variable.

**Series key attempted (per PI instruction):** `FM.D.U2.EUR.DS.EI.DJES50I.HSTA`

**ECB SDW data API endpoints tested (all returned HTTP 404, "No results found"):**

| URL | HTTP | Body |
|-----|------|------|
| `data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.DS.EI.DJES50I.HSTA?format=csvdata&startPeriod=2024-01-01&endPeriod=2024-01-15` | 404 | `{"detail":"No results found."}` |
| `data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.DS.EI.DJES50I.HSTA?format=csvdata` | 404 | `{"detail":"No results found."}` |
| `data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.DS.EI.DJES50I.` (wildcard suffix) | 404 | `{"detail":"No results found."}` |
| `data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.DS.EI.SXE5E.HSTA` (alt code) | 404 | `{"detail":"No results found."}` |
| `data.ecb.europa.eu/data-detail-api/FM.D.U2.EUR.DS.EI.DJES50I.HSTA` (new portal) | 200 | `{"message":"No record found for provided input"}` |

**Confirmation that the dimension code exists in the data structure:**
The codelist `ECB:CL_PROVIDER_FM_ID(1.0)` returned by `data-api.ecb.europa.eu/service/datastructure/ECB/ECB_FMD2/1.0?references=children` does contain a code `DJES50I` (and 24 sister codes `DJESAUT`, `DJESBNK`, ..., `DJESUTI` for sectoral indices). So the series key is **structurally valid** in the FM data structure metadata but **no observations are published** under any tested combination.

**Diagnosis:** Consistent with the ECB SDW → ECB Data Portal migration in 2024, during which several financial-market indicator series (stock indices in particular) were withdrawn — the structure metadata persists but the observation tables are empty. ECB does not appear to publish the EURO STOXX 50 daily series via any free public API at this time. This is consistent with the index being a Deutsche Börse / STOXX licensed product; ECB's prior redistribution may have been under a license that has since lapsed.

**Decision per CLAUDE.md / Session 7.6 S4:** Do not improvise an alternative source. ECB SDW failed; surface and stop. No fetcher, register, validate scripts written. No manifest entry created. No pipeline changes attempted. Paper currently retains Yahoo Finance STOXX 600 (frozen 2026-05-04) with the redistribution caveat established in Session 7.5 Stage 1.

**Decision required from PI:** Choose one of the following paths.
1. **Stay on Yahoo Finance STOXX 600.** Keep the current frozen CSV; document the gratis-not-libre caveat in the replication-package README at submission. This is the current state.
2. **Stooq with API key.** PI obtains a Stooq API key (currently CAPTCHA-gated for free users) and runs a Stooq-based fetcher. Symbol resolution for `^stoxx` / `^sxxp` is uncertain (failed in Session 7.5 without API key).
3. **Bundesbank time series database.** PI checks whether Bundesbank publishes EURO STOXX 50 closes (it has a more permissive redistribution policy than ECB for some series).
4. **Paid acquisition from STOXX Ltd.** Direct license; out of scope for the project's free-data framing (Pillar 1 contribution).

**No file mutations performed in this session for Stage 1.** No commit needed.
