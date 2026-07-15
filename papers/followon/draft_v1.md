<!--
Follow-on paper — first-draft manuscript. DRAFT STATUS: body-first per PI sequencing
(2026-07-15): §2/§3 written first, then §4, then §5/§6, then §1/abstract/§8 last.
Every number below traces to a committed artifact, cited inline by path and commit
where applicable. HALT after a complete draft for PI's full end-to-end read, per
instruction — no compile, no submission-target framing, until that review.
Governing planning doc: docs/followon/paper_skeleton_v2.md (with three refinements).
-->

# When Exposure-Ordered Repricing Does and Doesn't Appear: A Reproducibility-Gated Look at Four Chokepoint Disruptions

<!-- Title per PI (2026-07-15), replacing the "Multi-Event Assessment" placeholder,
which risked an inferential connotation ("multi-event") the paper deliberately
does not claim given two of four events are descriptive-only and one is null. -->

## Abstract

*(Drafted last, per REFINEMENT 3: written to the finished body, not the reverse.
Claim ceiling locked before drafting — no pooled multi-event identification
language; Panama stated as a null replication, not omitted; the Fisher
combination does not appear.)*

A companion study finds that the 28 February 2026 closure of the Strait of
Hormuz repriced commodities in exact proportion to their physical exposure to
the chokepoint: an eight-commodity exposed-versus-unexposed contrast attains
the floor of its exact randomization test ($p = 0.0286$), corroborated by a
restricted-null wild-cluster bootstrap, on a panel unaffected by anticipation.
This paper asks whether that design — and that result — generalizes. We apply
the identical exposure-ordered contrast, under a newly introduced
**outcome-instrument reproducibility gate**, to three further chokepoint
disruptions using only free, public, documented price data: Bab-el-Mandeb 2024,
Suez 2021, and the Panama Canal's 2023–24 drought-driven capacity rationing.
The gate — requiring every exposed-side instrument to match the correct
economic basin and to be either a genuine spot series or a roll-clean
fixed-maturity contract — sorts the three into two outcomes. For Panama, a
complete, pre-registered eight-commodity panel is constructible from public
sources, but the resulting contrast, though correctly signed, is not
statistically distinguishable from zero (exact $p = 0.7714$; wild-cluster
$p = 0.7443$), a result we report as a finding rather than a specification to be
revisited, alongside a leave-one-out disclosure showing the estimate is
sensitive to its two roll-uncertain agricultural legs. We argue this null is
consistent with — not evidence against — a correctly functioning design meeting
a materially weaker, anticipated shock: Panama's measured transit-loss dose is
roughly half of Hormuz's in standard-deviation terms, and its restriction was
forecastable rather than sudden. For Bab-el-Mandeb and Suez, no reproducible
correct-instrument outcome panel could be constructed with public data at all —
a European gasoil future exists nowhere in the free data ecosystem we surveyed,
and a 2021-covering natural-gas contract is similarly unavailable — so both
events are reported descriptively, with their disruption doses measured but no
inferential claim attached. We contribute a four-event atlas of measured
chokepoint disruption intensity, a documented, source-by-source map of where
public commodity-price data does and does not support this style of
identification, and a template — code, pre-registered decision rules, and
provenance discipline throughout — for extending either the atlas or the
inferential panel as further chokepoint events occur or further data becomes
accessible.

## 1. Introduction

The companion flagship study documents a sharp result: at the 28 February 2026
closure of the Strait of Hormuz, commodities physically exposed to the strait —
Brent, WTI, diesel, and European gas — recorded the four largest event-window
returns in an eight-commodity panel, while four unexposed commodities moved
within roughly two percent; the exposed-versus-unexposed contrast attains the
minimum achievable $p$-value under exact randomization inference, and a
pre-closure placebo confirms the panel was not anticipating the closure. That
result raises an immediate question the single event cannot answer on its own:
does the pattern reflect something general about how markets price physical
chokepoint exposure, or is it a property of this one deep, sudden,
energy-specific shock?

We take up that question by applying the identical design — unmodified — to
three further chokepoint disruptions of the past several years: the Houthi-
driven rerouting of Red Sea shipping around the Cape of Good Hope beginning in
late 2023, the week-long blockage of the Suez Canal by the container ship
*Ever Given* in March 2021, and the historic 2023–24 drought that forced the
Panama Canal Authority to progressively ration transit slots. Doing so
surfaces a problem the flagship's single-event design never had to confront at
scale: an event's physical disruption can be well measured from public
satellite-derived shipping data while no reproducible, correctly-matched
outcome price series exists to test it against. We formalize this as an
**outcome-instrument reproducibility gate** (§2) — a check applied uniformly,
before any hypothesis is tested, on whether every candidate exposed commodity's
price series both matches the economic mechanism the exposure logic claims and
meets a roll-clean or genuine-spot construction standard — and report exactly
where, across four events surveyed with a documented, source-by-source sweep of
free public data providers, that gate is and is not cleared.

The paper that results is smaller in its claims than the one we set out to
write, and we think that is the honest outcome rather than a disappointing one.
Two of the four candidate events — Bab-el-Mandeb and Suez — cannot support any
formal test with public data at all, for reasons we document rather than
paper over (§5). The third, Panama, does clear the gate, and yields a
correctly-signed but statistically null contrast (§4) — a result we report in
full, including its own fragility to specification choices we did not have the
option of avoiding (two agricultural legs with no roll-clean instrument
anywhere in the public data ecosystem). We argue, and the paper's structure is
built to make checkable rather than merely asserted, that this null is the
signature of a correctly functioning test meeting a genuinely weaker,
anticipated shock — not evidence that the Hormuz result is unreliable. What the
paper delivers, in place of a four-event confirmation that the underlying data
do not support, is: one deep, fully-identified result (§3, inherited from the
flagship); one honest, pre-registered null replication with its own boundary
conditions stated explicitly (§4); a transparent map of where public
commodity-price data run out (§5); a reusable measurement of chokepoint
disruption intensity across all four events regardless of inferential status
(§6); and a secondary, explicitly caveated cross-event combination reported
once because it was pre-registered, not because it changes any conclusion (§7).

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

## 4. Panama 2023–24 — a pre-registered replication attempt that returns null

The 2023–24 restriction of Panama Canal transit capacity, driven by a historic
drought that forced the Panama Canal Authority to progressively cut daily transit
slots, offers a structurally different test of the design than Hormuz: the shock
is a partial, sustained capacity rationing rather than a near-total supply cut;
the exposed commodities are agricultural and energy exports moving from the U.S.
Gulf to Asia-Pacific rather than Middle Eastern energy exports; and, as we show
below, the shock was gradual and forecastable rather than sudden.

**Dose and window.** The event window, 7 December 2023 to 5 March 2024, is
detected rather than hand-picked: it is the 90-day span of minimum rolling mean
total daily transits at the canal, a rule fixed before any price data were
examined (`results/exploratory/followon_scoping/dose_commensurability_metrics.csv`,
committed prior to this session). Before adopting this window for price analysis
we checked whether it suffers the same defect we found in Bab-el-Mandeb's
detected plateau — sitting many months after the shock's actual onset, so that an
event-window return would conflate a discrete repricing with months of
unrelated drift. It does not: the first date on which the canal's 90-day rolling
transit count falls two standard deviations below its own trailing baseline is 17
December 2023, ten days *inside* the detected window's start, not months before
it (`code/scripts/panama_window_shape_check.py`). The detected window is
onset-adjacent, and we use it as both the dose window and the price event window,
with the pre-anchor set at the last close on or before 6 December 2023.

**Corroboration against primary Panama Canal Authority advisories.** We acquired
and provenance-filed the ACP's own restriction announcements for this period.
Advisory A-35-2023 (25 July 2023) cut daily transit capacity to approximately
32 vessels effective 30 July 2023
(`docs/verification/acp_advisory_a35_2023.md`); Advisory A-48-2023 (30 October
2023) documents a further reduction announced 29 September 2023 and effective
1 November 2023, together with the full progressive schedule that followed —
25 slots/day from 3 November, 24 from 7 November, 22 from 1 December, 20 from
1 January 2024, and 18 "until further notice" from 1 February 2024
(`docs/verification/acp_advisory_a48_2023.md`). This is corroboration, not a
clean date-bracket: the *announcements* precede the detected window by four to
five months, while the detected window itself captures the period of *deepest
sustained* transit reduction — the 22-, 20-, and 18-slot boreal-winter trough,
not the initial announcement dates. That gap is itself informative rather than
a weakness in the detection rule: it is direct primary-source confirmation
that Panama's restriction was announced well in advance of, and tightened
progressively into, the window we test — the anticipated, gradually-building
shock character that §4's argument below (on why a null here does not impeach
Hormuz) depends on. The detected window is unchanged by this check either way,
per the reading fixed in advance of acquiring these documents
(`docs/followon/pap_amendments.md`, Amendment A4).

**Exposure set, frozen before any price was examined.** Panama's exposure logic
runs in the opposite geographic direction from Hormuz: the commodities at risk
from a capacity-constrained canal are U.S.-Gulf-origin exports whose economic
route to Asia-Pacific markets runs through it, not Middle Eastern energy exports.
We fixed the following eight-commodity, four-versus-four panel by sign only,
before observing any Panama-window price:
**exposed** — Henry Hub natural gas (a U.S. domestic benchmark used here as a
proxy for U.S. LNG export economics; flagged as a weaker, indirect
defensible-by-construction mechanism, since Panama-routing congestion would need
to feed back through export-terminal congestion to move a domestic price), Mont
Belvieu propane (FRED series `DPROPANEMBTX`, fetched via the same no-key
route the flagship's own acquisition code uses), corn and soybean front-month
futures (`ZC=F`, `ZS=F`); **unexposed** — Brent, TTF, gold, and iron ore, none of
which route through the canal. West Texas Intermediate, NY Harbor diesel, and
wheat were excluded from the panel rather than assigned a sign: each has a
genuinely ambiguous relationship to Panama routing (WTI's crude exports move
predominantly by other routes given the canal's tanker-size constraints; U.S.
wheat exports split between Pacific-Northwest-direct and Gulf-via-Panama
routings with no clean single assignment), and pre-registered exclusion, rather
than a post-hoc call after seeing prices, is the discipline this design requires
throughout (`docs/followon/pap_amendments.md`, Amendment A3).

We flag directly that Henry Hub's inclusion sits in tension with the
outcome-instrument reproducibility gate of §2, which elsewhere in this paper
rejects exactly this move — a domestic U.S. benchmark standing in for a
foreign-routing exposure — when we considered NY Harbor diesel for
Bab-el-Mandeb's European leg (§5). The two cases are not identical: Panama's
exposure runs *from* the United States, so a U.S. domestic price is at least the
correct side of the ocean, with a real if attenuated transmission channel
(export-terminal congestion feeding back to domestic storage economics), where
Bab-el-Mandeb's candidate U.S. instrument had no analogous domestic-European
channel to appeal to at all. We do not consider this distinction fully
satisfying on its own, which is why we additionally report, below, that the
null result is unchanged when Henry Hub is dropped from the panel entirely.

No fixed-maturity futures contract for corn or soybean is retrievable from any
free source we probed — Yahoo Finance lists only currently-active contracts, and
no aggregator we found (DBnomics included) republishes historical CBOT
fixed-month contracts the way DBnomics republishes ICE's TTF contracts. Corn and
soybean therefore enter the panel as continuous front-month series, flagged
ROLL-UNVERIFIED, the same disclosure the flagship applied to its own
roll-uncertain LNG series.

**Result.** The exposed-minus-unexposed contrast is $\hat\delta = +0.0346$ —
correctly signed, in the direction the exposure logic predicts — but the exact
two-sided randomization $p$-value is $0.7714$ (fifty-four of seventy partitions
are at least as extreme as the observed split), and the restricted-null
wild-cluster bootstrap agrees: $p_{\text{wild}} = 0.7443$, 95% CI
$[-0.138, +0.207]$. **The contrast is not statistically distinguishable from
zero.** We report this as the finding, not as a specification to be corrected: no
alternative exposure set, window, or estimator was tried after this result was
observed.

Because Henry Hub is the panel's one instrument in tension with the §2 gate, we
report a leave-one-out check dropping it entirely: on the resulting
seven-commodity, three-versus-four panel, $\hat\delta = +0.0733$ — still
correctly signed, and its point estimate more than doubles relative to the
headline $+0.0346$ — but the exact two-sided randomization $p$-value is
$0.6000$ ($21$ of $35$ partitions at least as extreme), still far from any
conventional significance threshold
(`results/exploratory/followon_scoping/panama_hh_loo.csv`). The null does not
depend on Henry Hub's inclusion; we report the point estimate's sensitivity
plainly rather than characterize it as stable, since a swing of this size in a
small panel is itself informative about how little the seven remaining
commodities pin the estimate down. These two facts — a robust null and an
unstable point estimate — are not in tension: in a seven-unit panel built
around a genuinely small or absent true effect, the significance test should
stay negative under reshuffling exactly as it does here, while the point
estimate itself has little data to anchor it and can move substantially on a
single commodity's removal; both are the expected signature of a weak signal
in a small sample, not conflicting evidence about what the sample shows.

Two further disclosures, made in full rather than smoothed over. First, a
leave-one-out check on the two roll-unverified legs shows the estimate is
fragile: dropping corn moves $\hat\delta$ by $+27.5\%$ and dropping soybean moves
it by $+38.5\%$ — both above the twenty-percent threshold the flagship used to
flag a swing-sensitive commodity, though neither drop changes the contrast's
sign. Second, the largest single move in the panel belongs to an unexposed
commodity: TTF fell $27.9\%$ over the window, a large but economically
unremarkable move given the well-documented decline in European gas prices over
the 2023–24 mild winter. We record this as an observed feature of the window and
nothing more — it is not used to re-weight, exclude, or otherwise re-specify the
panel, and the null result stands exactly as computed with it included.

**Why a null here does not impeach the Hormuz result.** A natural challenge to
this paper is that a design returning a null on one of its two tested events
undercuts confidence in the significant result on the other. We think the
opposite is closer to true, for a reason the design itself makes checkable rather
than asserted. Hormuz and Panama differ on three axes simultaneously, and all
three point the same direction. *Depth*: Hormuz's measured transit-loss dose is
$4.47\sigma$ below its pre-closure baseline; Panama's is $2.33\sigma$ below its
own (total vessel transits, the convention fixed in §6; `dose_atlas_final.csv`)
— roughly half the depth by the same measure. *Anticipation*: Hormuz's closure was
unanticipated by markets, confirmed by a flat pre-event placebo (§3); Panama's
restriction was drought-driven and progressively announced, the textbook case of
a forecastable shock that a market can price in before, rather than at, the
formal event window. *Exposure-set composition*: Hormuz's exposed commodities sit
inside a tightly linked global energy complex; Panama's span agricultural and
energy markets with weaker cross-commodity linkage. A null on a shallower,
anticipated shock, run through a design that returned a floor-attaining result on
a deep, sudden one, is the pattern a working exact-randomization test should
produce when the underlying effect is genuinely small — the test is not supposed
to manufacture significance out of a weak signal, and here it did not. What this
single comparison cannot do is tell us *which* of the three differences — depth,
anticipation, or exposure composition — is doing the work, or whether the method
would in fact find a significant result on a second deep, sudden, unanticipated
closure at a different chokepoint. That is precisely the question a third event
would answer, and this paper does not have one.

---

## 5. Bab-el-Mandeb 2024 and Suez 2021 — descriptive tier

**We draw no inference about Suez's TTF response or BAM's gasoil response; we
could not construct a reproducible instrument for either, and absence of
measurement is not evidence of absence of effect.** Both events below are
reported descriptively — a measured dose, and whatever outcome price movement
can be honestly characterized — and neither contributes to any hypothesis test
in this paper.

**Bab-el-Mandeb 2024.** The dose is well measured: daily transit counts at the
Cape of Good Hope — the diversion route around Africa that Red Sea rerouting
traffic uses — rose to 242 consecutive days at least two standard deviations
above their own 2023 pre-disruption baseline, peaking 89.6% above that baseline
(a pre-registered numeric gate fixed before the series was inspected; commit
`9bb2d73`). The rerouting dose is genuine and sustained.

The outcome side is where the gate binds. A roll-clean instrument for the
European end of this trade does exist: ICE's Dutch TTF gas futures, republished
by DBnomics under individually-coded fixed-delivery-month contracts, let us
select the April-2024 contract by the same "third month out" logic the flagship
used for its own Hormuz-window TTF series, and verify — rather than assume —
that it covers both the analysis window and its pre-anchor with no roll-boundary
discontinuity (`code/scripts/bam_ttf_contract_check.py`). Its measured move over
a five-session window from the diversion's onset crossing (21 February 2024) is
small and slightly negative, $-0.79\%$, bracketed by neighboring maturities at
$-0.61\%$ (March) and $-0.97\%$ (May) — a smooth, not anomalous, pattern.

But TTF is only one candidate exposed leg, and the second — a European gasoil
benchmark — has no free, exchange-traded, reproducible instrument at any source
we probed (ICE Low-Sulphur Gasoil is not republished on DBnomics, is blocked by
an active bot-wall on Nasdaq Data Link's free tier, and is absent from every
free provider OpenBB exposes). What free data does offer is the European
Commission's Weekly Oil Bulletin, an official weekly, EU-aggregate, pre-tax
reference series — over the same window it shows automotive diesel down $0.8\%$
and heating gasoil down $3.3\%$ (`eu_wob_descriptive_moves.csv`) — but this is a
retail/wholesale reference price at weekly frequency, not a daily exchange
settlement, and we do not treat it as comparable to the flagship's instrument
family. With gasoil excluded on these grounds, TTF is left as the sole
candidate exposed leg against four unexposed commodities, and an eight-unit,
one-treated panel has an exact-randomization two-sided $p$-value floor of
$2/5 = 0.40$ — a property of the panel's size, not of any observed data
(`results/exploratory/followon_scoping/bam_panel_definition_report.txt`). No
possible outcome in this panel could reach conventional significance, so we do
not report a formal test for Bab-el-Mandeb at all.

**Suez 2021.** The canal's blockage by the *Ever Given* was total for
approximately a week inside a longer analysis window; transit counts over the
full window show a modest mean decline ($-1.9\%$ in total transits) but the
single worst day falls $7.2$ standard deviations below the pre-blockage
baseline — the dose is real and severe at the daily level even though a
window-mean statistic understates it. Primary-sourced dates confirm the
blockage was six days, full-length: the vessel grounded at approximately
05:40 UTC on 23 March 2021 and was refloated at approximately 13:00 UTC on
29 March 2021 (UK P&I Club media statement,
`docs/verification/ukpi_ever_given_media_statement_2021.md`), corroborated by
the Suez Canal Authority's own contemporaneous announcement of the successful
refloat on 29 March 2021
(`docs/verification/sca_ever_given_refloat_announcement_2021.md`). The Suez
Canal Authority's 2021 Annual Navigation Report, separately acquired and
provenance-filed (`docs/verification/sca_annual_navigation_report_2021.md`),
contains monthly traffic and cargo-tonnage tables but no incident narrative;
the grounding/refloat dates come from the two press sources above, not from
that report.

No TTF instrument of any kind — fixed-contract or continuous — is retrievable
for 2021 from the sources we probed: DBnomics' republished ICE contract catalog
begins in December 2022. The same Weekly Oil Bulletin series used for
Bab-el-Mandeb shows, over the canal's 2021 blockage-and-aftermath window,
automotive diesel down $0.7\%$ and heating gasoil down $3.1\%$
(`eu_wob_descriptive_moves.csv`) — reported for the same descriptive purpose and
under the same exclusion as Bab-el-Mandeb's gasoil leg. No commodity clears the
gate for Suez, and no formal test is reported.

---

## 6. The four-event dose atlas

Independent of which events clear the reproducibility gate, the underlying
disruption to each chokepoint is measurable from the same public,
IMF-PortWatch-sourced daily transit data throughout, and we report all four
together as a standalone exhibit (`dose_atlas_final.csv`). **Measurement
convention, fixed once here and used everywhere in this paper a depth figure is
cited:** all percentage and standard-deviation figures below use *total vessel
transits* (`n_total`), not tanker-only counts, against each event's own
pre-disruption baseline (trailing 120 days for Hormuz/Suez/BAM; the fixed
2023-06-01–10-31 baseline for BAM's dose per the PAP §5 gate convention). Where
a table cell reports a window-mean figure, an event's single worst day can
differ substantially (Suez, below) — both are reported and distinguished, never
conflated.

| Event | Window | Shock type | Anticipated | Tier | Transit loss (window mean, % / SD) |
|---|---|---|---|---|---|
| Hormuz 2026 | 2026-02-28 → 03-31 | supply cut | no | 1 (primary) | $-90.8\%$ / $-4.47\,\sigma$ |
| Panama 2023–24 | 2023-12-07 → 2024-03-05 | capacity rationing | yes | 1 (standalone, null) | $-29.7\%$ / $-2.33\,\sigma$ |
| Bab-el-Mandeb 2024 | onset 2024-02-21 (Cape mirror) | rerouting | yes | 2 (descriptive) | Cape excess $+89.6\%$ peak |
| Suez 2021 | 2021-03-23 → 04-30 | blockage | no | 2 (descriptive) | $-1.9\%$ mean / $-7.17\,\sigma$ worst day |

The four measurements span roughly a twofold range in window-mean depth
(Hormuz's $4.47\sigma$ against Panama's $2.33\sigma$; Suez's window mean is
shallower still at $-0.14\sigma$, though its single worst day reaches
$-7.17\sigma$), two distinct anticipation regimes, and four distinct shock
mechanisms, using a single, publicly reproducible measurement pipeline
throughout. We offer this table as a resource independent of this paper's own
inferential conclusions: a future study with access to
additional or paid outcome-price data could, without repeating any of the
dose-measurement work here, extend the inferential panel to Bab-el-Mandeb or
Suez directly from this atlas.

---

## 7. Cross-event pooling: a secondary, under-powered addendum

We pre-registered a combination of Hormuz's and Panama's individual exact
$p$-values via Fisher's method before computing it, and report the number here
for completeness, once, with the caveat stated before the result rather than
after: with only two events, the sign-agreement test has a one-sided binomial
floor of $0.25$ and the ordering test (which of the two events shows the larger
contrast) has a floor of $0.5$ — neither is capable of much on its own, and the
combination inherits that limitation. The Fisher statistic on Hormuz's
$p = 0.0286$ and Panama's $p = 0.7714$ is $\chi^2(4) = 7.63$, combined
$p = 0.106$
(`results/exploratory/followon_scoping/fisher_hormuz_panama.txt`). This number
pools one floor-attaining significant result with one null result at the
smallest possible pool size, and we do not read it as evidence for or against
anything beyond what §3 and §4 already established individually. No claim in
this paper — about routing effects replicating, about pooled elasticities, or
about the design generalizing — rests on this number.

---

## 8. Discussion

This paper's contribution is not a four-event confirmation that exposure-ordered
repricing generalizes across chokepoint disruptions — the public data available
to test that claim do not exist for two of the four candidate events, and the
one event where the claim was fully testable returned a null. The contribution
is the reproducibility-gated tier map itself, together with one clean
replication attempt whose null is reported in full rather than engineered away.
We think this is, deliberately, a more credible paper than the alternative. A
forced four-event pool — built by substituting a wrong-basin instrument where
the correct one was unavailable, or by treating a mismatched-frequency weekly
reference price as equivalent to a daily exchange settlement — would have
produced a cleaner-looking headline number and a considerably weaker claim to
trust: any competent referee presented with four confirmations across
structurally different chokepoint events, each resting on data quietly patched
together to fit, would be right to ask how convenient that is. The process that
instead produced a null it could not wish away, disclosed a leave-one-out
fragility it did not have to disclose, and stopped rather than diagnosed away an
inconvenient TTF move in a descriptive series, is the same process that gives
the Hormuz result — reported unchanged from the flagship — its credibility here.

Recall the argument from §4 for why Panama's null does not undercut confidence
in Hormuz: the two events differ simultaneously in shock depth ($4.47\sigma$
against $2.33\sigma$ in measured window-mean transit loss, §6's convention), in
anticipation (a confirmed-flat pre-event placebo at Hormuz against a
drought-driven, progressively announced restriction at Panama), and in exposure-
set composition (a tightly linked global energy complex against an agricultural
and energy-adjacent set with looser cross-commodity linkage). A design that
returns a floor-attaining result on the deep, sudden, unanticipated shock and a
null on the shallow, anticipated one is behaving exactly as an honest
exact-randomization test should: it is not manufacturing significance where the
underlying effect is weak. What this comparison cannot do — and we do not claim
it does — is separate which of the three differences is responsible, or predict
whether the design would find significance on a second deep, sudden,
unanticipated closure at a different chokepoint. Answering that requires a third
event of Hormuz's type, which this paper does not have.

In the meantime, the paper leaves two things behind that do not depend on
answering that question. First, the outcome-instrument reproducibility gate
itself — the requirement that an exposed-side instrument match its claimed
economic mechanism and clear a roll-clean or genuine-spot bar before entering
any test — is, we think, a reusable discipline for any researcher applying a
similar cross-sectional exposure design to a new event: our source-by-source
sweep across EEX, DBnomics, the EU Weekly Oil Bulletin, Nasdaq Data Link,
OpenBB, and UN Comtrade (§2, §4, §5) is itself a map of where free reproducible
commodity-price data currently does and does not reach, and it will not need to
be re-walked by the next researcher who tries a fifth event. Second, the
four-event dose atlas (§6) is a standalone measurement resource: a future study
with paid or institutional access to the missing gasoil and 2021-gas instruments
could extend the inferential panel to Bab-el-Mandeb or Suez without repeating
any of this paper's dose-measurement work.

## 9. Limitations

**Single-event-per-tier bounds.** Even Panama's "replication" is a single event.
Its null establishes only that the design did not find significance on this one
shallower, anticipated shock — not that the design fails to generalize in
general, and not that a deep, sudden closure at a different chokepoint would
return the same null. The same single-event caveat that bounds the flagship's
own Hormuz result applies here with equal force to Panama's.

**The free-data ceiling is a data-availability limit, not evidence of an
effect's absence.** We repeat, because it is easy to lose in summary: the
inability to construct a European gasoil future or a 2021-covering natural-gas
series from free sources tells us nothing about whether Bab-el-Mandeb's or
Suez's gasoil markets actually repriced on exposure. Institutional or paid data
access (ICE, Platts, Argus, Refinitiv) might resolve either gap; this project
did not have such access and did not attempt to acquire it.

**The exposure-share upgrade obtained sound magnitudes but stops short of a
routing share.** We queried UN Comtrade's public API for bilateral trade-flow
magnitudes to anchor Suez's and Panama's exposure shares to a primary source
rather than leave them defensible-by-construction. The API itself performed
well: sixteen pre-registered queries all returned clean, internally consistent
figures (Asia-Pacific destinations account for roughly 17–60% of relevant U.S.
export categories by value, depending on the commodity), after we diagnosed and
fixed a flow-direction coding error that had produced implausible zeros in an
earlier pass. The remaining gap is narrower and specific: converting a
trade-flow *magnitude* into a chokepoint-*routing* share requires a further,
disclosed routing assumption — what fraction of a given bilateral flow
plausibly transits the canal in question — that we have not resolved in this
draft. Panama's exposure signs (§4) therefore remain defensible-by-construction,
with the Comtrade magnitudes offered as corroborating context; the queries did
not fail, the conversion step is simply not yet done.

**Corn and soybean carry an unresolved roll-quality flag.** No free source we
probed — including DBnomics, which resolved the equivalent problem for TTF —
republishes historical fixed-month CBOT agricultural futures contracts. The
continuous front-month series used for both commodities in the Panama panel are
flagged ROLL-UNVERIFIED, and the leave-one-out disclosure in §4 shows this is
not a merely formal caveat: both legs move the estimate by more than the
flagship's own twenty-percent fragility threshold.


