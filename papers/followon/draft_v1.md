<!--
Follow-on paper — first-draft manuscript. DRAFT STATUS: body-first per PI sequencing
(2026-07-15): §2/§3 written first, then §4, then §5/§6, then §1/abstract/§8 last.
Every number below traces to a committed artifact, cited inline by path and commit
where applicable. HALT after a complete draft for PI's full end-to-end read, per
instruction — no compile, no submission-target framing, until that review.
Governing planning doc: docs/followon/paper_skeleton_v2.md (with three refinements).
-->

# [Title placeholder — set after abstract is finalized]

<!-- §1 Abstract and Introduction: drafted LAST, per REFINEMENT 3. Placeholder only. -->

## 1. Introduction

*[To be drafted last, after §2–§6 are fixed, per PI sequencing instruction.]*

---

## 2. Design and the outcome-instrument reproducibility gate

The empirical strategy in this paper is inherited without modification from the
companion flagship study of the 28 February 2026 Strait of Hormuz closure: rank
commodities by physical exposure to the chokepoint, contrast the exposed group's
event-window repricing against the unexposed group's, and test the contrast by
exact randomization inference over all label assignments consistent with the
observed group sizes, corroborated by a restricted-null wild-cluster bootstrap. We
report here what happens when that design is pointed at three further chokepoint
disruptions — Bab-el-Mandeb 2024, Suez 2021, and Panama 2023–24 — using only public,
free, reproducible outcome-price data.

Doing so surfaced a problem the flagship did not have to confront: **an event's
dose can be cleanly measured while its outcome cannot be.** The flagship's own
panel already carried one instance of this — a roll-unverified LNG series retained
only as an appendix row — but applying the design to new events made the problem
systematic rather than incidental. We therefore introduce, as a companion
requirement to any inferential use of an event, an **outcome-instrument
reproducibility gate**: before an event's exposed-versus-unexposed contrast is
used to test a hypothesis, every exposed-side price series must (i) match the
correct economic basin and mechanism implied by the exposure logic — a domestic
US benchmark cannot proxy for a European-routed shock, and vice versa — and (ii)
be either a genuine spot/assessment series or a fixed-maturity, roll-clean
exchange contract; a naive continuous front-month series is admissible only for a
non-load-bearing (unexposed or corroborating) leg, flagged as such.

We applied this gate to four candidate events by systematically probing free,
no-key, reproducible data sources: FRED's no-key CSV endpoint (the same route the
flagship's own acquisition code already used), Yahoo Finance via `yfinance`, the
DBnomics aggregation API (`api.db.nomics.world`, which re-publishes ICE's own
fixed-month futures contracts under individually-coded delivery months), the EU
Weekly Oil Bulletin (`energy.ec.europa.eu`, an official, public-domain weekly
diesel/gasoil reference series with recorded coverage back to 2005), the EEX
Market Data Hub (a genuine free tier, but limited to a 45-day trailing window —
unusable for any historical event studied here), Nasdaq Data Link's legacy free
endpoints (blocked by an active bot-wall on the tier probed), the OpenBB
open-source aggregation platform (installed and inspected; its free commodity
extension is FRED-backed only and added no European coverage beyond what the
no-key FRED route already supplied), and UN Comtrade's public preview API (no key,
confirmed reachable, used separately for exposure-share sourcing, §4). Every
probe, its result, and every resulting instrument choice is logged with a query
string or fetch timestamp and, where an instrument was acquired, a SHA-256 hash
(`docs/followon/outcome_instrument_sweep.md`; `docs/acquisition_failures.md`).

The gate sorted the four candidate events into two tiers.

**Tier 1 — inferential.** An event enters the paper's hypothesis tests only if
every exposed-side leg clears the gate. Two events qualify: the Hormuz 2026
closure (§3), inherited unchanged from the flagship's frozen panel, and the
Panama 2023–24 canal-capacity rationing (§4), for which we constructed a new
eight-commodity panel from entirely free, documented sources.

**Tier 2 — descriptive.** An event whose dose is well measured but whose outcome
panel cannot clear the gate — for lack of any correct-basin instrument, or
because the only available instrument survives at the wrong frequency or
instrument type — is reported on its own terms (its measured dose, and whatever
outcome price movement can be honestly characterized) but is excluded from every
hypothesis test in this paper. Two events fall here: Bab-el-Mandeb 2024 and Suez
2021 (§5). We are explicit, and return to this point with a load-bearing sentence
in §5, that Tier-2 status reflects a data-availability limit, not a finding about
the underlying economics.

One further consequence of gate-clearing at the individual-leg level, rather than
the whole-event level, is that an event can clear the gate on instrument grounds
and still be mathematically incapable of contributing to inference, if gate-clearing
collapses its exposed set to too few commodities to construct an informative exact
test. We encountered exactly this case with Bab-el-Mandeb's gas leg (§5): a
roll-clean fixed-maturity contract exists and clears the instrument gate, but once
the event's only other candidate exposed leg (a European gasoil benchmark) is
excluded on frequency/instrument-type grounds, the surviving one-exposed-commodity
panel has an exact-randomization p-value floor of 0.40 — a combinatorial property
of an eight-observation, one-treated design, unconditional on any data. We treat
this as a second, more subtle face of the same reproducibility discipline: a gate
that only checks instrument quality and stops there can still admit an event that
cannot, in principle, support inference. §5 reports this arithmetic explicitly.

The design's inferential machinery is otherwise unchanged from the flagship: for a
Tier-1 event with commodity panel of size $n$ and $k$ exposed commodities, the
primary test statistic is the exposed-minus-unexposed mean difference in
event-window log returns, $\hat\delta = \overline{\Delta\log P}_{\text{exposed}} -
\overline{\Delta\log P}_{\text{unexposed}}$, with an exact two-sided $p$-value
computed over all $\binom{n}{k}$ label assignments of the observed exposure
pattern (ties resolved at a $10^{-12}$ tolerance). We report the restricted-null
wild-cluster bootstrap (Webb six-point weights, Cameron–Gelbach–Miller framework,
one cluster per commodity, $B=10{,}000$, seed $20260501$) as corroborating
inference throughout, consistent with the flagship's own finding that the
unrestricted variant is unreliable at this cluster count and should not be
reported as a headline number.

---

## 3. Hormuz 2026 — the inferential core

The Hormuz 2026 closure is unchanged from the companion flagship paper and is not
re-derived here; we summarize it only to establish the anchor against which §4's
replication attempt is read. On the flagship's frozen eight-commodity
JKM-free panel (four exposed energy commodities — Brent, WTI, diesel, TTF —
against four unexposed — Henry Hub, wheat, iron ore, gold), the exposed-minus-
unexposed contrast is $\hat\delta = +0.2485$, and the exact two-sided
randomization $p$-value attains its combinatorial floor, $p = 2/70 = 0.0286$: the
observed split is the most extreme of all seventy four-versus-four partitions
(`results/frozen/flagship_headline_8panel/binary_8panel.csv`). A pre-closure
placebo — the identical exposed-versus-unexposed contrast computed on the week
before the closure — is flat: $\hat\delta_{\text{placebo}} = -0.0212$ (wrong
sign relative to the event-window contrast, 8.5% of its magnitude), exact
$p = 0.229$, with no exposed-benchmark daily return in the three days before the
closure exceeding one standard deviation of its own pre-event volatility
(flagship commit `d0fc2a5`). The closure was not anticipated by the exposed
panel.

We use the same eight-commodity binary-contrast object, rather than the
flagship's finer continuous-share specification, as the comparator for Panama's
own eight-commodity result in §4, so that the two events' exact tests are drawn
from the same combinatorial family ($\binom{8}{4} = 70$ partitions, floor
$p = 0.0286$) and are directly comparable on their own terms.

---

<!-- END OF §2-§3 DRAFT. Next: §4 (Panama). -->
