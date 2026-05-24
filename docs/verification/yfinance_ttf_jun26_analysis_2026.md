# Provenance: ICE TTF Jun-2026 fixed-contract daily — roll-clean analysis series

- **bibkey**: `yfinance_ttf_jun26_analysis_2026`
- **citation**: Yahoo Finance via yfinance library (2026). ICE Dutch TTF Natural Gas Jun-2026 fixed-contract daily settlement, accessed 2026-05-24.
- **ticker**: `TTFM26.NYM` (Yahoo NYMEX-style notation for ICE TTF Jun-2026 delivery)
- **underlying**: ICE Dutch TTF Natural Gas Calendar Month Futures, June-2026 delivery; expires 2026-05-27 (two business days before delivery-month start)
- **fetch_date**: 2026-05-24
- **snippet**: "Yahoo Finance / yfinance: personal and research use; redistribution restricted"
- **cited_by**: papers/flagship/PHASE1_ACQUISITION.md §9.3 (TTF analysis-series selection); §1.2 sanity table (TTF row); catalog row `flagship_ttf_jun26_daily_analysis`

The TTF Jun-2026 fixed-contract daily series is the **roll-clean analysis
primitive** for the TTF row of the Phase 3 cross-sectional dose-response
design. It replaces the naive continuous front-month series (Yahoo
`TTF=F`, manifest `ttf_daily_yfinance`) as the load-bearing TTF input;
the continuous series is retained as a reference only.

**Why a fixed contract was needed.** The Phase 1 §9 integrity diagnostic
showed that the naive continuous TTF=F series over-states the event-window
log-return by 3.86 pp (naive +45.43% vs fixed-contract +41.57%) because
the ICE TTF Mar-2026 (TTFH26) → Apr-2026 (TTFJ26) front-month switch
falls on **2026-02-27** — exactly the pre-event anchor date used by the
flagship's cross-sectional design. The continuous series chains the
Mar-26 last close to the Apr-26 first close without back-adjusting for
the curve spread, injecting that contango/backwardation gap into the
event-window Δlog.

**Contract selection logic** (per the prompt's "state the logic; do not
assume Jun-26" instruction):

| Symbol | Delivery | Expiry | Expires in window? | Available on Yahoo |
|---|---|---|---|---|
| TTFH26.NYM | Mar-2026 | 2026-02-26 | YES — at pre-anchor | not on Yahoo |
| TTFJ26.NYM | Apr-2026 | 2026-03-27 | YES — mid-window | not on Yahoo |
| TTFK26.NYM | May-2026 | 2026-04-28 | YES — 2 days before window end | not on Yahoo |
| **TTFM26.NYM** | **Jun-2026** | **2026-05-27** | **NO — first qualifying** | **183 rows** |
| TTFN26.NYM | Jul-2026 | 2026-06-29 | NO | 183 rows |
| TTFQ26.NYM | Aug-2026 | 2026-07-30 | NO | 183 rows |

Among contracts that **(a)** cover the dose-response window
2026-02-20 → 2026-04-30 without an in-window expiry AND **(b)** are
available from Yahoo free public data, **Jun-2026 (M26) is the
closest-to-front qualifying contract** — M3 at the event date.

**Deferred-contract sanity check** (cross-check that the +41.57% Δlog
is not an artifact of contract choice):

| Contract | Maturity at event | Event-window Δlog |
|---|---|---|
| TTFM26 (Jun) | M3 | +41.57% |
| TTFN26 (Jul) | M4 | +39.07% |
| TTFQ26 (Aug) | M5 | +36.28% |

The smooth decline in Δlog with maturity (~−2.5 pp per month out) is
the expected pattern for a front-loaded supply shock priced more into
near-dated contracts. This sanity-confirms the +41.57% TTF value as a
genuine economic response, not a data artifact.

**Representativeness trade-off.** TTFM26 is M3 at the event date, not
M1. The flagship's cross-sectional design uses a single Δlog per
commodity (not a full futures curve), so the choice of M3 vs M1
introduces a maturity-premium offset rather than an econometric bias:
the cross-section identifies relative exposure across commodities,
and TTFM26 reflects the same TTF physical underlying for all units.
The −2.5 pp per-month decline observed above bounds the M3-vs-M1
representativeness offset to approximately +5 to +6 pp; the
methodology is documented as Option A in PHASE1_ACQUISITION.md §9.3
and ratified per PI direction.

**License**: Yahoo Finance gratis-not-libre (same posture as the
TTF=F continuous series and other Yahoo-sourced commodities in the
Phase 1 set). Underlying ICE settlement is publicly listed by ICE.
The fetched series is reproducible by re-running
`code/01_acquire/commodities/ttf_jun26.py` from any environment with
Yahoo access.
