# Experimental Blueprint — "Gold, Yen, and the 2026 Strait of Hormuz Closure"

This blueprint lists every analysis the reframed paper requires. It separates what already exists in the original manuscript (recast for the new narrative) from what must be newly run. The new work is almost entirely on public data and is achievable in roughly 2–4 weeks. Tiers reflect importance to acceptance: Tier 1 is decisive, Tier 2 strengthens, Tier 3 is optional robustness.

---

## Tier 0 — Existing results to recast (no new computation; reframing only)

These already exist in the original paper. The work is repositioning, not recomputation.

**E0.1 — Cross-commodity exposure regression (β̂ = +0.41, R² = 0.81).**
*Role change:* from headline "dose-response" to *supporting evidence that the shock was energy-supply, not generic risk-off* (paper §5.1). Drop all causal/Bartik language. Relabel as a descriptive cross-sectional association. Keep Table 2 and the exposure–return scatter (Figure 1).
*Status:* done. *Effort:* none beyond rewording.

**E0.2 — Natural-gas placebo (Henry Hub +0.1% / TTF +41.6% / JKM +34.1%).**
*Role change:* becomes the cleanest single demonstration of the energy-supply channel (§5.2). Keep the bar chart.
*Status:* done. *Effort:* none.

**E0.3 — Term-structure event study (Brent/WTI/TTF backwardation; IEA-release reversal).**
*Role change:* the physical-supply signature in the curve (§5.3). Keep the three-panel spread figure. Demote the calibrated Alquist–Kilian structural overlay and the continuous-vs-binding decomposition to a single robustness appendix (or cut).
*Status:* done. *Effort:* light (move to appendix).

**E0.4 — Gold event-window and March returns (−1.6% / −11.1%).**
*Role change:* from a "non-result" to a co-headline (§4.1, Table 1).
*Status:* done. *Effort:* none.

**E0.5 — FX event-window returns (yen −0.9%, euro −1.7%, CAD +0.2% USD).**
*Role change:* from a section-4.4 aside to a co-headline and the second suppression channel (§4.2, §6.2, Table 1).
*Status:* done. *Effort:* none.

**E0.6 — Transit-collapse intensity Xₜ (event-window mean 3.48).**
*Role change:* from "the shock" in a purported Bartik design to an event-severity measure and the scaling in the §5.1 interaction. Keep Figure 1 (Xₜ time series).
*Status:* done. *Effort:* none.

---

## Tier 1 — Essential new experiments (decisive for acceptance)

**E1 — Place the closure in the GPR index (event-severity calibration).**
*Purpose:* legitimize the premise "safe havens should have rallied" by showing the event is top-percentile geopolitical risk, not a minor disturbance. Pre-empts the reviewer objection that the safe-haven prediction only holds for large shocks.
*Data:* Caldara–Iacoviello daily Geopolitical Risk (GPR) index, public from the authors' site / FRED.
*Method:* locate the closure date in the daily GPR series; report its value, its percentile in the full-history distribution, and a figure with the index over 2025–2026 and the named historical reference spikes (world wars, Korean War, Cuban Missile Crisis, 9/11) annotated.
*Output:* one short paragraph + one figure (paper §3 "Event severity"); one sentence in the abstract/intro.
*Establishes:* the event is in the regime where the safe-haven prediction is strongest, so the failure is meaningful.
*Effort:* ~1 day. *Risk:* none — index is public and the event is unambiguously extreme.

**E2 — Real-rate decomposition of the gold move (THE centerpiece).**
*Purpose:* convert "we assert gold fell via real rates" into "we show gold fell via real rates." This is the single most important addition; it is what makes the mechanism credible and the paper hard to reject.
*Data:* FRED daily — gold (or COMEX front-month), 10-year TIPS real yield (DFII10), 10-year breakeven inflation (T10YIE), and for robustness the 5-year analogues and a short-rate/policy-expectation proxy (e.g., 2-year Treasury).
*Method:* (a) Descriptive: plot daily gold returns against daily Δ(real yield) over the event window and a surrounding window. (b) Regression: Δlog(gold)ₜ = a + b·Δ(TIPS real yield)ₜ + c·Δ(breakeven)ₜ + (controls) + εₜ, estimated over a pre-event estimation window, then use the fitted b, c to attribute the event-window gold move to the real-rate component versus a residual. (c) Report the share of the event-window gold decline explained by the real-rate term.
*Output:* one figure + one table (paper §6.1); the explained share quoted in the abstract and intro.
*Establishes:* the gold decline was a real-rate response, not a failed flight-to-safety — the decisive mechanism evidence.
*Effort:* ~3–5 days. *Risk / decision rule:* if the real-rate term does **not** explain the bulk of the move, the energy→real-rates story weakens; in that case pivot the framing toward the more agnostic "anatomy of an energy-supply shock" reading and target an energy-economics venue. Run E2 first, before committing to the safe-haven framing in final form.

**E3 — Benchmark the safe-haven deviations against prior risk-off episodes.**
*Purpose:* show the gold and yen responses are genuinely anomalous, not what these assets do in every high-variance period. Directly answers "how do you know this isn't normal behavior?"
*Data:* FRED daily — gold, USD/JPY, USD/EUR, USD/CAD across three comparison episodes: the 2008 crisis (e.g., Sep–Oct 2008), the COVID shock (March 2020), and the Russia–Ukraine invasion (late Feb 2022). Optionally VIX for risk-off confirmation.
*Method:* compute comparable event-window returns for gold and each currency in each comparison episode; tabulate alongside the Hormuz event. Expectation: gold and the yen *appreciated* (or held) in the generic risk-off episodes and *fell* at Hormuz.
*Output:* one comparison table (paper §4); referenced in §7.
*Establishes:* the twin failure is specific to this energy-supply shock — the core "shock-contingent" claim.
*Effort:* ~2–3 days. *Risk:* low; data is public. (Note: gold's 2022 behavior was itself mixed, which is useful nuance, not a problem.)

---

## Tier 2 — Strengthening experiments (raise the ceiling from FRL toward IRFA/JIMF)

**E4 — Equity / VIX risk-off confirmation.**
*Purpose:* confirm the episode *was* a risk-off event for conventional risk assets (equities down, VIX up), so that the safe-haven failure is a failure *relative to a genuine risk-off backdrop*, not an absence of risk-off.
*Data:* FRED / public — S&P 500, VIX, possibly a broad equity index, daily.
*Method:* event-window moves for equities and VIX; one short paragraph.
*Output:* a sentence or two + optional small panel (paper §4 or §5).
*Effort:* ~1 day.

**E5 — Joint gold regression with exclusion restriction.**
*Purpose:* the more rigorous version of E2 — separate the real-rate channel from the physical-supply channel within the gold response.
*Data:* gold daily returns; real-rate news (from E2); an energy-supply impulse (e.g., Brent/diesel returns or Xₜ-scaled exposure); the cross-commodity exposure structure as the exclusion restriction for the physical-supply channel.
*Method:* regress gold returns on real-rate news and the energy-supply impulse, using cross-commodity exposure (gold's s = 0) as the exclusion that the physical-supply channel does not act on gold; interpret cautiously (not point-identified from one episode).
*Output:* one table (paper §6.1); framed as a plausibility exercise, not full identification.
*Effort:* ~3–4 days. *Note:* present honestly as bounding, not identifying.

**E6 — Six-currency net-oil-import dose-response.**
*Purpose:* turn the yen/euro/CAD anecdote into a small cross-section linking event-window currency moves to net-oil-import intensity (the extension the original said data was "in hand" for).
*Data:* USD/JPY, USD/EUR, USD/GBP, USD/CHF, USD/AUD, USD/CAD (FRED H.10); net-oil-import intensity per economy (IEA/EIA).
*Method:* regress event-window currency depreciation on net-oil-import intensity (J = 6); use small-sample inference (exact / Ibragimov–Müller). Expectation: importers depreciate, the exporter (CAD) is the outlier, consistent with §6.2.
*Output:* one scatter + short table (paper §6.2).
*Establishes:* the terms-of-trade channel for the yen generalizes across importers.
*Effort:* ~3–5 days. *Risk:* N = 6 inference is weak — present as suggestive, mirroring the honesty posture on the commodity cross-section. CHF and the franc's own safe-haven status add useful texture (does the franc fail too, or does its safe-haven pull dominate?).

**E7 — Event-window and placebo robustness.**
*Purpose:* show the headline gold/yen results are not artifacts of the specific 5-day window.
*Data:* the safe-haven panel.
*Method:* recompute Table 1 for alternative windows (e.g., 1-, 3-, 10-day; close-to-close vs mean); report a clean pre-event placebo window in which no safe-haven deviation appears.
*Output:* a robustness table (appendix).
*Effort:* ~1–2 days.

---

## Tier 3 — Optional / depth (only if reviewers ask or time permits)

**E8 — Other precious metals (silver, platinum, palladium).**
*Purpose:* situate gold among precious metals (Baur and Smales, 2020, study the complex). Did silver/platinum also fail? A real-rate channel predicts a gold-specific pattern; an industrial-demand channel predicts different signs for platinum/palladium.
*Effort:* ~2 days. *Venue value:* strong fit for IRFA/JBF audience.

**E9 — Intraday / high-frequency around the closure and the IEA release.**
*Purpose:* sharpen the gold and curve responses around the two datable moments by holding daily confounds fixed.
*Data:* intraday gold and Brent (vendor-dependent; not public-domain).
*Effort:* high; data access uncertain. *Recommendation:* name as future work unless data is already held.

**E10 — Structural inventory-demand overlay (relegated).**
*Purpose:* retain the Alquist–Kilian calibrated model and two-period (θ, λ) decomposition from the original as an appendix robustness item showing the curve response is consistent with a physical-supply constraint.
*Effort:* none (already done); just move and reframe as supporting, not central.

---

## Suggested execution order and timeline

1. **E2 first (gold real-rate decomposition)** — it is the hinge. Its outcome decides whether the safe-haven framing is the right one. (~1 week)
2. **E1 and E3 in parallel** (GPR placement; prior-episode benchmarking) — both quick, both directly support the premise and the anomaly. (~1 week, overlapping)
3. **E4** (VIX/equity risk-off confirmation) — fold in during week 2. (~1 day)
4. **E7** (window robustness) — week 2. (~1–2 days)
5. **E5 and E6** (joint regression; six-currency cross-section) — week 3, if aiming above the FRL floor toward IRFA/JIMF. (~1 week)
6. **E8/E9/E10** — only as referee requests or if targeting the top of the ladder. 

**Minimum viable set for a credible Q1 submission:** E0.1–E0.6 (recast) + E1 + E2 + E3 + E4 + E7. That set is achievable in ~2–3 weeks of public-data work and is sufficient to submit. E5/E6 are the difference between the FRL floor and a serious shot at IRFA/JIMF.

## What each experiment buys, in one line

- E1 — makes "safe havens should have rallied" credible.
- E2 — proves the gold channel (decisive).
- E3 — proves the failure is anomalous, not normal.
- E4 — proves it was a real risk-off backdrop.
- E5 — separates the two gold channels (rigor).
- E6 — generalizes the yen terms-of-trade channel.
- E7 — proves the result is not a window artifact.
- E8–E10 — depth and referee insurance.

## Honesty guardrails (carry into every section)

- Frame as asset-price *responses* and a *plausible mechanism*; never claim causal identification.
- Present E2/E5 as accounting/bounding exercises, not point-identified decompositions.
- Keep the commodity cross-section explicitly descriptive (N = 9, four constructed zeros, small-J inference).
- State the Canadian-dollar offsetting-channels limitation rather than absorbing it.
- Run E2 before locking the framing; pivot to the energy-economics venue and the "anatomy of an energy-supply shock" angle if the real-rate channel does not carry the gold move.
