# Shape B — De-escalation Corroboration Exhibit: SPEC (write, do not build)

- **Scope**: `flagship` (corroboration layer; new file under `code/13_largeN/`, sibling-additive — does not rewrite the gate docs)
- **Session date**: 2026-06-09
- **Status**: SPEC ONLY. No data acquired, no exhibit built, no estimation. This commits the exhibit design *before* any data is pulled, so the later acquisition+build session cannot drift the spec to fit whatever data arrives.
- **Reads**: `code/13_largeN/EVENT_SIGN_GATE.md` (4 clean de-escalation events; escalation arm empty), `code/12_highfreq/EVENT_VERIFICATION_GATE.md` (day+direction corroboration; minute/block-trade unverifiable).

This exhibit is a **corroboration layer, never the headline.** The headline of the Shape-B paper remains the verified single-event daily cross-sectional dose-response. This spec defines the de-escalation event study that sits *underneath* it, and the connected argument that licenses it.

## 1. The framing the exhibit sits inside (segmentation concession → corroboration turn, ONE move)

The exhibit is licensed by, and must be presented as the second half of, a single connected argument. The required form, verbatim target for session-2 prose:

> "The cross-benchmark gas gap (Henry Hub flat, TTF and JKM up) is consistent with chokepoint exposure, but it is **partly structural market segmentation** — Henry Hub, TTF, and JKM price in separate regional markets that do not arbitrage at daily frequency, so a gap between them cannot *by itself* identify the chokepoint effect; some of it is the standing segmentation of global gas. **We therefore corroborate** with narrow de-escalation windows in which the segmentation background is held fixed and only Hormuz-exposed commodities move on the news."

The concession **licenses** the corroboration in the same breath. A standalone segmentation concession is forbidden (reads as a mea culpa, invites desk-reject). The concession and the turn are one sentence-pair, never separated by other material.

## 2. The estimand — within-window exposure slope, NOT four average CARs

Four clean de-escalation events are **all the same sign** (prices fall on good news). An average-CAR-across-four-dates exhibit is a one-directional test, defeasible by generic March–April oil mean-reversion. The defense is built into the estimand, not appended:

**Mean-reversion does not sort by Hormuz exposure.** So the exhibit estimand is, *within each de-escalation window separately*:

- the **cross-sectional exposure slope** — regress each commodity's within-window return on its Hormuz exposure share $s_c$ (the same $s_{\text{consumption}}$ shares used in the headline cross-section); the prediction is a **negative slope** (more-exposed commodities fall more on de-escalation);
- with a **control-flatness test**: the zero-exposure controls (gold, CBOT wheat) must be **demonstrably flat** within the same window. If a control moves materially, that window is mean-reversion/macro-contaminated and is flagged (reported, not hidden).

**The claim is:** "the exposure slope held its sign (negative) across four independent de-escalation windows, with controls flat each window" — NOT "prices fell on four dates." The sign-consistency of the *slope* across four windows, with controls flat, is what a generic-mean-reversion story cannot reproduce (mean-reversion would move controls too and would not order the moves by exposure).

Per-window deliverable: (a) the exposure-slope coefficient and its sign; (b) the control-flatness check (gold, wheat within-window |return| vs an exposed-leg benchmark); (c) a flag if either fails. Across-window deliverable: the count of windows in which slope-sign-held AND controls-flat (target: 4/4), reported as a sign-consistency statement, **never a pooled t-stat** (4 one-conflict events do not carry pooled independent variation — see EVENT_SIGN_GATE.md).

## 3. Event set (verified; from EVENT_SIGN_GATE.md)

| # | Event | Date | Direction | Window note |
|---|---|---|---|---|
| 1 | Trump strike-pause post + Iran denial | Mar 23 2026 (Mon) | de-escalation | FOMC gate PASS (§5); Iran/Fars denial mutes but does not flip |
| 2 | US-Iran ceasefire (Iran agrees reopen Hormuz) | Apr 7-8 2026 (Tue) | de-escalation | two-day span; daily window |
| 3 | Araghchi "Strait completely open" | Apr 17 2026 (Fri) | de-escalation | Lebanon-ceasefire co-timing (minor; Hormuz-open dominant) |
| 4 | Ceasefire extension | Apr 21 2026 (Tue) | de-escalation | 7d before Apr 28-29 FOMC (blackout = no Fed speech; clean) |

Escalation arm is **empty** (onset = one entangled composite; IEA release = counterintuitive set-piece; Tangsiri = sign-ambiguous). The exhibit is therefore explicitly **one-armed (de-escalation only)** and makes no sign-flip claim (§6).

## 4. Exposed vs control legs

- **Exposed**: Brent (spine), WTI (Cushing-insulated contrast — at intraday/daily the Cushing premium is slow and approximately frozen within a tight window), ICE gasoil / RBOB / ULSD (refined products), **TTF only for events in European trading hours** (Mar 23, Apr 7-8, Apr 17 are daytime-Europe-plausible; **Apr 21 ~evening UTC → TTF dark → crude-only**, per the prior gate).
- **Controls (must be flat)**: COMEX gold, CBOT wheat. (SGX iron ore is Asian-hours — overlap-limited for European/US-timed events; usable only where the window overlaps SGX hours, flagged per-event; not relied on as the primary control.)
- **Slope variable**: $s_{\text{consumption}}$ exposure shares from `code/08_cross_commodity/outputs/exposure_shares_real.csv` (the headline definition).

## 5. Data needed (flag for a LATER acquisition session — NOT acquired now)

| Series | Granularity | Source (per acquisition spec) | Note |
|---|---|---|---|
| Brent, WTI (front) | intraday 1-min preferred; **daily-frequency fallback** | FirstRate/Portara (1-min); Databento (tick) | spine |
| ICE gasoil, RBOB, ULSD | intraday or daily | same | products |
| TTF | intraday, EU hours only | ICE Endex via vendor | 3 of 4 events |
| Gold, CBOT wheat | intraday or daily | same | controls — flatness test |
| SGX iron ore | intraday, Asian hours | SGX via vendor | per-event availability flag only |

**Daily-frequency fallback:** if intraday is unavailable for an event, the within-window slope is computed on the **1-day (close-to-close around the event date)** return, with the control-flatness test on the same daily basis. The estimand (exposure slope + control flatness) is identical; only the window width changes. The headline paper is daily-frequency, so the daily fallback keeps the corroboration on the same footing as the headline and is an acceptable primary form, not merely a backstop. Intraday tightens the segmentation-held-fixed claim and is the upgrade, not a precondition.

Acquisition is **BLOCKED pending PI vendor credentials** (see `code/12_highfreq/DATA_ACQUISITION_SPEC.md`); nothing is pulled this session.

## 6. What is explicitly NOT claimed

- **No escalation arm, no sign-flip.** The exhibit is de-escalation-only; it does not claim the exposure slope flips sign across directions (the escalation arm has zero clean events — `EVENT_SIGN_GATE.md`). The corroboration is a one-directional sign-consistency-of-slope test, defended by control-flatness, not a two-directional sign-flip identification.
- **No generalization / method-as-validated.** The AIS-shift design is *demonstrated on one event*; generalization to other chokepoints is future work, not a validated claim of this paper.
- **Corroboration is not headline.** This exhibit supports the daily cross-section; it does not replace or outrank it.
- **No pooled regression / pooled t-stat** implying more independent variation than four one-conflict events contain.

## 7. Timestamp gates (Task 2 reconciliations) — both resolved

Timestamp discipline is the corroboration layer's credibility (the "March 4 wrong by 19 days and sign" wound). Two gates before Mar 23 anchors any exhibit:

### 7.1 Mar 23 FOMC-window cleanliness — **PASS (clean)**

FOMC 2026 (verified, `docs/verification/fomc_calendar_2026.md`, snippet "March 17-18"): the meeting nearest Mar 23 is **Mar 17-18**, concluding Wed Mar 18. Its scheduled communications are (i) the post-meeting **statement + press conference on Mar 18**, and (ii) the **minutes, released ~3 weeks later (≈ Apr 8)** by standing FOMC practice. **Both fall outside a Mar 23 window.** No scheduled FOMC communication occurs on or adjacent to Mar 23 (the −5-day separation is clean; the only Mar 18 item is 5 calendar / 3 trading days prior, outside any tight event window). Ad-hoc Fed-speak is not a scheduled market-moving release and, if it occurred, would move the controls too — the control-flatness test (§2) absorbs it. **Mar 23 passes the FOMC gate.** (For completeness: Apr 21 sits 7 days before the Apr 28-29 FOMC, inside the pre-meeting blackout = Fed silence; clean. Apr 7-8 and Apr 17 sit between meetings; clean.)

### 7.2 Mar 3 force-majeure date — **EXCLUDED (does not resolve to a single primary date)**

The "Mar 3 QatarEnergy force majeure" lead **conflates two distinct events**: (a) the physical Ras Laffan strike / LNG production halt (~early March; FDD 2026-03-03, Euronews 2026-03-04 "attacks halt LNG production"), and (b) the **formal contractual force-majeure declaration** on LNG supply contracts (~late March; Al Jazeera **2026-03-24** "QatarEnergy declares force majeure on some LNG contracts"). The CNBC 2026-03-19 item is a separate damage assessment ("17% of capacity for 3–5 years"), not an FM date. The canonical primary (QatarEnergy media-centre news page, `qatarenergy.qa/.../ItemId=3897`) returned **HTTP 403** and could not be read. With the lead conflating two events and the canonical primary inaccessible, the "Mar 3 force majeure" **does not resolve to a single primary-sourced date**. Per constraint (3) it is **EXCLUDED** from any exhibit and from the daily narrative. It is an escalation event (not in the de-escalation corroboration set), so exclusion costs the exhibit nothing — but **session 2 must scrub any "Mar 3 force majeure" mention from the manuscript** so the date ambiguity does not propagate into the daily narrative. If the PI can reach the QatarEnergy primary (institutional network) and pin the formal FM declaration to a single date, it may be reinstated as dated context (still not as a de-escalation event).

## 8. Gating

This spec authorizes nothing downstream by itself. The build session is gated on (a) PI vendor credentials to acquire the §5 series, and (b) this spec unchanged as the contract. The exhibit is built to this spec or the spec is amended on the record first.
