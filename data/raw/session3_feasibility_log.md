# Session 3 — Phase 4 Acquisition Feasibility Log

Written before any fetch attempt. Documents: blueprint reference, PAP use, access path,
cross-check against `../../Data/manifest.json`, `../../Data/source_feasibility_report.md`,
and `../../Data/failed_sources.md`.

Generated: 2026-05-04

---

## Series 1: stoxx600_daily

| Field | Value |
|---|---|
| dataset_id | stoxx600_daily |
| Blueprint ref | §3.3 (LP-IV outcome y_t, equity channel) |
| PAP intended use | S3 specification; horizon grid h=0..40 days |
| Target file | data/raw/B/stoxx600_daily.csv |
| Access path | yfinance `^STOXX` ticker (Yahoo Finance); free, no registration |
| Parent-repo duplicate? | No — `../../Data/source_feasibility_report.md` confirms STOXX 600 not in parent |
| failed_sources.md? | Not listed |
| Status | **ACQUIRED** (commit e0547a1, 2026-05-04) — 1842 rows, 2019-01-02 to 2026-05-01 |

---

## Series 2: brent_intraday_5m

| Field | Value |
|---|---|
| dataset_id | brent_intraday_5m |
| Blueprint ref | §6 Defense 3 (intraday window exclusion-restriction test) |
| PAP intended use | Defense 3 narrow-window test; rolling 60-day window |
| Target file | data/raw/A/brent_intraday_5m.csv |
| Access path | yfinance `BZ=F` interval=5m (free); fallback `CL=F` (WTI proxy) |
| Parent-repo duplicate? | No — parent has DCOILBRENTEU (daily Brent), not 5-min intraday |
| failed_sources.md? | Not listed |
| Status | **ACQUIRED (proxy)** (commit 3acfc35, 2026-05-04) — BZ=F timed out; CL=F (WTI) used as proxy. 13538 rows covering 2026-02-23 to 2026-05-04. PI must decide WTI acceptability for Defense 3. |

---

## Series 3: ecb_ces

| Field | Value |
|---|---|
| dataset_id | ecb_ces |
| Blueprint ref | §5 (welfare/expectations controls, Block F) |
| PAP intended use | 1-year-ahead inflation expectations and major-purchase intentions; Block F welfare controls |
| Target file | data/raw/F/ecb_ces.csv |
| Access path | ECB SDW REST API (free, no registration) |
| Parent-repo duplicate? | No — `../../Data/source_feasibility_report.md` confirms ECB CES not in parent |
| failed_sources.md? | Not listed |
| Status | **ACQUIRED** (commit 91ce5d3, 2026-05-04) — 69 MB, full CES dataset (narrow series key returned 404) |

---

## Series 4: eurocoin

| Field | Value |
|---|---|
| dataset_id | eurocoin |
| Blueprint ref | §4 appendix (monthly activity proxy, sensitivity cross-check) |
| PAP intended use | Appendix monthly activity proxy; robustness cross-check for Block B |
| Target file | data/raw/B/eurocoin.csv |
| Access path | (a) Banca d'Italia CSV — bancaditalia.it; (b) CEPR portal — eurocoin.cepr.org |
| Parent-repo duplicate? | No — not in parent manifest |
| failed_sources.md? | Not listed |
| Network reachability | Banca d'Italia: DNS failure from sandbox; CEPR: HTTP 521 (Cloudflare) |
| Status | **FAILED** — manual download required. URL: https://eurocoin.cepr.org (registration may be required). Save to data/raw/B/eurocoin.csv then run code/01_acquire/register_eurocoin.py |

---

## Series 5: itraxx_crossover

| Field | Value |
|---|---|
| dataset_id | itraxx_crossover |
| Blueprint ref | §3 control vector W_t (credit risk proxy) |
| PAP intended use | Control variable W_t (credit risk, replaces sovereign CDS in LP-IV) |
| Target file | data/raw/B/itraxx_crossover.csv |
| Access path | IHS Markit creditflow portal; S&P Global market intelligence |
| Parent-repo duplicate? | No — not in parent manifest |
| failed_sources.md? | Not listed (ecb_inflation_tracker_page listed, not iTraxx) |
| Network reachability | S&P Global: HTTP 403; IHS Markit: DNS failure |
| Fallback | ECB SDW EURIBOR-OIS spread (free) — data-engineer-agent fallback note |
| Status | **FAILED — PI decision required.** Options: (a) institutional Markit subscription, (b) ECB SDW EURIBOR-OIS proxy. If (b): run code/01_acquire/fetch_euribor_ois.py (not yet written) |

---

## Series 6: figaro_eu_i_23

| Field | Value |
|---|---|
| dataset_id | figaro_eu_i_23 |
| Blueprint ref | §4–§5 Block C (network IO analysis, European value-chain exposure weights) |
| PAP intended use | Industry-by-industry supply-use tables; Leontief inversion for ω_ij weights |
| Target file | data/raw/C/figaro_eu_i_23.csv |
| Access path | (a) Eurostat SDMX API (dataset: naio_10_fcp); (b) Eurostat CIRCABC platform |
| Parent-repo duplicate? | No — parent has OECD ICIO 2025 and ADB MRIO, not Eurostat FIGARO |
| failed_sources.md? | Not listed |
| Network reachability | Eurostat SDMX API: all tried dataset codes return 404; data distributed via CIRCABC |
| Status | **FAILED** — manual CIRCABC download required. URL: https://circabc.europa.eu/ui/group/ae8b978b-e7f0-4bb5-bbd1-e7d428af3207 (industry-by-industry table, 2021+). Save to data/raw/C/figaro_eu_i_23.csv then run code/01_acquire/register_figaro.py |

---

## Series 7: tiva_2023

| Field | Value |
|---|---|
| dataset_id | tiva_2023 |
| Blueprint ref | §4 Block C (trade-in-value-added decomposition for exposure weights) |
| PAP intended use | EXGR_DVASH indicator; cross-check FIGARO exposure weights |
| Target file | data/raw/C/tiva_2023.csv |
| Access path | OECD Data Explorer SDMX API (DSD_TIVA_MAINLV) |
| Parent-repo duplicate? | No — parent has OECD ICIO 2025 (different dataset: inter-country IO, not TiVA) |
| failed_sources.md? | Not listed |
| Network reachability | OECD SDMX REST endpoint: ECONNREFUSED from sandbox |
| Status | **FAILED** — browser download required. URL: https://data-explorer.oecd.org (TiVA 2023 or 2025 edition, EXGR_DVASH). Save to data/raw/C/tiva_2023.csv then run code/01_acquire/register_tiva.py |

---

## Series 8: eni_wer_2025

| Field | Value |
|---|---|
| dataset_id | eni_wer_2025 |
| Blueprint ref | §3 Block D (global oil tanker demand parameters; energy balance by region) |
| PAP intended use | Sectoral calibration parameters for Block D; tanker demand elasticity |
| Target file | data/raw/D/eni_wer_2025.pdf |
| Access path | eni.com publications — direct PDF URL |
| Parent-repo duplicate? | No — not in parent manifest |
| failed_sources.md? | Not listed |
| Network reachability | 2025 URLs: SSL EOF; 2024 fallback: HTTP 404 |
| Status | **FAILED** — manual download required. URL: https://www.eni.com/en-IT/media/publications/world-energy-review.html (24th edition, October 2025). Save as data/raw/D/eni_wer_2025.pdf then run code/01_acquire/register_eni_wer.py |

---

## Pre-existing Manifest Entries — Duplicate Audit

**CRITICAL:** 4 pre-existing entries in `data/raw/manifest.yaml` duplicate parent-repo data.
Per CLAUDE.md §7, inherited data must NOT appear in this-repo manifest. Flagged for PI decision.

| manifest.yaml entry | tag | Parent dataset_id | Duplicate? |
|---|---|---|---|
| data/raw/A/ovx_index.csv | ovx_index | fred_ovx | **YES — PI must resolve** |
| data/raw/A/brent_daily.csv | brent_daily | fred_brent_dcoilbrenteu | **YES — PI must resolve** |
| data/raw/A/vix_index.csv | vix_index | fred_vix | **YES — PI must resolve** |
| data/raw/B/hicp_ea_cp00.csv | hicp_flash | eurostat_hicp_prc_hicp_manr | **YES — PI must resolve** |

Also note: all 4 use `tag:` field instead of `dataset_id:` — schema violation.
Files are untracked on disk (not committed to git).

Resolution options for PI:
- (a) Remove the 4 entries from manifest.yaml; reference by `parent_dataset_id` in estimation code
- (b) Retain as explicit copies with schema corrected (`tag:` → `dataset_id:`, add `parent_repo_equivalent_id_if_any:`)
