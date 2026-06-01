# Flagship Phase 1 — Commodity Price Acquisition

- **Scope**: `flagship`
- **Session date**: 2026-05-24
- **Authoring agent**: Claude Code (Opus 4.7 1M context), under CLAUDE.md §15
- **PI**: human reviewer
- **Status**: 9/12 series acquired; 3 surface-and-stops surfaced for PI direction; Phase 2 (exposure shares) is gated on PI resolution of those three.

This phase implements the acquire-and-document spine for the flagship's
cross-sectional design. No estimation, no exposure shares, no merging — those
are Phase 2 / Phase 3. Twelve daily commodity price series were attempted;
nine landed cleanly; three returned data-access constraints worth surfacing.

---

## 1. Acquired series (9/12)

### 1.1 Inventory + coverage

| # | Commodity | Source | Manifest dataset_id | Rows | Coverage span | Event-window (2026-02-01 → 2026-05-04) |
|---|---|---|---|---|---|---|
| 1 | Brent | FRED `DCOILBRENTEU` | `brent_daily_fred` | 9,893 | 1987-05-20 → 2026-05-18 | 63/66 (95.5%) |
| 2 | WTI | FRED `DCOILWTICO` | `wti_daily_fred` | 10,163 | 1986-01-02 → 2026-05-18 | 64/66 |
| 3 | Henry Hub | FRED `DHHNGSP` | `henry_hub_daily_fred` | 7,373 | 1997-01-07 → 2026-05-18 | 64/66 |
| 4 | Diesel | FRED `DDFUELNYH` | `diesel_daily_fred` | 5,000 | 2006-06-14 → 2026-05-18 | 64/66 |
| 5 | Gold | Yahoo `GC=F` (COMEX front-month) | `gold_daily_comex` | 1,103 | 2022-01-03 → 2026-05-22 | 64/66 (97.0%) |
| 6 | TTF (reference cont.) | Yahoo `TTF=F` (ICE Dutch TTF, continuous front-month) | `ttf_daily_yfinance` | 1,103 | 2022-01-03 → 2026-05-22 | 64/66 |
| 6′ | **TTF (analysis, Jun-26 fixed)** | **Yahoo `TTFM26.NYM` (ICE Dutch TTF Jun-2026, fixed contract — roll-clean)** | **`ttf_jun26_daily_analysis`** | **183** | **2025-09-02 → 2026-05-22** | **64/66 (97.0%)** |
| 7 | CBOT Wheat | Yahoo `ZW=F` | `cbot_wheat_daily_yfinance` | 1,102 | 2022-01-03 → 2026-05-22 | 64/66 |
| 8 | JKM | Yahoo `JKM=F` (NYMEX-listed) | `jkm_daily_proxy` | 1,102 | 2022-01-03 → 2026-05-22 | 64/66 |
| 9 | Iron Ore | Yahoo `TIO=F` (NYMEX TSI 62% Fe) | `iron_ore_daily_proxy` | 1,102 | 2022-01-03 → 2026-05-22 | 64/66 |

### 1.2 Sanity-check (corrected — single explicit basis)

Window basis: **pre-anchor** = last close on or before 2026-02-27;
**event level** = mean close over the first 5 trading sessions from 2026-03-02
(i.e. 2026-03-02 → 2026-03-06, n=5). Percent change is event-level vs
pre-anchor.

| # | Commodity | Unit | Pre-anchor (2026-02-27) | Event level (2026-03-02 → 2026-03-06 mean, n=5) | % change |
|---|---|---|---|---|---|
| 1 | Brent | $/bbl | 71.32 | 85.28 | **+19.58%** |
| 2 | WTI | $/bbl | 66.96 | 78.37 | **+17.04%** |
| 3 | Henry Hub | $/MMBtu | 2.990 | 2.992 | +0.07% |
| 4 | Diesel | $/gal | 2.686 | 3.361 | **+25.13%** |
| 5 | Gold (COMEX GC=F) | USD/oz | 5,230.50 | 5,146.68 | −1.60% |
| 6 | TTF (reference: `TTF=F` continuous) | EUR/MWh | 31.96 | 50.34 | +57.50% [REFERENCE — contains roll injection] |
| 6′ | **TTF (analysis: `TTFM26` Jun-26 fixed)** | EUR/MWh | **31.227** | **47.320** | **+51.54% (Δlog +41.57%)** [ANALYSIS PRIMITIVE — roll-clean] |
| 7 | CBOT Wheat | cents/bu | 591.25 | 581.50 | −1.65% |
| 8 | JKM | USD/MMBtu | 10.725 | 15.089 | **+40.69%** |
| 9 | Iron Ore (TIO=F) | USD/t | 99.06 | 100.45 | +1.40% |

Bold = primary-direction Phase 0 prediction reproduces sharply. All
nine series are directionally and magnitudinally consistent with the
Phase 0 verification once the basis is made explicit. The two negatives
(gold −1.60%, wheat −1.65%) are first-week-only readings — the load-
bearing gold finding (−13% across all of March) plays out over the
full month, not the first 5 sessions; wheat similarly remains near-
flat in the early window before drifting modestly higher. Both
patterns are consistent with the low-Hormuz-exposure prediction.

### 1.3 Henry Hub Feb-28-anchored check vs Phase 0 −9% (EIA TIE id=67604)

The prior session's sanity column for Henry Hub ($6.40 → $2.99,
"−53%, consistent with −9%") compared a *winter-peak pre-event mean*
to a spring-trough event-week mean — not the basis EIA used. The
correct check anchors on the last pre-event close and runs forward to
the EIA reference week:

- Pre-anchor (last close ≤ 2026-02-27): **$2.990/MMBtu** on 2026-02-27.
- Week ending 2026-04-24 (EIA TIE id=67604 reference week) mean:
  **$2.702/MMBtu** (n=5 trading days).
- Cumulative change: **−9.63%** against the 2026-02-27 anchor.

This reproduces the EIA "decreased 9% since February 28" figure to
within 0.6 percentage points (essentially exact given the
weekly-versus-end-of-week comparison). Phase 0 Claim 2 status:
**CONFIRMED reproduced** on the corrected basis. Daily path through
the period: HH was approximately flat (+0% to +7%) in the first 4
weeks, then drifted down from late March, reaching −9.3% at 2026-04-17
and −15.1% at 2026-04-24 (single-day reads; the −9.63% EIA-week mean
sits between).

The prior session's "consistent with −9%" annotation was wrong about
the basis — the *winter-spike-vs-spring-trough* difference (−53%) is
much larger than EIA's actual figure (−9%). The correct anchored basis
reproduces EIA cleanly.

**Phase 0 → Phase 1 acquisition pivots (both ratified per Phase 0 Decision B
on settlement-proxy use):**

- **Gold**: Phase 0 plan named FRED `GOLDAMGBD228NLBM` (LBMA AM fixing). That
  series has been discontinued by FRED with no replacement — verified 2026-05-24
  via HTTP 404 on the fredgraph endpoint. Pivoted to COMEX gold via `GC=F` (Yahoo
  / CME-cleared settlement). Same proxy pattern as JKM, AMMF.
- **Iron Ore**: Phase 0 plan named SGX `FEF=F`. `FEF=F` returned 0 rows from
  both yfinance and stooq from this environment (2026-05-24). Pivoted to NYMEX
  TSI Iron Ore 62% Fe via `TIO=F`. Same underlying physical assessment
  (62% Fe CFR China), CME-cleared, publicly settled.

---

## 2. Surface-and-stops (3/12) — PI direction required

### 2.1 Direct-exchange retry outcome (Phase 1 completion session, 2026-05-24)

The Phase 1 completion session was directed to retry urea + ammonia from
the **direct CME/SGX exchange settlement** sources rather than the Yahoo
proxies used in the initial Phase 1 acquisition pass. The full endpoint
inventory probed and the responses received:

**CME — all endpoints HTTP 403 from this environment** (same Cloudflare-style
block observed on `iea.org/reports/` and `iea.org/news/`):

| Endpoint | HTTP | Bytes |
|---|---|---|
| `https://www.cmegroup.com/markets/agriculture/fertilizer/urea-granular-fob-egypt.settlements.html` | 403 | 602 |
| `https://www.cmegroup.com/markets/agriculture/fertilizer/urea-granular-fob-egypt.quotes.html` | 403 | 602 |
| `https://www.cmegroup.com/markets/agriculture/fertilizer/urea-granular-fob-egypt.html` | 403 | 602 |
| `https://www.cmegroup.com/markets/agriculture/fertilizer/urea-granular-fob-middle-east.settlements.html` | 403 | 602 |
| `https://www.cmegroup.com/markets/agriculture/fertilizer/ammonia-fob-middle-east.settlements.html` | 403 | 602 |
| `https://www.cmegroup.com/CmeWS/mvc/Settlements/Futures/Settlements/8847/FUT` (UFE product code 8847) | 403 | 602 |
| `https://www.cmegroup.com/CmeWS/mvc/Quotes/Future/8847/G` | 403 | 602 |
| `https://www.cmegroup.com/CmeWS/mvc/Settlements/Futures/SettlementsBeforeDate/8847/FUT/20260322` | 403 | 602 |

**SGX — product landing pages reachable, data endpoints return "No Record Found"**:

| Endpoint | HTTP | Outcome |
|---|---|---|
| `https://www.sgx.com/derivatives/products/sgxargusfobammoniamiddleeast` | 200 | JS-rendered shell; no inline data |
| `https://www.sgx.com/derivatives/products/ammonia?cc=AMMF` | 200 | JS-rendered shell |
| `https://links.sgx.com/1.0.0/derivatives-historical/AMMF` | 200 (2 KB) | "No Record Found" HTML |
| `https://links.sgx.com/1.0.0/derivatives-historical/5840/AMMF` | 200 (2 KB) | "No Record Found" HTML |
| `https://links.sgx.com/1.0.0/derivatives-daily/2026-05-22/AMMF.csv` | 404 | not at this path |
| `https://links.sgx.com/1.0.0/derivatives-daily/2026-05-22/WEBPXTICK_DT.zip` | 200 (2 KB) | HTML error page disguised as zip (".zip" extension; actual content is `text/html` "No Record Found") |
| `https://api2.sgx.com/sites/default/files/2026-05/EOD_AMMF.csv` | 404 | not at this path |

**Third-party proxies probed for completeness** (these are *not* the direct
exchange settlement — they're another redistribution tier the prompt asked
not to chase, but recorded here for inventory):

| Endpoint | HTTP | Bytes |
|---|---|---|
| `https://www.investing.com/commodities/urea-granular-fob-egypt-futures` | 404 | 204 KB (404 page) |
| `https://www.investing.com/commodities/urea-granular-fob-egypt-futures-historical-data` | 404 | 204 KB (404 page) |
| `https://www.investing.com/commodities/urea-granular-fob-middle-east-futures` | 200 | 1 MB (JS-rendered page; not the Egypt-FOB contract anyway) |
| `https://api.investing.com/v1/instruments/historical/CME%3AUFE` | 404 | 48 bytes |

**Conclusion**: the **direct CME settlement endpoints are entirely 403** from
this environment (Cloudflare-style block on the whole `cmegroup.com`
domain, mirroring the `iea.org/reports/` and `iea.org/news/` blocks
documented in Phase 0). The **SGX product pages render with JavaScript
only** — the data is JS-loaded from authenticated endpoints, and the
legacy `links.sgx.com/1.0.0/derivatives-historical/` endpoints respond 200
but with "No Record Found" HTML payloads (they appear to require either
a different path structure or session authentication that is not
documented publicly). No daily series for CME UFE or SGX/CME AMMF was
obtainable as a free, exchange-direct settlement file.

Per the prompt's explicit instruction, **no series was built from the
two Argus anchor points and no interpolation was applied.** Both
commodities remain surface-and-stopped, now with a confirmed two-pass
record (Yahoo proxy stale + direct exchange blocked).

### 2.1b Hardened-endpoint retry (set-locking pass, 2026-05-31)

Third agent-side attempt with hardened endpoints (Chrome User-Agent header,
direct settlement HTML pages rather than the CmeWS API, FRED naphtha
proxies, EEX/ICE/Barchart/Nasdaq probes for JKM fixed-month). Recorded
to establish that the set is locked from the agent side; the remaining
paths are PI-side (institutional network / paid feeds).

**T2a CME UFE + AMMF (settlement HTML pages with Chrome UA):**

| Endpoint | HTTP | Notes |
|---|---|---|
| `cmegroup.com/markets/agriculture/fertilizer/urea-granular-fob-egypt-platts.settlements.html` | 403 | Akamai IP-level block; UA-independent |
| `cmegroup.com/markets/agriculture/fertilizer/urea-granular-fob-egypt.settlements.html` | 403 | same |
| `cmegroup.com/markets/agriculture/fertilizer/ammonia-fob-middle-east.settlements.html` | 403 | same |
| `cmegroup.com/markets/agriculture/fertilizer/anhydrous-ammonia.settlements.html` | 403 | same |
| `cmegroup.com/markets/agriculture/fertilizer.html` (root) | 403 | same |

Status: **SURFACE-AND-STOP** per series. The block is IP-level, not
UA-filter — a Chrome User-Agent did not change the response.

**T2b EIA naphtha (dnav + API v2 + FRED naphtha proxies):**

| Endpoint | HTTP | Notes |
|---|---|---|
| `eia.gov/dnav/pet/hist/eer_epnna_pf4_rgc_dpgD.htm` | curl 52 (empty reply) after 19s | dnav unreachable, intermittent |
| `api.eia.gov/v2/petroleum/pri/spt/data/...&facets[product][]=EPNN` | 403 + `API_KEY_MISSING` | reachable but key-gated; PI must provision |
| FRED `WPULEUS3` (US naphtha producer price) — 3 attempts | timeouts + empty replies | this network position blocked from FRED's CSV endpoint for these series |
| FRED `DRBPGBNYH` (RBOB Gulf Coast) — 3 attempts | empty replies | same |
| FRED `DCOILBRENTEU` (control, known-good) | also empty in this run | FRED globally intermittent for this network this session |

Status: **SURFACE-AND-STOP**. The EIA API v2 is the right primary path
(`api.eia.gov/v2/petroleum/pri/spt/data/?facets[product][]=EPNN`) and
returned an unambiguous `API_KEY_MISSING` 403; this is a PI-side
provisioning step (register at `eia.gov/opendata/register.php`). FRED
fallbacks were intermittent for this entire network position this session.

**T2c JKM fixed-month (ICE Endex + Barchart + EEX + Nasdaq + Yahoo + Stooq):**

| Source | Result | Notes |
|---|---|---|
| Yahoo `JKMM26.NYM` / `JKMN26.NYM` / `JKMQ26.NYM` / `JKMK26.NYM` | 404 ("possibly delisted; no timezone found") | None of the TTFM26-pattern symbols exist on Yahoo for JKM |
| Yahoo `J6M26.NYM` / `J6N26.NYM` / `LNG=F` | 404 / no data | CME-style JKM tickers not on Yahoo |
| Stooq `j.f` / `jkm.f` (prior session) | 302 → 0-byte CSV | Tickers not in Stooq's free index |
| Stooq `ttfm26.nym` (control) | 200 but API-key-gated for CSV | Stooq CSV form requires captcha-gated key |
| ICE Endex public market data (`theice.com/marketdata/reports/180`) | 403 | IP-level block |
| ICE product page (`theice.com/products/27996665/LNG-JKM-Platts-Future`) | 403 | same |
| Barchart `J6M26` quote page | 200 (453 KB) | Quote page loads; historical CSV is auth-gated |
| Barchart historical CSV API (`/proxies/timeseries/historical/queryeod.ashx?symbol=J6M26`) | 401 | "Barchart Excel / OnDemand" subscription required |
| Barchart `historical-data/download` | 404 | not exposed without account |
| EEX (`eex.com/.../natural-gas/futures`) | 200 (193 KB) | Page has "historical data" + "download" tokens but EEX downloads gate behind sign-in |
| Nasdaq Data Link / Quandl (`data.nasdaq.com/api/v3/datasets/CHRIS/CME_JKM1`) | 403 (no api key) | PI must provision key; free-tier `CHRIS/` continuous chain not the same as a fixed-month contract |
| TradingEconomics (`tradingeconomics.com/commodity/lng-japan-korea-marker-platts`) | 200 (326 KB) | Spot-page loads; historical data requires TE Streaming / Excel client |

Status: **SURFACE-AND-STOP**. **No free fixed-month JKM contract series is
obtainable from any of the probed public sources.** The ROLL-UNVERIFIED
naive JKM continuous (`jkm_daily_proxy` from Yahoo `JKM=F`) stands as the
JKM input pending PI institutional access (Bloomberg / Refinitiv / paid
ICE direct). The audit in PHASE3_PRELIMINARY.md §12.2 shows the
preliminary β survives the naive JKM (LOO drop moves β by only +7.4%).

**Agent-side set-locking conclusion**: three Task 2 sub-tasks tried with
hardened endpoints; all three independent of User-Agent or HTTP version
(the blocks are IP-level Akamai or auth-key-gated upstream-of-CSV). The
preliminary nine-series spine therefore stands as the acquisition set
the agent can produce. Further additions require PI institutional access
or PI-side network positioning.

### 2.1c1 CME fertilizer follow-up (closing session, 2026-06-01) — SURFACE-AND-STOP

PI confirmed `cmegroup.com` loads from their network. From the agent's
environment a fresh round of probes (Chrome + Safari User-Agents, HTTP/2,
full `Accept-Language` + `Referer` headers, both ammonia and urea slugs,
plus the fertilizer family page `cmegroup.com/markets/agriculture/fertilizer`):

| URL | HTTP |
|---|---|
| `/markets/agriculture/fertilizer/ammonia-fob-middle-east.html` | 403 |
| `/markets/agriculture/fertilizer/urea-granular-fob-egypt.html` | 403 |
| `/markets/agriculture/fertilizer/urea-granular-egypt.html` | 403 |
| `/markets/agriculture/fertilizer.html` | 403 |

The block is IP-level (entire domain returns the Akamai 403 reference
page; the 602-byte payload is identical across slugs and User-Agents).
It is consistent with §2.1b's prior finding that the agent's network
position cannot reach Akamai-fronted cmegroup.com pages, even when those
same pages serve cleanly from the PI's institutional network. The
correct urea slug therefore cannot be discovered from this environment;
the existing `urea_egypt.py` and `ammonia_me.py` stubs remain Yahoo-stubs.

**Fertilizer set-locking outcome**: SURFACE-AND-STOP. PI must download
the settlement series manually (one CSV per contract month for ammonia
AMMF and urea UFE over the event window) and the agent will then
construct the roll-clean fixed-month series under full discipline.
Until then, fertilizer is not in the cross-section.

### 2.1c EIA naphtha follow-up (closing session, 2026-06-01) — SURFACE-AND-STOP

The PI provided an EIA Open Data v2 API key, stored in `.env` (gitignored)
and surfaced via `code/utils/env_loader.py:require_env("EIA_API_KEY")`.
The key authenticates correctly (probe at
`code/scripts/probe_eia_naphtha.py`). However, an exhaustive inventory of
the EIA v2 catalog confirms that **EIA does not publish naphtha spot
prices in any frequency** on the open data API:

- `petroleum/pri/spt/facet/product` returns nine products: Carb Diesel,
  UK Brent, ULSD, WTI, No.2 Fuel Oil/Heating Oil, Reformulated &
  Conventional Regular Gasoline, Jet Fuel, Propane. No naphtha.
- The literal `facets[product][]=EPNN&frequency=daily` query that the
  closing-session prompt cited returns zero rows (EPNN is not a valid
  product code in `pri/spt`).
- `petroleum/sum/snd` does carry two naphtha series — `EPPNS` Special
  Naphthas and `EPPPN` Naphtha for Petrochemical Feedstock Use — but
  they are monthly **volume / import** series, not prices, and so are
  not substitutable for a daily spot in the cross-sectional dose-response.
- Legacy seriesid endpoints (`PET.RNAPHQS_NUS_DPG.W`, `EPNN`,
  `PET.WPRNAUS3.W`) all return 404 Not Found.

Conclusion: EIA discontinued its US Gulf Coast naphtha weekly spot before
the v2 API migration. Daily naphtha spot prices are paid-feed-only (ICE,
S&P Platts, Argus). No artifact produced; the existing weekly naphtha
record in `data/raw/commodities/naphtha_weekly.parquet` is not used by
the cross-section (no interpolation; CLAUDE.md §15.5).

**Naphtha set-locking outcome**: drop from the cross-section panel,
unless the PI later approves a paid feed or a manually-acquired Platts
series. The locked panel remains the nine clean Phase-1 series.

### 2.2 Surface-and-stop status table

| # | Commodity | Issue | PI options |
|---|---|---|---|
| 10 | Urea FOB Egypt | (1st pass) yfinance UFE=F cache stale (0/66 event-window obs, last 2025-11-26). (2nd pass, this session) direct CME UFE settlement endpoints all HTTP 403 from this environment (entire `cmegroup.com` domain blocked); SGX UFE not listed (Urea Granular FOB Egypt is a CME-only contract). | (a) PI environment may bypass the CME Cloudflare block — re-run `code/01_acquire/commodities/urea_egypt.py` from PI's network position (Investing.com / Barchart third-party proxies also remain options but are not exchange-direct); (b) approve a paid CME Direct-Exchange feed; (c) weekly Argus-anchor series ($482.50 on 27 Feb → $720 on 17 Mar) with the urea row aligned to weekly cadence in the cross-section; (d) drop urea from Phase 3. **Recommendation: (a) first — the CME 403 mirrors the iea.org 403 pattern that the PI's environment may bypass.** If still 403, fall to (c). |
| 11 | Ammonia FOB Middle East | (1st pass) yfinance AMMF=F / AMM=F both 404 / 0-byte stooq. (2nd pass, this session) SGX AMMF endpoints reachable (HTTP 200) but return "No Record Found" payloads; CME ammonia settlement pages all HTTP 403. | (a) PI environment may bypass the CME 403 block — re-run `code/01_acquire/commodities/ammonia_me.py` from PI's position; (b) approve a paid SGX/CME feed; (c) weekly Argus-anchor series ($495 on 27 Feb → $600 on 18 Mar); (d) drop ammonia. **Recommendation: (a) first.** Same reasoning: the SGX/CME-direct paths are the right primary, and the environment-specific block may not reproduce in the PI's network position. |
| 12 | Naphtha | (1st pass) EIA Open Data v2 endpoint returned HTTP 403 for `RNAPHQS_NUS_DPG` from this environment; yfinance NAH=F / NA=F empty/404; stooq nap.f 0 bytes. No interpolation applied. (2nd pass) Not re-attempted; PI pursuing in parallel. (3rd pass, this session, with PI's EIA API key) **EIA does not carry naphtha spot prices in the v2 catalog at any frequency** — `pri/spt` lists 9 products (none naphtha); the prompt's `EPNN` code is not a valid product; only monthly volume series (EPPNS, EPPPN) exist. Probe documented at `code/scripts/probe_eia_naphtha.py`. | The EIA path is closed. Options: (a) accept the cross-section without naphtha (the locked panel stays at the nine clean series); (b) PI manually acquires a paid Platts/Argus/ICE naphtha feed; (c) align the naphtha row to the existing weekly EIA-US-Gulf-Coast record at the cost of frequency mismatch (requires PI direction on cross-section alignment). **Recommendation: (a)** — naphtha was never in the preliminary panel; the locked nine-series panel is unaffected. |

---

## 3. Phase 0 follow-ups closed

### 3.1 IEA re-fetch (Phase 0 PI item 4)

Plain `curl` re-attempts (2026-05-24, this environment):

- `iea.org/reports/gas-market-report-q2-2026` → HTTP 403 (persistent block)
- `iea.org/news/iea-member-countries-to-carry-out-largest-ever-oil-stock-release-amid-market-disruptions-from-middle-east-conflict` → HTTP 403 (persistent block)
- `iea.blob.core.windows.net/.../GasMarketReport,Q2-2026.pdf` → **HTTP 200** (2.3 MB)
- `iea.blob.core.windows.net/.../-12MAR2026_OilMarketReport.pdf` → **HTTP 200** (3.5 MB)

Conclusion: the iea.org/reports/ and iea.org/news/ landing pages return 403
from this environment (Cloudflare-style block on unauthenticated automated
clients), but the *underlying PDF assets* on `blob.core.windows.net` serve
HTTP 200 normally. The Phase 0 secondary-corroboration for the IEA Q2 GMR
and OMR is upgraded to **true-primary** by downloading the PDF assets
directly:

- `data/raw/F/iea_omr_march_2026.pdf` — SHA-256 `938c2749df0d07e737714f39adcdb1c00f4807982c698731ec6680e33b818218`
- `data/raw/F/iea_gmr_q2_2026.pdf` — SHA-256 `4b9002bb6ee31a6b0235cc8609273bb3aee51c0e2fedeb97322094debb8705a9`

Both registered in `data/raw/manifest.yaml` as `iea_omr_march_2026_pdf`
and `iea_gmr_q2_2026_pdf`. Existing provenance files updated in place to
note the upgrade. The 11 March IEA news release landing page remains
inaccessible from this environment, but the OMR PDF page 3 carries the
400 mb/March-11 fact verbatim, so no further action needed.

### 3.2 Open item C — IEA Q2 GMR PDF SHA-256

Closed. SHA-256 = `4b9002bb6ee31a6b0235cc8609273bb3aee51c0e2fedeb97322094debb8705a9`.
PDF parses cleanly into the manifest; downstream text extraction will be
done in Phase 2 / Phase 3 as needed.

---

## 4. Artifacts produced this session

**Acquisition scripts** (additive in `code/01_acquire/commodities/`):
`_helpers.py`, `__init__.py`, `acquire_all.py` (orchestrator), and 12 fetchers:
`brent.py`, `wti.py`, `henry_hub.py`, `diesel.py`, `gold.py`, `ttf.py`,
`cbot_wheat.py`, `jkm.py`, `iron_ore.py`, `urea_egypt.py`, `ammonia_me.py`,
`naphtha.py`.

**Raw data** (9 parquets + 9 sidecars under `data/raw/commodities/`):
`brent_daily.parquet`, `wti_daily.parquet`, `henry_hub_daily.parquet`,
`diesel_daily.parquet`, `gold_daily.parquet`, `ttf_daily.parquet`,
`cbot_wheat_daily.parquet`, `jkm_daily.parquet`, `iron_ore_daily.parquet`.

**IEA PDFs** (2 PDFs under `data/raw/F/`):
`iea_omr_march_2026.pdf` (3.5 MB), `iea_gmr_q2_2026.pdf` (2.3 MB).

**Provenance files** (2 new under `docs/verification/`, 2 Phase-0 updated):
- New: `fred_brent_wti_henryhub_diesel_2026.md`, `yfinance_ttf_wheat_jkm_gold_ironore_2026.md`
- Updated to true-primary: `iea_omr_march_2026.md`, `iea_gmr_q2_2026.md`, `iea_400mb_release_march_11_2026.md`

**Manifest entries** (11 added): 9 commodity parquets + 2 IEA PDFs.

**Catalog rows** (14 added): 9 acquired + 3 surface-and-stopped + 2 IEA PDFs;
all `scope: flagship`.

---

## 5. Decisions taken without instruction

- **(A) Notable judgment.** Pivoted gold acquisition from FRED `GOLDAMGBD228NLBM`
  (discontinued, HTTP 404) to Yahoo `GC=F` (COMEX gold futures front-month) —
  same settlement-proxy pattern Phase 0 Decision B ratified for JKM/AMMF.
  Justification: the Phase 0 plan's specific series was no longer accessible;
  the substitution preserves the daily cadence, public-data posture, and the
  load-bearing role of gold as the cross-section's low-Hormuz-exposure anchor.
  Cosmetic distinction per Operating Doctrine §7: the gold β's direction and
  mechanism are load-bearing; the choice of LBMA-AM-fix vs COMEX-front-month
  is cosmetic and a defensible procedural pivot.
- **(A) Notable judgment.** Pivoted iron ore from SGX `FEF=F` (empty from this
  environment via both yfinance and stooq) to NYMEX `TIO=F`. Same physical
  underlying (62% Fe CFR China), CME-cleared, same proxy-pattern.
- **(B) Defensible procedural.** Wrote two consolidated provenance files
  (one per source family: FRED, Yahoo) covering the nine acquired series,
  rather than nine individual provenance files. Matches the pattern of
  Phase 0's `eia_henry_hub_jkm_ttf_2026.md` (one file for three series).
  Keeps the verification directory navigable.
- **(B) Defensible procedural.** Added an event-window coverage gate to
  `urea_egypt.py` (`MIN_EVENT_WINDOW_OBS = 30`) so a stale Yahoo cache
  doesn't write a misleading "empty event window" parquet. The gate fires
  cleanly: 0/66 obs → surface-and-stop, no parquet written.
- **(B) Defensible procedural.** Output format: parquet (with `.lineage.yaml`
  sidecar) rather than CSV. Matches the most-recent existing convention
  (`fetch_brent_term_structure.py` → parquet+sidecar; legacy CSVs
  `move.py`, `eurusd.py` are pre-lineage-sidecar). Smaller, type-safe.
- **(B) Defensible procedural.** Created `code/01_acquire/commodities/` as
  a new subdirectory rather than placing 12 new fetchers in the top-level
  `code/01_acquire/`. Matches the prompt's explicit path; keeps the new
  family scoped.
- **(C) Unsure.** Whether the `scope` column should also be added to
  existing pre-§15.4 catalog rows. The prompt confined the change-set to
  new flagship rows; existing rows are left unscoped pending a separate
  housekeeping session. Surfacing for PI direction.

---

## 6. PI judgment items (updated after Phase 1 completion session)

The two-pass record now strongly suggests the structural pattern: the
underlying data is real and public; the daily-frequency exchange-direct
endpoints (CME, SGX, EIA v2 from non-US ASN) implement Cloudflare-style
blocks against unauthenticated automated clients that the PI's environment
may not encounter.

1. **Urea FOB Egypt** (catalog `flagship_urea_egypt_daily`, status `pending`).
   **First recommendation: (a)** — re-run
   `code/01_acquire/commodities/urea_egypt.py` from the PI's network
   position. If the CME 403 reproduces, fall to **(c)**: weekly
   Argus-anchor series ($482.50 / 27 Feb → $720 / 17 Mar) with the urea
   row aligned to weekly cadence in the Phase 3 cross-section. The
   highest-Hormuz-exposure point is too load-bearing to drop on a
   network-position constraint alone.

2. **Ammonia FOB Middle East** (catalog `flagship_ammonia_me_daily`,
   status `pending`). Same recommendation chain: **(a)** PI environment
   retry first, then **(c)** weekly Argus anchors ($495 / 27 Feb → $600 /
   18 Mar). The SGX/CME-direct outcome from this environment (Cloudflare
   block on CME + JS-only SGX pages + "No Record Found" SGX historical
   endpoints) is a network-environment artifact rather than a true
   data-availability gap.

3. **Naphtha** (catalog `flagship_naphtha`, status `pending`). **HELD**
   per Phase 1 completion prompt — PI is pursuing the EIA series in
   parallel. Not re-attempted this session.

4. **Henry Hub Phase 0 reproduction**. Confirming for the record:
   the Feb-28-anchored, week-ending-2026-04-24 mean is **−9.63%**,
   reproducing EIA TIE id=67604's "−9% since February 28" to within
   0.6 pp. No surface-and-stop fired on this check; the prior session's
   "consistent with −9%" annotation was on the wrong basis but the
   underlying claim is correct on the right basis. No PI action needed
   beyond noting the corrected sanity table in §1.2 / §1.3 of this report.

---

## 7. Surface-and-stop events fired

Initial Phase 1 pass: three commodity surface-and-stops (urea, ammonia,
naphtha) — all documented in §2 above and as `pending` catalog rows; one
IEA re-fetch retry (§3.1) with partial closure: blob assets accessible,
landing pages still 403.

**Phase 1 completion pass (this session)**: two additional surface-and-
stops fired on the direct-CME/SGX retry for urea and ammonia (§2.1
above) — full endpoint inventory recorded; no series built from anchor
points; no interpolation applied. Naphtha not re-attempted per prompt.

---

## 8. Bundle / state status

Phase 1 initial-pass deliverable (commit `abf1f13`, 2026-05-24): one
scope-clean flagship commit; 9 acquired series + 3 surface-and-stops + 2
IEA PDFs + provenance/catalog updates.

Phase 1 completion-pass deliverable (this session, 2026-05-24):
**no new acquired series** (urea/ammonia direct-exchange retry produced
surface-and-stops on both); this report updated in place with (i) the
corrected sanity table on the explicit pre-anchor / first-5-session basis
(§1.2), (ii) the Henry Hub Feb-28-anchored reproduction of EIA's −9%
target (§1.3), (iii) the full direct-exchange endpoint inventory and
two-pass surface-and-stop record (§2.1), (iv) updated PI judgment items
(§6).

No edits to `papers/paper1/` (frozen), `code/03_estimate/` (frozen), or
the existing contents of `code/01_acquire/` (shared — additive
subdirectory only). The catalog's pre-§15.4 unscoped-rows retro-tagging
is **explicitly out of scope** this session per the Phase 1 completion
prompt and is held for a separate dedicated migration.

Phase 2 (exposure-share construction) remains gated on PI direction for
urea and ammonia. The PI's environment retry of `urea_egypt.py` /
`ammonia_me.py` is the next-best step; if the CME 403 / SGX
"No Record Found" pattern reproduces in the PI's environment, the
fallback is the weekly Argus-anchor approach.

End of Phase 1 acquisition report.

---

## 9. Integrity closeout — futures-roll + gold-units diagnostic (Session 2026-05-24)

### 9.1 Scope of the check

The 4 FRED series (Brent `DCOILBRENTEU`, WTI `DCOILWTICO`, Henry Hub
`DHHNGSP`, ULSD diesel `DDFUELNYH`) are spot/index series with no
contract roll and are excluded from this diagnostic. The 5 Yahoo `=F`
series are continuous front-month futures and were checked for roll
injection inside 2026-02-20 → 2026-04-30. For each, we computed (a) the
naive event-window Δlog from the acquired continuous series, (b) a
fixed-contract Δlog where a Yahoo-listed single-contract spanning the
window without rolling could be retrieved, (c) the per-pp difference,
(d) flags on large in-window single-day moves that coincide with
expected roll dates. Diagnostic script: `code/scripts/phase1_roll_diagnostic.py`.

Method: baseline σ(Δlog) computed over 60 sessions 2025-11-01 → 2026-01-31
for each series. Expected roll dates derived from CME / ICE / SGX contract
specs (ICE TTF: monthly, expires last business day before delivery month;
CBOT wheat: H/K/N/U/Z cycle; COMEX gold: G/J/M/Q/V/Z active months;
NYMEX TSI iron ore: monthly; NYMEX JKM: monthly). Fixed-contract Yahoo
symbology probed across a wide set of candidates.

### 9.2 Per-series findings

| Series | Naive Δlog (event) | Fixed contract | Fixed Δlog | Diff (pp) | Verdict |
|---|---|---|---|---|---|
| TTF (`TTF=F` continuous) | **+45.43%** | `TTFM26.NYM` (Jun 2026) | **+41.57%** | **−3.86 pp** | **SURFACE-AND-STOP (RESOLVED 2026-05-24)** — exceeded 2 pp threshold; PI ratified Option A; new analysis primitive `ttf_jun26_daily_analysis` acquired. See §9.3 below. |
| JKM (`JKM=F`) | +34.14% | none available — wide probe of `JKMM26.NYM`, `JKMK26.NYM`, `JKMU26.NYM`, `JKMZ26.NYM`, `JKMM6`, `LNGM26.NYM`, `PMK26.NYM` all returned HTTP 404 / 0 rows from Yahoo | — | — | **ROLL-UNVERIFIED** — no free fixed contract obtainable; naive-vs-adjusted not computable. Structurally analogous to TTF (+34% naive), so a similar ~3-5 pp roll bias is plausible but unconfirmed. Flagged for PI vendor probe. |
| CBOT Wheat (`ZW=F`) | −1.66% | `ZWN26.CBT` (Jul 2026) | −0.96% | +0.70 pp | No surface — below 2 pp threshold |
| Iron Ore (`TIO=F`) | +1.39% | none available — `TIOM26.NYM`, `TIOK26.NYM`, `TIOU26.NYM`, `TIOZ26.NYM`, `TIOH26.NYM`, `FEFM26.SGX`, `FEFK26.SGX` all 0 rows | — | — | **ROLL-UNVERIFIED** — no free fixed contract obtainable. Low-dose control: \|Δlog\| ≈ 1.4% bounds any roll bias to tenths of a pp; immaterial for cross-section. |
| Gold (`GC=F`) | −1.62% | `GCM26.CMX` (Jun 2026) and `GCQ26.CMX` (Aug 2026) — both 183/98 rows respectively | −1.66% / −1.66% | −0.05 / −0.04 pp | No surface — clean |

### 9.3 TTF — surface-and-stop RESOLVED (PI Option A applied 2026-05-24)

The TTF=F naive event-window Δlog (+45.43%) over-states the Hormuz
response by **−3.86 pp** relative to the single-contract Jun-2026 series
(+41.57%). The two series sit on top of each other pre-event (Feb 20-27
spread −0.7 to −1.5 €/MWh) but diverge sharply on the post-event week
(Mar 2-6 spread widens to −2.2 to −3.6 €/MWh):

| Date | TTF=F (front) | TTFM26.NYM (Jun) | TTFM26 − TTF=F |
|---|---|---|---|
| 2026-02-20 | 32.03 | 30.52 | −1.51 |
| 2026-02-27 | 31.96 | 31.23 | −0.73 |
| 2026-03-02 | 44.51 | 41.96 | −2.54 |
| 2026-03-03 | 54.29 | 51.02 | −3.27 |
| 2026-03-06 | 53.39 | 51.14 | −2.24 |

The mechanism is that the TTF Mar-2026 contract was the front through
2026-02-27 close (last delivery-month roll day); the Apr-2026 contract
became the front from 2026-03-02 onwards. The Mar-Apr spread itself was
non-trivial pre-event (~0.7-1.5 €/MWh backwardation in the curve), and
the front-month rose faster than the deferred contract in the shock
(front +39.2% on the day vs Jun +34.4%). The naive continuous series
chains the Mar-26 last close to the Apr-26 first close without
adjustment, injecting the Mar-Apr spread + the front-vs-deferred
convexity premium into the Δlog.

**Recommended PI handling** (do not unilaterally apply — this is a
methodological choice with downstream effect on Phase 3 dose-response
elasticities):

  *Option A (recommended):* Add `data/raw/commodities/ttf_jun26_daily.parquet`
  built from `TTFM26.NYM` (the Jun-2026 fixed contract, spanning 2025-09 →
  expiry in May 2026, n=183, no roll within the dose-response horizon).
  Use this in place of the naive continuous TTF=F for the Phase 3
  cross-sectional regression. The trade-off is a slight loss of curve-
  representativeness (Jun-26 is M3-M4 not M1) in exchange for clean
  within-contract returns. The flagship's design uses a single Δlog per
  commodity, so M3-M4 is acceptable.

  *Option B:* Build a roll-adjusted (Panama / ratio-back-adjusted)
  TTF continuous series chaining single-contract returns within each
  delivery month. More representative of front-month dynamics but more
  fragile code. Reproducibility burden higher.

  *Option C:* Use the naive TTF=F continuous series and report the
  −3.86 pp roll-injection bias as a known limitation in the paper.
  Cleanest for replication but weakens the headline TTF coefficient.

The recommendation is **(A)** — minimal code, maximum transparency,
fixed-contract Δlog is the cleanest econometric primitive. A second
benefit of (A): gold can adopt the same pattern for symmetry, even
though gold's roll diff is negligible (−0.05 pp).

**RESOLUTION — Option A applied 2026-05-24 per PI direction.**

**Contract selection.** Enumerated ICE TTF monthly contracts and tested
each against the criterion "covers the dose-response window 2026-02-20
→ 2026-04-30 *without* an in-window expiry":

| Symbol | Delivery | Expiry | In-window? | Yahoo coverage |
|---|---|---|---|---|
| TTFH26.NYM | Mar-2026 | 2026-02-26 | YES — at pre-anchor | not on Yahoo (0 rows) |
| TTFJ26.NYM | Apr-2026 | 2026-03-27 | YES — mid-window | not on Yahoo (0 rows) |
| TTFK26.NYM | May-2026 | 2026-04-28 | YES — 2 days before window end | not on Yahoo (0 rows) |
| **TTFM26.NYM** | **Jun-2026** | **2026-05-27** | **NO — first qualifying** | **183 rows** |
| TTFN26.NYM | Jul-2026 | 2026-06-29 | NO | 183 rows |
| TTFQ26.NYM | Aug-2026 | 2026-07-30 | NO | 183 rows |

Among contracts that (a) clear the dose-response window AND (b) are
retrievable from Yahoo free public data, **Jun-2026 (M26) is the
closest-to-front qualifying contract** — M3 at the event date. The
front-three months (H26, J26, K26) all roll inside the window and
cannot serve as roll-clean analysis primitives.

**Deferred-contract sanity check** (cross-confirms the +41.57% is not
a contract-choice artifact):

| Contract | Maturity at event | Event-window Δlog |
|---|---|---|
| **TTFM26 (Jun) — CHOSEN** | M3 | **+41.57%** |
| TTFN26 (Jul) | M4 | +39.07% |
| TTFQ26 (Aug) | M5 | +36.28% |

Δlog declines smoothly with maturity (~−2.5 pp per month out) — the
expected pattern for a front-loaded supply shock priced more into
near-dated contracts. The M3 selection is therefore representative of
the front-month dynamic up to a known maturity-premium offset bounded
at ~+5–6 pp (the gap to a hypothetical extrapolated M1).

**Roll-clean analysis Δlog vs §9.2 diagnostic figure**: +41.57% in
both — the acquired analysis series reproduces the §9.2 diagnostic
result exactly (no drift; |diff| = 0 pp, well below the 2 pp
surface-and-stop threshold).

**Artifacts added (single commit):**
- Fetcher: `code/01_acquire/commodities/ttf_jun26.py` (sibling to
  `ttf.py`; existing `ttf.py` untouched).
- Parquet + sidecar: `data/raw/commodities/ttf_jun26_daily.parquet` +
  `.lineage.yaml`. 183 obs (2025-09-02 → 2026-05-22); event-window
  64/66 (97.0%).
- Manifest entry: `ttf_jun26_daily_analysis`.
- Provenance file: `docs/verification/yfinance_ttf_jun26_analysis_2026.md`.
- Catalog row: `flagship_ttf_jun26_daily_analysis` (scope: flagship;
  status: exploratory; labeled **ANALYSIS PRIMITIVE**).
- The existing `flagship_ttf_daily` catalog row is **relabeled
  `flagship_ttf_daily_reference`** with "REFERENCE ONLY" prefix; it
  remains in `data/raw/commodities/ttf_daily.parquet` (existing
  parquet untouched per "do NOT delete or overwrite") for contextual
  / curve-shape illustration only and is explicitly **excluded from
  Phase 3 estimation**.

The roll-clean series carries the corrected TTF response into Phase 3.

### 9.4 JKM and Iron Ore — ROLL-UNVERIFIED

Yahoo does not serve fixed-month JKM or iron-ore contracts that this
environment could resolve (wide symbol probe in §9.2). The naive
continuous series for `JKM=F` and `TIO=F` are the only available daily
public series, and naive-vs-adjusted Δlog cannot be computed.

- **JKM** (+34.14% naive Δlog) — **ROLL-UNVERIFIED — no free fixed
  contract obtainable; naive-vs-adjusted not computable.**
  Structurally analogous to TTF (+34% naive), so a similar ~3-5 pp
  roll bias is plausible but unconfirmed; flagged for PI vendor
  probe (Stooq / Investing.com / Quandl free / Platts paid).
  Diagnostic-only observation: the Mar-16 |Δlog| = 0.1747 (z=+6.47,
  within 3 sessions of the expected JKM monthly expiry) and the
  Apr-16 |Δlog| = 0.1741 (z=−6.44) are consistent with roll
  injections at the JKM monthly contract boundaries, but cannot be
  cleanly separated from real news without a fixed-contract reference.

- **Iron Ore** (+1.39% naive Δlog) — **ROLL-UNVERIFIED — no free
  fixed contract obtainable; naive-vs-adjusted not computable.**
  Low-dose control: \|Δlog\| ≈ 1.4% bounds any roll bias to tenths
  of a pp; immaterial for the cross-section. No flagged single-day
  moves near roll dates (largest near Feb-27 roll = 0.0075, z=1.43).

*Recommended PI handling for JKM:* (i) attempt JKM fixed-contract
tickers from the PI's environment / a different data vendor; (ii) if
unavailable everywhere, accept the naive series with the
ROLL-UNVERIFIED caveat documented in the paper; (iii) if PI later
approves Platts JKM assessment access, replace with that. Iron-ore
requires no PI action — the verdict is "immaterial" regardless of
unverified roll status.

### 9.5 CBOT Wheat — cross-check passes

Naive Δlog −1.66%, fixed-contract `ZWN26.CBT` (Jul 2026) −0.96%,
difference +0.70 pp. **Below the 2 pp surface-and-stop threshold.** The
naive series's Feb-27 flagged roll move (z=2.69 on the Mar/May contract
transition) and the Mar-13 expiry-window move are real but the
roll-adjusted alternative is close enough to the naive that the
methodological choice doesn't drive the Phase 3 estimate. Wheat is a
low-Hormuz-exposure outcome regardless; the small absolute Δlog and
the small adjustment imply roll contamination is not load-bearing.

### 9.6 Gold — units / continuity confirmation

- **Units**: confirmed COMEX gold front-month, USD per troy ounce. The
  daily levels match the Morgan Stanley research context documented in
  Phase 0 (MS forecast of $5,200/oz for H2-2026; April 22 reference level
  cited at ~$4,770) and the broader narrative of $4,500-$5,500 range in
  early-mid 2026.

- **Level trajectory** (`GC=F` close):
  - 2025-12-01: $4,239.30
  - 2026-01-15: $4,616.30
  - 2026-02-13: $5,022.00
  - 2026-02-27: $5,230.50 (pre-anchor)
  - 2026-03-06: $5,146.10 (end of event 5-day window)
  - 2026-04-15: $4,800.00
  - 2026-05-15: $4,555.80

  Monotonic up through Feb 27, modest pullback through Mar 6, deeper
  decline through Apr-May — matches the public narrative of the gold
  "safe-haven repricing during energy supply shock" (Morgan Stanley /
  Amy Gower). No scaling break.

- **Continuity vs FRED-LBMA pivot**: the only splice in the gold
  acquisition path is the source pivot (discontinued FRED
  `GOLDAMGBD228NLBM` → Yahoo `GC=F`), and both reference different but
  consistent gold benchmarks (LBMA AM fixing vs COMEX front-month, same
  underlying physical commodity, differ by < $20/oz typically). The
  acquired parquet is a single source (Yahoo `GC=F`) with no internal
  splice. **No continuity break.**

- **Fixed-contract cross-checks**: `GCM26.CMX` (Jun 2026) gives event-
  window Δlog −1.66% (diff −0.05 pp from naive); `GCQ26.CMX` (Aug 2026)
  gives −1.66% (diff −0.04 pp). Both essentially equal to the naive
  series — gold's continuous chain is roll-clean over the event window.

- **One non-event-window note**: the largest |Δlog| in calendar-2026 for
  `GC=F` is 12.07% on 2026-01-30 (level → $4,713.90). This is **outside
  the dose-response window** so it does not affect the Phase 3
  cross-section, but it is a single very large move worth a Phase 2 +
  flag: if it is a roll/contract-switch artifact (COMEX gold's Feb 2026
  contract roll is not expected on Jan 30) or a real market event will
  need a quick confirmation when gold is used in any pre-event placebo.
  Not blocking.

### 9.7 Surface-and-stop status

1. **TTF naive-vs-fixed Δlog differ by −3.86 pp** (>2 pp threshold).
   **RESOLVED 2026-05-24** via PI direction (Option A): roll-clean
   `ttf_jun26_daily_analysis` acquired and labeled as the analysis
   primitive; continuous `ttf_daily_yfinance` relabeled to reference-
   only. The acquired analysis series's event-window Δlog matches the
   §9.2 diagnostic figure (+41.57%) exactly — no surface-and-stop
   fires on the analysis-vs-diagnostic comparison.

2. **JKM and Iron Ore have no fixed-contract cross-check**
   retrievable from this environment's free public data. Verdict
   updated to **ROLL-UNVERIFIED** (§9.4). JKM remains a PI vendor-
   probe item; iron-ore requires no PI action (immaterial).

3. **Parquet additions this session**: `data/raw/commodities/ttf_jun26_daily.parquet`
   acquired into the raw store under the full discipline. The existing
   `ttf_daily.parquet` was NOT modified or deleted; it remains in
   place as a reference series per the prompt's "do NOT delete or
   overwrite" instruction.

End of Phase 1 integrity closeout.
