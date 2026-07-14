# BAM Object-1 (onset window) data-coverage check — SURFACE, before assembly

**Session:** 2026-07-15, immediately following A1 v2 sign-off (commit `64d8e49`,
sign-off recorded). Read-only check of `code/scripts/inspect_bam_onset_coverage.py`
before writing any BAM estimation/assembly script. Result: **two problems found;
assembly HALTED pending PI ruling. No fabrication, no substitution attempted.**

## Problem 1 — `ttf_jun26` cannot serve as the BAM European-gas exposed leg

The committed `ttf_jun26_daily.parquet` covers **2025-09-02 → 2026-05-22 only**
(measured). It is a fixed-maturity Jun-2026 forward contract constructed specifically
for the flagship's 2026 Hormuz analysis — it did not exist as a traded instrument on
2024-02-21, so it has **zero rows** anywhere near the BAM onset window. Using it for
BAM would require either (a) sourcing a *different*, contemporaneously-traded TTF
front-month/near-month series for Feb 2024, which is new data acquisition, not yet
authorized for BAM under A1 (A1.6 bars freight-rate acquisition but is silent on this
case — TTF is a price series, not freight, so the bar is unclear and I am not
resolving that ambiguity myself), or (b) dropping TTF from BAM's exposed leg, leaving
diesel as the sole exposed commodity (n_exposed = 1).

## Problem 2 — the committed `diesel` series is a US domestic benchmark, not European

Per the flagship's own committed exposure-shares documentation
(`code/08_cross_commodity/exposure_shares_real.py:64`): `diesel_daily_fred` is
**NY Harbor ULSD** — a US East Coast benchmark, already flagged there as
defensible-by-construction with no primary Hormuz-share anchor. A1.4's routing-geography
logic for BAM is explicitly the **Asia/Middle-East → Europe** lane; NY Harbor ULSD prices
a US Atlantic-basin delivery point and has no obvious BAM-routing exposure argument of
its own. Using it as BAM's "European diesel" leg would silently import a mismatch between
the exposure-set label in A1.4 and the actual instrument.

## What this means for A1 as signed

A1.4 named "European diesel/refined products" and "TTF European gas" as the two exposed
commodities. As currently sourced from committed data, **neither instrument is what the
amendment describes.** Proceeding to assemble Object 1 with the committed diesel/TTF
series would either (a) silently substitute a mislabeled or non-existent series — the
exact failure mode CLAUDE.md §2(b) exists to prevent — or (b) reduce the BAM onset-window
exposed leg to zero or one commodity, which changes the design's power/interpretation
in a way A1 did not disclose.

**No action taken beyond this write-up.** HALTING for PI ruling on:
1. Is NY Harbor ULSD an acceptable BAM-exposed proxy (with the mismatch disclosed as a
   limitation), or must a genuine European diesel/gasoil benchmark (e.g., ICE Gasoil,
   Rotterdam barges) be newly acquired first?
2. Is a contemporaneous (Feb-2024-covering) European gas series in scope for BAM
   acquisition now, or does A1.6's "no freight-rate acquisition" bar extend to this?
3. If neither is resolved quickly, should A1's exposed leg for the Object-1 assay be
   provisionally narrowed to whichever series is both available and defensibly labeled,
   with the narrowing logged as an amendment (not a silent substitution)?

No BAM price data has been assembled. The frozen A1.4 sign-level exposure set is
unchanged; this note only reports that the currently-committed underlying instruments
don't match the labels without further work.
