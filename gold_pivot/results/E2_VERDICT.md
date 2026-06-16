# E2 — Gold real-rate decomposition: VERDICT = **DISCONFIRM**

**The deciding gate (blueprint Tier 1, E2). Run on real fetched FRED data, 2026-06-16.**
The real-rate term does **not** carry the bulk of the event-window gold decline.
Per the blueprint's pre-committed decision rule, the safe-haven / energy→real-rates
framing is **not supported as the dominant mechanism**, and the paper pivots toward the
agnostic **"anatomy of an energy-supply shock"** energy-economics framing.

This is an **accounting/bounding** exercise, not a point-identified decomposition. It
shows the **gold→real-rate accounting only**. It does **not** establish that the
real-rate move was *caused* by the energy shock — the energy→real-rate link is a
separate inference one event cannot prove, and is **not** demonstrated here.

---

## 1. Windows (per blueprint E2 spec)

| | |
|---|---|
| Pre-anchor | last close ≤ 2026-02-27 |
| Event window | 2026-03-02 … 2026-03-06 (mean) |
| Estimation window | 2025-09-01 … 2026-02-26 (pre-event, daily; n = 121) |

## 2. Level check (the honesty check on the real-rate move itself)

| Series | Pre-anchor | Event mean | Move |
|---|---|---|---|
| DFII10 — 10y TIPS real yield | 1.72% | 1.790% | **+7.0 bp (ROSE)** |
| T10YIE — 10y breakeven | 2.25% | 2.306% | +5.6 bp (rose) |
| Gold (COMEX front-month) | 5230.5 | 5146.7 | **−1.62%** (event-mean log return) |

The 10y real yield **did rise** over the event window (+7 bp). So the *direction*
premise of the "gold fell as real rates rose" reading is **not** contradicted by the
level data. The verdict turns instead on **magnitude**: the estimated daily sensitivity
of gold to real-yield changes is ≈ 0, so a +7 bp move cannot mechanically deliver the
−1.6% gold decline.

## 3. Primary regression — Δlog(gold) = a + b·Δreal10 + c·Δbe10 (pre-event window)

OLS, n = 121, **R² = 0.005, adj-R² = −0.012**. SEs classical and Newey–West HAC (L = 5).

| term | coef | SE (classical) | SE (HAC) | t (HAC) |
|---|---|---|---|---|
| const | +0.00313 | 0.00179 | 0.00135 | +2.32 |
| Δreal10 (b) | **−0.02463** | 0.06451 | 0.05791 | **−0.43** |
| Δbe10 (c) | +0.09958 | 0.13645 | 0.13666 | +0.73 |

corr(Δlog gold, Δreal10) over the estimation window = **−0.016** (essentially zero).

The real-yield slope `b` has the expected negative sign but is **tiny and statistically
indistinguishable from zero**. At the daily frequency over this window, real-yield news
barely moved gold — the regression has near-zero explanatory power.

## 4. Attribution of the event-window gold move (−1.62%)

Fitted slopes × cumulative (event-mean − pre-anchor) changes:

| component | value | share of gold move |
|---|---|---|
| real-rate (b·Δreal10) | −0.17% | **+10.7%** |
| breakeven (c·Δbe10) | +0.56% | −34.5% |
| **channels predicted total** | **+0.39%** | — |
| **residual (unexplained)** | **−2.00%** | ~123% |

The real-rate term explains only **~11%** of the gold decline — far short of "the bulk."
Worse for the mechanism: the two yield channels *jointly predict gold should have risen
+0.4%*, while it fell −1.6%. The decline is essentially a **residual**, not a real-rate
response.

## 5. Robustness (same direction)

| spec | real-rate share | R² |
|---|---|---|
| 5y analogues (DFII5 / T5YIE) | +6.5% | 0.012 |
| 10y + ΔDGS2 control | +7.8% | 0.005 |

All variants leave the real-rate share well below the bulk threshold.

## 6. Decision rule → verdict

> **CONFIRM** iff the real-rate component explains the **bulk** (≳50%) of the gold move
> **and** real yields rose. **DISCONFIRM** if the real-rate term does not carry the bulk.

Real yields rose (level check ✓), **but** the real-rate share is ~11% and the regression
sensitivity is ≈ 0 → the bulk condition **fails decisively**. **Verdict: DISCONFIRM.**

## 7. Honest nuance for the PI (does not change the verdict)

Two elements are genuinely mixed and are surfaced rather than buried:
1. **Direction is favorable** (real yields rose; the point estimate of `b` is negative),
   so this is not a case where the level data flatly contradicts the story — it is a case
   where the *magnitude/sensitivity* does not support it.
2. **Daily-frequency attenuation caveat.** Daily measurement and a gold-close vs
   Treasury-close timing mismatch bias `b` toward zero; the longer-run gold/real-rate
   relationship is stronger in the literature. **But** the verdict must rest on the
   estimated sensitivity in *this* specification (blueprint guardrail: accounting on the
   data, no substitution of a literature beta). I did **not** swap in a literature `b` to
   rescue the share — doing so would be straining the story against the instruction.

Net: the safe-haven/energy→real-rates mechanism is **not confirmed** as the dominant
driver of gold's fall. The pre-committed fallback governs.

## 8. Framing consequence (PI sign-off item)

- **Do not lock the safe-haven framing.** E2 — the gate — disconfirms it as the primary
  mechanism for the gold leg.
- **Proceed on the energy-economics "anatomy of an energy-supply shock" framing**
  (agnostic; does not require the real-rate decomposition to carry gold). The twin
  safe-haven *failure* (gold and yen both fell during a top-percentile chokepoint shock)
  remains the descriptive headline; the *explanation* shifts from "gold fell via real
  rates" to the broader energy-supply-shock anatomy, with the real-rate channel reported
  honestly as present in direction but **not** quantitatively carrying the move.

---

### Provenance
- **Gold:** `data/raw/commodities/gold_daily.parquet` (compendium copy, sha256 `99af1647…d27ff71`).
- **FRED real-rate series:** `data/raw/fred_real_rates/{DFII10,T10YIE,DFII5,T5YIE,DGS2}_daily.parquet`,
  fetched 2026-06-16 via the keyed FRED JSON API; per-file sha256 + exact API call in each
  `*.provenance.md` sidecar; manifest rows in `data/_manifest.tsv`.
- **Estimator:** `code/experiments/E2_estimate.py` → `results/E2_real_rate_decomposition.json` (full numerics).
- **Figure:** `code/experiments/E2_plot.py` → `results/figures/E2_real_rate_decomposition.png`.
- **No value fabricated, interpolated, or substituted.** FRED "." missing markers dropped, never interpolated.
