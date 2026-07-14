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
| ACP (Panama Canal Authority) statistics/advisories | https://pancanal.com/en/statistics/ | connect ECONNREFUSED 34.66.60.178:443 | 2026-07-14 | Retrievability probe only (no acquisition intended this session). Network-level refusal from agent network — same pattern as the CME Akamai block. Retry via PI network/VPN, or source ACP announcement dates from EIA/USDA secondary quotations. Needed for PAP §6 Panama corroboration check; fallback (detected window + caveat) pre-registered. |
| Suez Canal Authority navigation statistics | https://www.suezcanal.gov.eg/English/Navigation/Pages/NavigationStatistics.aspx | none — reachable | 2026-07-14 | PROBE OK: portal exists, offers "Yearly Cargo Ton by Direction", ship-type and annual reports. Commodity-level granularity not yet verified. Logged here for symmetry with the failed probe. |
