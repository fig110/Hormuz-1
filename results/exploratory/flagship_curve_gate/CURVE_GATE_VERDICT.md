# Flagship curve-structure gate — VERDICT

**Date run:** 2026-07-14 · **Status:** HALTING for PI ruling (this is a gate).
**Verdict: SUPPORTS** — for the two benchmarks where a true front contract is held
(Brent, WTI). **TTF: NOT TESTABLE** on committed data (no front/M1 contract) — a
degenerate result, reported as such, not as a null.

## Honesty bound (binding — read before any framing)

This is the **paper futures curve's prompt-vs-deferred structure** — front-month
versus deferred *futures* contracts, all exchange-settled, all committed. It is
**NOT** a physical-vs-paper arbitrage wedge (Dated Brent / EFP / OSP / freight),
which we cannot source and do not measure. Any manuscript use must frame this as
"the futures curve priced acute prompt scarcity against expected normalization,"
**never** as a physical-financial arbitrage wedge. The rejected external document's
physical-wedge anomaly is not what this gate tests or licenses.

## The structure, per benchmark (committed contracts only)

Spread = front − deferred (positive = backwardation). Convenience yield MEASURED
via the paper's Eq (3), annualized, front contract as spot proxy. Normal window
2025-12-01..2026-02-20.

| Benchmark | (a) front spike pre→peak | deferred move | ratio | (b) spread pre→peak | (c) release reversal | (d) spike SD (level / Δ) | conv. yield pp pre→peak→rel |
|---|---|---|---|---|---|---|---|
| **Brent M1−M3** | **+36.5%** | +24.2% | 0.66 | +0.87 → +10.01 | −4.74 | **+13.9 / +32.0 SD** | +17.5 → **+74.3** → +45.7 |
| **Brent M1−M6** | +36.5% | +13.5% | **0.37** | +3.39 → +20.55 | −7.60 | +15.9 / +41.1 SD | +21.8 → +66.2 → +46.7 |
| **WTI M1−M3** | +35.6% | +17.8% | 0.50 | +0.84 → +12.96 | −6.75 | **+29.9 / +57.0 SD** | +17.9 → +102.6† → +54.6 |
| TTF M3−M4 (no front) | +51.6% | +46.9% | 0.91 | +0.22 → +1.80 | +1.21 | +18.4 / +46.1 SD | +18.6 → +56.9 → +25.0 |

*(TTF spread sign corrected 2026-07-14 to the committed phase-4 convention front−deferred = M3−M4; pre-anchor +0.215 matches the committed study exactly. TTF remains DEGENERATE — M3 is not a prompt month, the two deferred legs move nearly together (ratio 0.91) — so it is still reported as not-testable for the prompt-vs-deferred structure, not as a result. The correction does not affect the Brent/WTI verdict.)*

† WTI's peak convenience yield is inflated by the documented Cushing logistical
premium (Brent−WTI spread widened $4→$25/bbl over Q1 2026); Brent is the cleaner
benchmark. The WTI *structure* still holds; only the magnitude carries the confound.

## Reading against the decision rule

For Brent and WTI (the benchmarks with a genuine front contract), all four criteria
are met, cleanly:

- **(a) Front spiked** — the prompt contract rose ~+36% pre→peak.
- **(b) Deferred stayed relatively anchored → widening backwardation** — the deferred
  end moved substantially *less* than the front (M3 moved 50–66% as much; the longer
  M6 only **37%** as much), so the whole energy curve shifted up (a supply shock) but
  the front shifted far more. The spread widened +9 to +17 $/bbl. The anchoring is
  strongest at the longest tenor held (M6), which is the clean signature of the market
  pricing acute prompt scarcity against expected normalization further out.
- **(c) Partial reversal at the 11 Mar IEA release** — the spread compressed by
  −$4.74 (Brent M1−M3), −$7.60 (Brent M1−M6), −$6.75 (WTI M1−M3) from peak to release,
  the release compressing the front more than the deferred, as expected if it
  addressed prompt scarcity. It did not fully unwind (markets priced the release as
  temporary relief, not resolution).
- **(d) Magnitudes genuinely anomalous** — the closure spike is **+14 to +30 SD**
  above the normal-window spread level and **+32 to +57 SD** in daily-change units;
  the release reversal is +16 to +32 SD. This is far outside the series' normal daily
  variation — not within normal range.

**Measured-vs-calibrated corroboration:** the MEASURED Brent M1−M3 event-peak
convenience yield, **+74.3 pp annualized**, closely matches the §5 model-CALIBRATED
+71.7 pp — an independent check that the calibrated structural object tracks a
directly measured one. The convenience yield becomes a *measured* daily series here,
not only a §5 calibration output.

## TTF — surface-and-stop (not a null)

The committed TTF term-structure data holds **only M3 and M4** (both deferred; no
M1/front contract). The two deferred legs moved nearly together (ratio 0.91),
so a prompt-vs-deferred test **cannot be run** for TTF on owned data. This is a data
limitation to report, not evidence against the structure. Acquiring a TTF front
(M1) contract would require a fetch not attempted this session (no proprietary data
fetched). **Fail-loud, not substituted.**

## What this licenses (deferred to PI)

IF the PI rules to upgrade: the paper may co-headline the curve dynamics — "the
futures curve priced acute prompt physical scarcity (front) against expected
normalization (deferred), deepening backwardation ~+14–30 SD at the closure and
partially reversing at the IEA release" — with the measured convenience-yield series
(+17→+74→+46 pp for Brent M1−M3) as a measured object, under the honesty bound above.
IF the PI rules not to upgrade: §4.5 stands as-is; this gate is recorded as
supporting corroboration in the exploratory record.

**HALT. The framing/venue/upgrade call is the PI's. No manuscript edited this session.**
