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

| # | Commodity | Source | Manifest dataset_id | Rows | Event-window coverage | Sanity-check |
|---|---|---|---|---|---|---|
| 1 | Brent | FRED `DCOILBRENTEU` | `brent_daily_fred` | 9,893 | 63/66 (95.5%) | pre $69.94 → ev-week $85.28 |
| 2 | WTI | FRED `DCOILWTICO` | `wti_daily_fred` | 10,163 | 64/66 | pre $63.31 → ev-week $78.37 |
| 3 | Henry Hub | FRED `DHHNGSP` | `henry_hub_daily_fred` | 7,373 | 64/66 | pre $6.40 → ev-week $2.99 (post-winter-spike fall consistent with Phase 0 Claim 2) |
| 4 | Diesel | FRED `DDFUELNYH` | `diesel_daily_fred` | 5,000 | 64/66 | pre $2.44 → ev-week $3.36 |
| 5 | Gold | Yahoo `GC=F` (COMEX) | `gold_daily_comex` | 1,103 | 64/66 (97.0%) | pre $4,979 → ev-week $5,147 |
| 6 | TTF | Yahoo `TTF=F` | `ttf_daily_yfinance` | 1,103 | 64/66 | pre €34.56 → ev-week €50.34 |
| 7 | CBOT Wheat | Yahoo `ZW=F` | `cbot_wheat_daily_yfinance` | 1,102 | 64/66 | pre 539¢ → ev-week 581¢ |
| 8 | JKM | Yahoo `JKM=F` | `jkm_daily_proxy` | 1,102 | 64/66 | pre $10.93 → ev-week $15.09 |
| 9 | Iron Ore | Yahoo `TIO=F` (NYMEX TSI) | `iron_ore_daily_proxy` | 1,102 | 64/66 | pre $102.47 → ev-week $100.45 |

All nine pass sanity-check against Phase 0 verification: signs, magnitudes,
and direction match expectations.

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

| # | Commodity | Issue | PI options |
|---|---|---|---|
| 10 | Urea FOB Egypt | yfinance UFE=F has a stale cache: 0/66 event-window obs (last available date in fetched series 2025-11-26). Public Yahoo coverage of CME UFE has effectively stopped updating. No free CME UFE settlement bulk-download endpoint. | (a) approve a paid CME Direct-Exchange feed; (b) substitute weekly Argus-anchor-point series using the Phase 0 anchors ($482.50 on 27 Feb → $720 on 17 Mar per `docs/verification/argus_urea_egypt_feb27_mar17_2026.md`) and align the urea row of the cross-section to weekly cadence; (c) drop urea from the daily Phase 3 cross-section and use the Argus anchor-points only for a cross-event illustration. **Recommendation: (b)** — weekly-anchored urea preserves the highest-Hormuz-exposure point in the cross-section without paid data, at the cost of a one-row mixed-frequency alignment that the design can accommodate. |
| 11 | Ammonia FOB Middle East | No free SGX AMMF / CME AMM daily proxy reachable from this environment (yfinance `AMMF=F` 404; yfinance `AMM=F` 404; stooq `ammf.f` 0 bytes). | Same three options as urea: (a) paid SGX/CME feed; (b) weekly Argus-anchor ($495 on 27 Feb → $600 on 18 Mar per `docs/verification/argus_ammonia_me_feb27_mar18_2026.md`); (c) drop ammonia. **Recommendation: (b)** — same reasoning as urea. Ammonia is the *highest-Hormuz-exposure* commodity in the cross-section after urea (IFPRI 29% / AFBF 30% Gulf export share); losing it would meaningfully reduce the cross-section's discriminating power. |
| 12 | Naphtha | EIA Open Data v2 endpoint returned HTTP 403 for `RNAPHQS_NUS_DPG` (US Gulf Coast naphtha weekly spot) from this environment. yfinance `NAH=F` / `NA=F` both empty/404. stooq `nap.f` 0 bytes. **No interpolation was applied** per the prompt's hard rule. | (a) different EIA spot series ID — `EER_EPNAP_PF4_RGC_DPG` is the more recent EIA naming, or registering for an EIA API key (the v2 endpoint may require it from non-US ASNs); (b) accept weekly cadence for naphtha row of the cross-section; (c) drop naphtha. **Recommendation: (a) then (b)** — the EIA series exists publicly; the 403 is a network-position issue not a paywall. The PI's environment will likely retrieve it cleanly. If still 403, the IEA OMR PDF documents naphtha as one of the two largest LPG/naphtha export-volume hits (1.2 mb/d) so it is load-bearing for the design's interpretation. |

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

## 6. PI judgment items (3 — all surface-and-stop resolutions)

1. **Urea FOB Egypt** (catalog `flagship_urea_egypt_daily`, status `pending`).
   Recommend option (b): weekly Argus-anchor series using the existing Phase 0
   anchor points; align the urea row of the cross-section to weekly cadence.
   Best preserves the highest-Hormuz-exposure point in the design without
   paid data.

2. **Ammonia FOB Middle East** (catalog `flagship_ammonia_me_daily`, status
   `pending`). Recommend option (b): weekly Argus-anchor series. Same
   reasoning as urea — ammonia is the second-highest Hormuz-exposure
   commodity in the cross-section and dropping it materially reduces the
   design's discriminating power.

3. **Naphtha** (catalog `flagship_naphtha`, status `pending`). Recommend
   option (a) first: the PI's environment will likely retrieve `RNAPHQS_NUS_DPG`
   from EIA cleanly (the 403 here is network-position, not paywall). If
   still 403, fall through to option (b): accept weekly cadence for the
   naphtha row of the cross-section.

The three surface-and-stops share a structural pattern: the underlying
data is real and public, but the *free daily endpoint* is not retrievable
from this environment. The PI's environment may behave differently.

---

## 7. Surface-and-stop events fired

Three (all documented in §2 above and as `pending` catalog rows). One
explicit re-fetch retry (§3.1) — partial closure: blob assets accessible,
landing pages still 403.

---

## 8. Bundle / state status

Phase 1 deliverable is one scope-clean flagship commit. No edits to
`papers/paper1/` (frozen), `code/03_estimate/` (frozen), or the existing
contents of `code/01_acquire/` (shared — additive subdirectory only). The
existing `papers/flagship/PI_ONBOARDING_SUPPLEMENT.md` is untracked and
not touched this session; surfaced per CLAUDE.md §14.

Phase 2 (exposure-share construction) is gated on PI direction for the
three surface-and-stopped series — particularly urea and ammonia, the
highest-Hormuz-exposure commodities in the cross-section.

End of Phase 1 acquisition report.
