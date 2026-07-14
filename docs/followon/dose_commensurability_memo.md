# Dose-commensurability memo — multi-event chokepoint panel (Phase 0)

**Status:** Deliverable 1 of the follow-on scoping session (2026-07-14). HALTED for PI
ruling after this memo; Deliverables 2–3 (PAP skeleton, exposure-share feasibility) wait.

**Question (PI framing):** is there a single X definition under which Suez 2021,
Bab-el-Mandeb 2023–24, Panama 2023–24, and Hormuz 2026 are the same economic object
(e.g., effective-throughput-loss in SD units of each chokepoint's own baseline), or do
we need event-type-specific elasticities with a pooled test only of sign/ordering?

**Answer in one line:** No single X survives measurement — the throughput-loss dose is
convention-dependent for two of the four events in ways that flip its magnitude by an
order of magnitude — so the recommendation is a common *descriptive* scale with
event-type-specific elasticities and pooled inference restricted to sign/ordering
(Option C below). The identification cost is stated in §6.

**Provenance classes used below:** **measured** = computed this session from the
committed parent-repo PortWatch panel (`parent_dataset_id: imf_portwatch_chokepoints_daily`,
source: IMF PortWatch ArcGIS Daily_Chokepoints_Data; scripts + hashes in
`results/exploratory/followon_scoping/ANALYSIS_LOG.md`); **sourced** = read from a
committed repo artifact (cited); **constructed** = a disclosed convention choice;
**speculative** = not used anywhere in this memo.

---

## 1. The four events are three different economic objects

| Event | Chokepoint | Window used | Window provenance | Type |
|---|---|---|---|---|
| suez_2021 | Suez Canal | 2021-03-23 → 2021-04-30 | sourced: committed `code/03_estimate/daily_lp_iv/run_event_replications.py` | blockage: total interruption, ~days, mechanical cause |
| bam_2024 | Bab el-Mandeb | committed: 2024-11-01 → 2025-02-28; detected trough: 2024-06-20 → 2024-09-17 | sourced (committed) / measured (pre-registered detection rule) | rerouting: gradual, anticipated diversion; capacity substituted, transit time added |
| panama_drought | Panama Canal | 2023-12-07 → 2024-03-05 | measured (pre-registered detection: min 90-day rolling n_total in 2023–24) | capacity rationing: partial, sustained, forecastable |
| hormuz_2026 | Strait of Hormuz | 2026-02-28 → 2026-03-31 | sourced: flagship closure date; month-end is a constructed descriptive choice | supply cut: sharp, deep, unanticipated (flagship placebo confirmed no anticipation) |

## 2. Measured throughput-loss signatures (the commensurability test)

All numbers **measured**; baseline = trailing 120 days ending the day before each window
(artifact: `dose_commensurability_metrics.csv`).

| Event | n_tanker %Δ | n_tanker z(mean) | z(worst day) | persist (frac days < −2SD) | n_total %Δ | n_total z(mean) |
|---|---|---|---|---|---|---|
| hormuz_2026 | **−92.6%** | **−4.09** | −4.41 | 0.97 | −90.8% | −4.47 |
| suez_2021 | −10.9% | −0.43 | **−3.91** (n_total: −7.17) | 0.15 | −1.9% | −0.14 |
| bam_2024 (committed window) | **+1.3%** | +0.04 | −2.09 | 0.01 | +5.3% | +0.31 |
| bam (detected trough) | −11.5% | −0.39 | −2.25 | 0.01 | −8.5% | −0.47 |
| panama_drought | −28.6% | −1.23 | −3.60 | 0.13 | −29.7% | −2.33 |

Two measured facts break the single-X candidate:

**(a) Slow-onset events have no convention-free dose.** BAM's detected-trough dose is
−0.47 SD against its own trailing baseline but **−5.32 SD** against a fixed mid-2023
reference (n_total −60.5%; artifact: `bam_fixed_baseline_metrics.csv`) — a **~10×
swing produced entirely by the baseline convention**, because a gradual decline drags a
trailing baseline down with it. Hormuz, by contrast, is ≈ −4.5 SD under any convention
(sharp onset; the pre-event baseline is unambiguous). A "same object" X whose magnitude
for one event is a free parameter of the convention is not a same object.

**(b) Brief events have a window-length-defined dose.** Suez's window-mean dose is
−0.14 SD (n_total) while its worst day is −7.17 SD: a ~week-long total blockage inside
a 39-day committed window. Whether Suez is a "big" or "tiny" dose is decided by the
window denominator, not by the data.

Also surfaced: the **committed Paper-1 BAM window (Nov 2024–Feb 2025) carries zero —
slightly positive — throughput dose**. Any follow-on design reusing Paper-1's BAM window
with a throughput-loss X would put a zero-dose event in the panel while its prices
(plausibly) carry a large rerouting effect. This is the clearest single demonstration
that throughput-loss X mis-measures the economic shock for rerouting events: BAM's
economics run through added transit-time/cost (capacity substituted around the Cape),
which transit *counts at the chokepoint* capture only during the ramp — and its price
effects are **NOT VERIFIED here — requires acquisition** (freight-rate series; deferred
to Deliverable 3).

## 3. Why the differences are structural, not fixable by rescaling

The three shock types differ in the *economic variable that carries the shock*:

- **Supply cut (Hormuz):** quantity of the commodity itself is interrupted → spot
  scarcity → the flagship's measured prompt-vs-deferred curve structure. Transit-count
  loss ≈ the economic dose. Unanticipated → clean pre-anchor (flagship placebo: FLAT).
- **Rerouting (BAM):** quantity largely arrives, later and dearer → the dose is a
  transport-cost/transit-time shock, poorly proxied by chokepoint counts once diversion
  is complete; anticipated and gradual → **no clean pre-anchor exists**, the flagship's
  event-window Δlog construction is not transplantable.
- **Rationing (Panama):** partial quantity restriction, forecastable (drought), long
  horizon → intermediate; measured dose (−2.3 SD sustained) is real but the
  anticipation problem is BAM-like.
- **Blockage (Suez):** a true cut but so brief that inventory buffering bounds the spot
  response; dose is duration-defined.

Rescaling (SD units, % units, capacity-DWT units) cannot remove a dependence on
*baseline convention* (a), *window convention* (b), or *which economic variable carries
the shock* (§3). The single-X candidate fails not on units but on object identity.

## 4. Options considered

**Option A — single X (effective-throughput-loss in own-baseline SD units), one pooled β.**
Pros: one estimating equation; maximum apparent power; direct "routing elasticity."
Cons (measured): BAM dose is convention-arbitrary (×10 swing); Suez dose is
window-arbitrary; BAM committed-window dose is zero while its price effect is plausibly
large → pooled β would be an average over mismeasured doses with sign-unstable weights.
A referee who plots the four X's discovers §2 in an afternoon. **Rejected.**

**Option B — fully event-type-specific elasticities; pooled test of sign only.**
Pros: honest; each event's X defined in its own natural units and window.
Cons: with 4 events the pooled sign test is nearly information-free on its own
(P(all same sign | null) = 1/8 one-sided binomial); no cross-event magnitude statement
at all; reads as four case studies stapled together.

**Option C (RECOMMENDED) — common descriptive scale + within-event exact inference,
pooled only on sign/ordering across events.**
1. Per event, X is defined in the event's own natural convention, **pre-registered per
   type**: cut/blockage → loss vs pre-event baseline over the physically-defined
   interruption; rerouting/rationing → loss vs a *fixed pre-disruption* calendar
   baseline (convention (a) resolved by pre-registration, disclosed as constructed).
2. The estimand per event is the flagship's: the cross-sectional exposed-vs-unexposed
   contrast (or dose-response where shares support it), with **exact within-event RI**
   as the flagship discipline requires. Each event is a self-contained replication.
3. Cross-event pooling is **only** of (i) sign — do exposed commodities reprice in the
   shock's direction in every event? — and (ii) ordering — does the event-level
   contrast magnitude rank with the event's measured throughput/transport-cost dose?
   Combined inference: product of within-event exact RI p-values (Fisher-style
   combination pre-registered in the PAP) plus the cross-event sign binomial.
4. A common **descriptive** display scale (%-loss vs the pre-registered baseline, and
   SD units, both shown) is used for figures/tables only — never as a pooled regressor.

## 5. Recommendation

**Option C.** It preserves the flagship's honest architecture (within-event exact
inference, descriptive scope, pre-registered conventions), uses each event as a genuine
replication rather than pretending a common regressor exists, and turns the §2
measurement problems into pre-registered disclosed conventions instead of buried
free parameters.

## 6. The identification cost (stated, not absorbed)

1. **No pooled routing elasticity.** Option C never delivers "a 1-SD transit collapse
   moves exposed commodity prices by β%" as a cross-event parameter. The separation of
   routing elasticity from conflict premium — the follow-on's motivating promise — is
   achieved **qualitatively, not parametrically**: Suez and Panama carry no Gulf-conflict
   premium, so same-signed exposed-vs-unexposed contrasts there show the routing channel
   exists independently of conflict premia; they do not decompose the Hormuz magnitude.
2. **Low pooled power by construction.** Four events give a sign test with minimum
   one-sided p = 1/16 (binomial, 4/4 same sign) and an ordering test over 4! = 24
   rankings (min p ≈ 0.042); the Fisher combination of within-event exact p-values does
   the real inferential work, and it is dominated by the events with fine partitions.
3. **The rerouting event may need a different dose variable entirely** (freight
   rate / transit-time based, not counts). If Deliverable 3 finds no acquirable
   primary-source freight dose for BAM, the honest fallback is BAM as a sign-only
   replication with its dose declared NOT VERIFIED for magnitude ordering.
4. **Anticipated events lose the clean event-window Δlog.** For BAM/Panama the
   pre-anchor must be a pre-registered fixed calendar date (constructed, disclosed),
   and an anticipation contrast like the flagship's Gate A cannot come back FLAT by
   construction — it must instead be *reported* as the measured ramp.

**HALT.** PI ruling requested on: (i) adopt Option C (or direct otherwise);
(ii) whether BAM stays in the candidate set given §2's zero-dose committed window and
the freight-dose acquisition risk; (iii) whether the Panama detected window
(2023-12-07 → 2024-03-05) is acceptable as the pre-registered event window or should be
re-derived from an external primary source (e.g., ACP transit statistics —
**NOT VERIFIED — requires acquisition**).
