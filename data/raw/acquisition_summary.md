# Session 3 — Phase 4 Acquisition Summary

Generated: 2026-05-04. All 8 GAP series targeted per blueprint_map.md.
Inherited data from `../../Data/raw/` is out of scope — this table covers
only data this repo fetches.

## Acquisition Results

| # | dataset_id | blueprint_ref | status | file | size | rows | notes |
|---|---|---|---|---|---|---|---|
| 1 | stoxx600_daily | §3.3 S3 outcome y_t | **ACQUIRED** | data/raw/B/stoxx600_daily.csv | 165 KB | 1842 | ^STOXX via yfinance; 2019-01-03 to 2026-05-04 |
| 2 | brent_intraday_5m | §6 Defense 3 | **ACQUIRED (proxy)** | data/raw/A/brent_intraday_5m.csv | 1.3 MB | 13538 | BZ=F timed out; CL=F (WTI) used. **PI decision required** on WTI acceptability |
| 3 | ecb_ces | §5 Block F controls | **ACQUIRED** | data/raw/F/ecb_ces.csv | 69 MB | full | ECB SDW API; narrow series key 404 → full CES dataset |
| 4 | eurocoin | §4 appendix | **FAILED** | — | — | — | DNS + Cloudflare 521; manual download from eurocoin.cepr.org |
| 5 | itraxx_crossover | §3 W_t control | **FAILED — PI decision** | — | — | — | Markit DNS + S&P 403; PI chooses Markit subscription or ECB EURIBOR-OIS proxy |
| 6 | figaro_eu_i_23 | §4–§5 Block C | **FAILED** | — | — | — | SDMX API 404; FIGARO via CIRCABC only; manual download required |
| 7 | tiva_2023 | §4 Block C | **FAILED** | — | — | — | OECD SDMX ECONNREFUSED; browser download from data-explorer.oecd.org |
| 8 | eni_wer_2025 | §3 Block D | **FAILED** | — | — | — | SSL EOF on 2025 URLs; 404 on 2024 fallback; manual download from eni.com |

**Acquired:** 3 of 8 (stoxx600_daily, brent_intraday_5m proxy, ecb_ces)
**Failed — manual required:** 4 (eurocoin, figaro, tiva, eni_wer)
**Failed — PI decision required:** 1 (itraxx_crossover)

Total acquired bytes: ~70.5 MB (stoxx600_daily 165 KB + brent_intraday 1.3 MB + ecb_ces 69 MB)

## Scripts per Series (code/01_acquire/)

| series | fetch script | register script | validate script |
|---|---|---|---|
| stoxx600_daily | stoxx600.py | register_stoxx600.py | validate_stoxx600.py ✓ |
| brent_intraday_5m | brent_intraday.py | register_brent_intraday.py | validate_brent_intraday.py ✓ |
| ecb_ces | ecb_ces.py | register_ecb_ces.py | validate_ecb_ces.py ✓ |
| eurocoin | eurocoin.py (fails) | register_eurocoin.py | validate_eurocoin.py |
| itraxx_crossover | itraxx.py (fails) | register_itraxx.py | validate_itraxx.py |
| figaro_eu_i_23 | figaro.py (fails) | register_figaro.py | validate_figaro.py |
| tiva_2023/2025 | tiva.py (fails) | register_tiva.py | validate_tiva.py |
| eni_wer_2025 | eni_wer.py (fails) | register_eni_wer.py | validate_eni_wer.py |

✓ = validate script passes on currently-acquired file

## Manual Download Instructions

### eurocoin
1. Go to https://eurocoin.cepr.org (registration may be required)
2. Download the monthly Eurocoin index CSV
3. Save to `data/raw/B/eurocoin.csv`
4. `python3 code/01_acquire/validate_eurocoin.py`
5. `python3 code/01_acquire/register_eurocoin.py`
6. `git add data/raw/B/eurocoin.csv data/raw/manifest.yaml && git commit`

### FIGARO (figaro_eu_i_23)
1. Go to https://circabc.europa.eu/ui/group/ae8b978b-e7f0-4bb5-bbd1-e7d428af3207
2. Download industry-by-industry table (CSV format) for 2021 or later
3. Save to `data/raw/C/figaro_eu_i_23.csv`
4. `python3 code/01_acquire/validate_figaro.py`
5. `python3 code/01_acquire/register_figaro.py`
6. `git add data/raw/C/figaro_eu_i_23.csv data/raw/manifest.yaml && git commit`

### TiVA (tiva_2023 or tiva_2025)
1. Go to https://data-explorer.oecd.org
2. Search for TiVA (2023 or 2025 edition), EXGR_DVASH indicator
3. Export as CSV
4. Save to `data/raw/C/tiva_2025.csv` (preferred) or `tiva_2023.csv`
5. `python3 code/01_acquire/validate_tiva.py`
6. `python3 code/01_acquire/register_tiva.py`
7. `git add data/raw/C/tiva_*.csv data/raw/manifest.yaml && git commit`

### Eni WER 2025 (eni_wer_2025)
1. Go to https://www.eni.com/en-IT/media/publications/world-energy-review.html
2. Click "24th edition, October 2025" and download PDF
3. Save as `data/raw/D/eni_wer_2025.pdf`
4. `python3 code/01_acquire/validate_eni_wer.py`
5. `python3 code/01_acquire/register_eni_wer.py`
6. `git add data/raw/D/eni_wer_2025.pdf data/raw/manifest.yaml && git commit`

### iTraxx Crossover (PI decision required)
Option A — Markit subscription:
1. Obtain institutional IHS Markit subscription
2. Download iTraxx Crossover 5Y daily history to CSV
3. Save to `data/raw/B/itraxx_crossover.csv`
4. `python3 code/01_acquire/validate_itraxx.py`
5. `python3 code/01_acquire/register_itraxx.py`

Option B — ECB EURIBOR-OIS proxy:
1. Download EURIBOR-OIS spread from ECB SDW (see data-engineer-agent fallback note)
2. Save to `data/raw/B/itraxx_crossover.csv` with date + spread columns
3. Add `[INHERITED-LIMITATION]` note documenting the substitution
4. Run validate and register scripts as above

## CRITICAL — Pre-existing Manifest Duplicate Audit

The 4 pre-existing entries in `data/raw/manifest.yaml` (ovx_index, brent_daily,
vix_index, hicp_ea_cp00) all duplicate parent-repo data in `../../Data/manifest.json`.
Per CLAUDE.md §7 these must NOT appear in this-repo manifest.

**Status: Flagged for PI resolution. Not auto-resolved.**

| entry | tag | parent_dataset_id | resolution_options |
|---|---|---|---|
| data/raw/A/ovx_index.csv | ovx_index | fred_ovx | Remove entry; reference by parent_dataset_id |
| data/raw/A/brent_daily.csv | brent_daily | fred_brent_dcoilbrenteu | Remove entry; reference by parent_dataset_id |
| data/raw/A/vix_index.csv | vix_index | fred_vix | Remove entry; reference by parent_dataset_id |
| data/raw/B/hicp_ea_cp00.csv | hicp_flash | eurostat_hicp_prc_hicp_manr | Remove entry; reference by parent_dataset_id |

All 4 also use `tag:` field instead of `dataset_id:` — schema violation.
Files are untracked on disk (not committed to git).
