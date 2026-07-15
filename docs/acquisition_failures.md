# docs/acquisition_failures.md

Phase 4 acquisition failures — Session 3 (2026-05-04).
Each row documents: dataset_id, attempted source, failure mode, timestamp, and suggested next action for PI.

Failures from prior sessions are in `data/raw/acquisition_log.md`.

| dataset_id | source | failure_mode | timestamp | suggested_action |
|---|---|---|---|---|
| eurocoin | Banca d'Italia CSV + CEPR eurocoin.cepr.org | DNS failure for bancaditalia.it; HTTP 521 (Cloudflare down) for CEPR | 2026-05-04T22:00:00Z | Manual download from https://eurocoin.cepr.org — registration may be required; alternatively request from Banca d'Italia statistics department. Save to data/raw/B/eurocoin.csv then run code/scripts/register_eurocoin.py |
| figaro_eu_i_23 | Eurostat SDMX API (naio_10_fcp + figaro_eu_i_23) | HTTP 404 for all tried dataset codes; data is distributed via CIRCABC platform, not standard SDMX API | 2026-05-04T22:10:00Z | Access Eurostat CIRCABC: https://circabc.europa.eu/ui/group/ae8b978b-e7f0-4bb5-bbd1-e7d428af3207 — download the industry-by-industry table (CSV format) for 2021 or later. Save to data/raw/C/figaro_eu_i_23.csv then run code/scripts/register_figaro.py |
| tiva_2023 | OECD Data Explorer SDMX API (OECD.STI.PIE DSD_TIVA_MAINLV) | ECONNREFUSED — OECD SDMX REST endpoint not reachable from this environment | 2026-05-04T22:10:00Z | Browser download from https://data-explorer.oecd.org (TiVA 2023 or 2025 edition, EXGR_DVASH indicator); export CSV. Save to data/raw/C/tiva_2023.csv or tiva_2025.csv then run code/scripts/register_tiva.py |
| itraxx_crossover | IHS Markit / S&P Global creditflow portal | S&P Global returns HTTP 403; IHS Markit DNS not resolving; institutional registration required for data access | 2026-05-04T22:05:00Z | PI decision: (a) obtain institutional Markit subscription, or (b) use ECB SDW EURIBOR-OIS spread (free) as credit-risk proxy per data-engineer-agent fallback note — write new fetcher if (b) chosen |
| eni_wer_2025 | eni.com/assets/documents/ (2025 and 2024 PDF paths) | SSL EOF error on 2025 URLs; HTTP 404 on 2024 fallback paths — URL pattern has changed | 2026-05-04T22:15:00Z | Manual download from https://www.eni.com/en-IT/media/publications/world-energy-review.html (click 24th edition, October 2025). Save as data/raw/D/eni_wer_2025.pdf then run code/scripts/register_eni_wer.py |
| brent_intraday_5m | Yahoo Finance BZ=F (Brent futures) via yfinance | BZ=F ticker timed out; CL=F (WTI) used as proxy — NOT a failure, but a judgment call | 2026-05-04T22:00:00Z | [JUDGMENT CALL — NOT FAILURE] CL=F proxy acquired (13538 rows, Feb 23 – May 4 2026). PI should decide whether WTI (CL=F) is an acceptable proxy for Brent intraday in Defense 3, or whether BZ=F should be retried from a different network/VPN |

## Summary

| Series | Status | File on disk |
|---|---|---|
| Eurocoin | FAILED — manual download required | No |
| FIGARO | FAILED — CIRCABC download required | No |
| TiVA 2023/2025 | FAILED — OECD SDMX not reachable | No |
| ECB CES aggregates | ACQUIRED ✓ | data/raw/F/ecb_ces.csv |
| STOXX 600 daily | ACQUIRED ✓ | data/raw/B/stoxx600_daily.csv |
| iTraxx Crossover | FAILED — PI decision required | No |
| Eni WER 2025 PDF | FAILED — manual download required | No |
| Intraday Brent (CL=F proxy) | ACQUIRED ✓ (proxy) | data/raw/A/brent_intraday_5m.csv |

## Follow-on scoping probes (2026-07-14)

| Series/source | Endpoint | Error | Timestamp | Notes |
|---|---|---|---|---|
| ACP (Panama Canal Authority) statistics/advisories | https://pancanal.com/en/statistics/ | connect ECONNREFUSED 34.66.60.178:443 | 2026-07-14 | Retrievability probe only (no acquisition intended this session). Network-level refusal from agent network — same pattern as the CME Akamai block. Retry via PI network/VPN, or source ACP announcement dates from EIA/USDA secondary quotations. Needed for PAP §6 Panama corroboration check; fallback (detected window + caveat) pre-registered. **SUPERSEDED 2026-07-15: direct curl fetch of the specific ADV35/ADV48 PDF paths succeeded (see `acp_advisory_a35_2023`, `acp_advisory_a48_2023` manifest entries) — the `/en/statistics/` landing page and WebFetch-tool access to the PDF paths both still fail (WebFetch retried 2026-07-15, ECONNREFUSED again), but a plain curl GET on the direct PDF URLs succeeded on this attempt. Root cause of the intermittent block not diagnosed.** |
| Suez Canal Authority navigation statistics | https://www.suezcanal.gov.eg/English/Navigation/Pages/NavigationStatistics.aspx | none — reachable | 2026-07-14 | PROBE OK: portal exists, offers "Yearly Cargo Ton by Direction", ship-type and annual reports. Commodity-level granularity not yet verified. Logged here for symmetry with the failed probe. |

## BAM Object-1 European-benchmark acquisition (2026-07-15, per A1 directed sequence step 1)

| Series/source | Endpoint(s) tried | Error | Timestamp | Notes |
|---|---|---|---|---|
| ICE Low-Sulphur Gasoil (European diesel/gasoil benchmark) | yfinance `QS=F`, `LGO=F`, `ULSD=F`, `GAS.L` | all: HTTP 404 / delisted / no price data | 2026-07-15 | No free reachable ticker found. `HO=F` (NY Harbor Heating Oil) resolves but is the same wrong-side-of-the-Atlantic problem PI already rejected for diesel — not attempted as a substitute. stooq.com symbols `lgo.f`/`qs.f` returned a JS proof-of-work challenge page (not machine-fetchable via documented HTTP GET). No paid feed (Platts/Argus/ICE) attempted — same posture as the flagship's naphtha/urea/ammonia CME block; would require PI-approved paid access. **FAILED — this leg has no acquirable free instrument.** |
| European gas, contemporaneous Feb-2024 (TTF near-month) | yfinance `TTFH24.NYM`, `TTFJ24.NYM`, `TTFK24.NYM` (fixed monthly contracts, same ticker convention as the flagship's `TTFM26.NYM`) | all: HTTP 404 / delisted — Yahoo does not carry expired fixed-month futures contracts | 2026-07-15 | Expected: fixed-month contracts that have since expired are removed from Yahoo's listing, so the flagship's roll-clean method (pick a fixed contract with no in-window expiry) is **not reproducible for a past window** — only currently-listed contracts are fetchable, and no contract is "currently listed" for Feb 2024 from mid-2026. |
| European gas, contemporaneous Feb-2024 — CONTINUOUS front-month fallback | yfinance `TTF=F` | **SUCCEEDED** (not yet committed to manifest — see report to PI) | 2026-07-15 | 61 daily rows 2024-02-01→2024-03-08 covering the onset window; 106 rows 2023-06-01→2023-10-31 covering the fixed baseline. This is the CONTINUOUS series the flagship's own Phase 1 §9 diagnostic warned against (naive continuous front-month over-states event-window moves by ~3.9pp at a contract-boundary date) — no independent check was run here for whether a roll boundary falls inside 2024-02-21+5-sessions; visual inspection shows no obvious jump discontinuity, but that is not a substitute for the flagship's boundary-date diagnostic. Held back from the manifest pending PI ruling (see `results/exploratory/followon_scoping/bam_leg_acquisition_report.md`). |
