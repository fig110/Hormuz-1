# Data provenance — flagship replication package

Every data series in this package traces to a fetchable primary source (FRED ID /
Yahoo ticker / dated institutional document). Machine-readable hash record:
`MANIFEST.tsv` (dest · source-in-repo · kind · sha256). This document maps each
series to its **primary source**. Nothing entered from memory; the package was
assembled by `code/scripts/build_flagship_replication.py`, which verified
`sha256(copy)==sha256(source)` for all 62 files and never edited an original.

## Price / index series (`data/`)

| series (file) | primary source | note |
|---|---|---|
| Brent (`raw/commodities/brent_daily.parquet`) | FRED **DCOILBRENTEU** | public-domain, EIA via FRED |
| WTI (`…/wti_daily.parquet`) | FRED **DCOILWTICO** | " |
| ULSD diesel (`…/diesel_daily.parquet`) | FRED **DDFUELNYH** | " |
| Henry Hub gas (`…/henry_hub_daily.parquet`) | FRED **DHHNGSP** | " |
| TTF Jun-26 (`…/ttf_jun26_daily.parquet`) | Yahoo **TTFM26.NYM** | roll-clean European LNG; vendor gratis-not-libre |
| JKM (`…/jkm_daily.parquet`) | Yahoo **JKM=F** | Asian LNG; **ROLL-UNVERIFIED** (flagged throughout the paper) |
| CBOT wheat (`…/cbot_wheat_daily.parquet`) | Yahoo **ZW=F** | zero-exposure control |
| Iron ore (`…/iron_ore_daily.parquet`) | Yahoo **TIO=F** | NYMEX TSI 62% Fe; zero-exposure control |
| COMEX gold (`…/gold_daily.parquet`) | Yahoo **GC=F** | front-month |
| USD/JPY (`raw/fx/fx_jpy_usd_fred.parquet`) | FRED **DEXJPUS** | FRB H.10, public domain |
| USD/EUR (`…/fx_usd_eur_fred.parquet`) | FRED **DEXUSEU** | " |
| USD/CAD (`…/fx_cad_usd_fred.parquet`) | FRED **DEXCAUS** | " |
| USD/GBP, USD/CHF, USD/AUD | FRED **DEXUSUK / DEXSZUS / DEXUSAL** | " |
| Brent term structure (`raw/brent_term_structure_daily.parquet`) | Yahoo **BZ=F / BZN26.NYM** | M1/M3 |
| WTI term structure (`…/wti_term_structure_daily.parquet`) | Yahoo **CL=F / CLN26.NYM** | M1/M3 |
| TTF term structure (`…/ttf_term_structure_daily.parquet`) | Yahoo **TTFM26 / TTFN26.NYM** | M3/M4 |
| Transit-collapse intensity Xₜ (`data/processed/transit_collapse_intensity_daily.parquet`) | **PortWatch** AIS tanker counts (IMF/World Bank), constructed as Xₜ=−log(nₜ/n̄) | construction code `code/02_impute/transit_intensity/construct_X.py`; re-running the construction needs the inherited PortWatch feed — Xₜ is provided here as the committed processed input |

## Exposure shares s_c (Table 2)

Anchored to primary institutional figures where available — **IEA Oil Market
Report (March 2026)**, **Kiel Policy Brief 206**, **IFPRI** — and otherwise set
by construction (six of nine are defensible-by-construction). The committed share
table is `code/08_cross_commodity/outputs/exposure_shares_real.csv`; the basis /
citation for each value is in that file's `basis` column and Section 2 of the paper.

## Event basis (cited institutional documents)

- **IEA Oil Market Report, 12 March 2026** — "largest supply disruption in the
  history of the global oil market."
- **IEA emergency 400 mb release, 11 March 2026** (coordinated stock release).
- **Closure, 28 February 2026** — corroborated by contemporaneous reporting
  (see the paper's `docs/verification/hormuz_closure_feb28_2026.md`).

## Access caveats (honest)

- **JKM is ROLL-UNVERIFIED** (naive Yahoo continuous front-month; the paper flags
  the ~3–5 pp roll caveat and shows dropping JKM moves β by only ~7.4%).
- Yahoo vendor feeds are **gratis-not-libre**: redistribution is restricted;
  replicators re-fetch from Yahoo themselves. FRED series are public domain.
- All hashes: `MANIFEST.tsv`.

## Digit-exact FRED re-pull — CONFIRMED 2026-07-13

Every FRED-sourced series was re-pulled from the keyed FRED API
(`api.stlouisfed.org/fred/series/observations`) on **2026-07-13** and compared
digit-exact against the committed values, applying the paper's event-window logic
(pre-anchor = last close ≤ 2026-02-27; event mean = mean close 2026-03-02..03-06).
Verification script: `code/scripts/verify_fred_repull.py` (API key read from env,
never stored). **Result: ALL MATCH** — every pre-anchor level, every individual
event-window observation, every 5-session event mean, and every `dlog` reproduced
to full stored precision.

| FRED series | Paper role | pre-anchor | event mean | verdict |
|---|---|---|---|---|
| DCOILBRENTEU | Brent (Δlog +0.17879 ≈ +17.9%) | 71.32 | 85.282 | MATCH |
| DCOILWTICO | WTI (Δlog +0.15732) | 66.96 | 78.368 | MATCH |
| DDFUELNYH | Diesel NYH (Δlog +0.22419) | 2.686 | 3.361 | MATCH |
| DHHNGSP | Henry Hub (Δlog +0.00067, ~zero) | 2.99 | 2.992 | MATCH |
| DEXCAUS | CAD/USD (FX placebo) | 1.3632 | 1.3664 | MATCH |
| DEXUSEU | USD/EUR (FX placebo) | 1.1822 | 1.16246 | MATCH |
| DEXJPUS | JPY/USD (FX placebo) | 156.05 | 157.464 | MATCH |

Out of scope for a FRED re-pull (documented above): TTF, JKM, wheat, iron ore, and
**gold** are Yahoo-sourced; **r = 4.30%/y** in the structural calibration is a
literature constant (`code/09_structural/model.py`), not a FRED series.
