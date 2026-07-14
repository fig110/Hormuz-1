# PAP skeleton — multi-event chokepoint cross-section (follow-on paper)

**Status:** Deliverable 2, draft for PI review (2026-07-14). NOT yet a PAP: becomes
binding only when PI approves and it is git-tagged (`followon-pap-v0.x`). No estimation
or acquisition may run against it before that tag. Built on the ratified Option C of
`docs/followon/dose_commensurability_memo.md` and the PI rulings of 2026-07-14.

---

## 1. Design (Option C, ratified)

Each event is a self-contained cross-sectional replication of the flagship design:
exposed-vs-unexposed commodity repricing at a chokepoint disruption, with within-event
exact randomization inference. Cross-event pooling is restricted to sign and ordering
plus a Fisher combination of within-event exact p-values. No pooled dose regressor, no
pooled elasticity — the identification cost is accepted (memo §6).

Candidate events: `hormuz_2026` (frozen flagship result, enters as-is), `suez_2021`,
`panama_drought` (detected window 2023-12-07 → 2024-03-05), `bam` (conditional; §5).

## 2. Per-event-type X definitions (pre-registered conventions)

| Event type | Dose variable | Baseline convention | Window convention |
|---|---|---|---|
| Supply cut (Hormuz) | throughput loss, n_tanker | trailing pre-event baseline (frozen flagship X_t) | frozen flagship event window |
| Blockage (Suez) | throughput loss, n_total | trailing 120d ending day before event_start | the physically-defined interruption span, NOT the Paper-1 39-day robustness window; exact dates to be primary-sourced (SCA/UNCTAD — Deliverable 3) before price data is assembled |
| Rationing (Panama) | throughput loss, n_total | FIXED calendar baseline: 120d ending the day before the detected window start (2023-12-07) | detected window (pre-registered rule, committed 590890a); ACP corroboration per §6 |
| Rerouting (BAM) | rerouting dose (Cape-of-Good-Hope diversion share OR tanker-mile increase), NOT chokepoint throughput | fixed pre-disruption calendar baseline, dates set at the §5 gate | set at the §5 gate |

Doses are reported descriptively on a common display scale (%-loss vs the
pre-registered baseline, and SD units) — display only, never a pooled regressor.

## 3. Hypotheses

**H1 (primary, per event e):** exposed commodities reprice in the direction implied by
the shock relative to unexposed commodities: contrast
δ_e = mean(Δlog P | exposed) − mean(Δlog P | unexposed) > 0
(direction pre-registered per event with its exposure set; see H1-freeze rule §7.1).

**H2 (pooled, sign):** δ_e has the pre-registered sign in every included event
(one-sided binomial, P = (1/2)^K under the null).

**H3 (pooled, ordering):** |δ_e| ranks with the event's measured dose (exact test over
K! orderings; with K ≤ 4 this is coarse and reported as such).

**H4 (pooled, combination):** Fisher's method on within-event exact RI p-values,
χ²(2K) = −2 Σ ln p_e, over the events fixed by the inclusion rule (§4).

**H5 (secondary, exploratory tier — PI addition):** anticipated events (Panama; BAM if
included) show attenuated event-window contrasts relative to
announcement-to-event-window contrasts; the unanticipated event (Hormuz) shows a flat
pre-event placebo (already established: flagship Gate A, commit d0fc2a5). Exploratory:
reported wherever it lands, never headline, no pass/fail rule.

## 4. Fisher-combination inclusion rule (pre-committed NOW, per PI amendment)

An event enters H2–H4 **iff**, before any of that event's price data is assembled:
 (a) its event window, exposure set, and dose variable are pre-registered in this PAP
     (or a logged amendment), and
 (b) its dose variable is primary-sourced under provenance discipline (§15.5-equivalent).

Applied to the candidate set, fixed as of this document:
- `hormuz_2026` — **IN** (frozen flagship artifacts satisfy (a),(b)).
- `suez_2021` — **IN**, conditional only on the §2 interruption-span dates being
  primary-sourced before price assembly (expected routine).
- `panama_drought` — **IN** (detected window committed before any price data; dose
  measured from committed PortWatch panel).
- `bam` — **CONDITIONAL**: decided solely by the §5 gate, which runs BEFORE any BAM
  price data is assembled. After the gate verdict is recorded, BAM's inclusion cannot
  be revisited — in particular it cannot be added or dropped after any price or
  freight-market outcome for the BAM window has been seen by the analyst or agent.

## 5. BAM feasibility gate (pre-registered)

**Question:** is a daily-or-weekly rerouting dose for Bab-el-Mandeb 2023–24 acquirable
from a primary source under full provenance discipline (documented API or committed
institutional publication; hash, fetch date, license)?

**Numeric criteria (PI amendment 2026-07-14, fixed BEFORE the Cape 2023–24 series was
inspected).** Data: `n_total` for `Cape of Good Hope` in the committed parent panel
(`parent_dataset_id: imf_portwatch_chokepoints_daily`; verified present with full daily
coverage). Fixed baseline: 2023-06-01 → 2023-10-31 (mean m, daily SD s — the same fixed
pre-disruption convention as the memo's BAM check, adopted precisely to avoid
reproducing the trailing-baseline convention-dependence one level up). Ramp statistic:
the 30-day rolling mean R_t, evaluated over 2023-11-01 → 2024-12-31.
- **PASS:** R_t > m + 2s for ≥ 60 consecutive calendar days, AND peak R_t ≥ 1.15·m
  (magnitude floor so a low-variance series cannot pass on noise). On PASS, the BAM
  rerouting dose is defined as Cape excess transits over the fixed baseline (% and SD
  units), pre-registered here.
- **BORDERLINE (HALT):** longest exceedance run in [30, 60) days at k = 2; or ≥ 60 days
  at k ∈ [1, 2); or peak R_t/m ∈ [1.10, 1.15).
- **FAIL:** anything else.

PASS → BAM enters the panel with this dose and its window/baseline set in a PAP
amendment. FAIL → BAM drops to a narrative comparison section and is excluded from
H2–H4. BORDERLINE → HALT for PI. Either way the verdict is logged and HALTed to PI
before proceeding. The gate runs on committed data only (no external fetch).

## 6. Panama corroboration check (pre-registered)

Acquire ACP draft-restriction / transit-restriction announcement dates (provenance-filed)
and test: do the announcements bracket the detected window (2023-12-07 → 2024-03-05)?
Corroborates → stated in data section. Fails to corroborate → SURFACE to PI (window is
then re-derived only by PI ruling, logged as an amendment). Unacquirable → logged in
`docs/acquisition_failures.md` (first probe already logged: pancanal.com ECONNREFUSED,
2026-07-14) and the detected window stands with the caveat stated.

## 7. Estimating equations and mechanics

**7.1 Outcome.** Per event e and commodity c: Δlog P_ce = log(mean P over the event
window / anchor). Anchor: unanticipated events — last close before event start
(flagship convention); anticipated events — last close before the FIXED pre-disruption
baseline end (constructed, disclosed; exact dates per event in §2). **H1-freeze rule:**
each event's exposure set {exposed, unexposed} and expected sign are frozen in an
amendment BEFORE that event's price series are assembled (Deliverable 3 lists
candidates; candidates are not commitments).

**7.2 Primary inference (per event):** exact randomization inference on the binary
contrast over all C(n_e, k_e) exposure assignments, two-sided, tie tolerance 1e-12
(flagship convention). Report the attainable floor alongside p.

**7.3 Corroborating inference (per event):** restricted-null wild-cluster bootstrap
(Webb 6-point, one cluster per commodity, B = 10,000, seed 20260501), reusing
`code/07_readiness/wild_cluster.py` unchanged. WCU is not reported (flagship small-G
pathology finding).

**7.4 Dose-response within event:** only where ≥ 3 distinct primary-sourced non-zero
shares exist in that event's panel; otherwise binary contrast only. Exact share-RI as
in the flagship.

**7.4a Independence disclosure (PI amendment 2026-07-14).** The Fisher combination
(H4) treats within-event exact p-values as independent. The Suez and BAM (if included)
exposure sets will overlap materially (same Asia–Europe lane commodities), so the
combined p is interpreted under approximate independence with that overlap disclosed
in the paper; the per-event exact p-values, which require no independence assumption,
remain the primary evidence.

**7.5 Software/seed:** python/numpy/pandas pinned at run time in each ANALYSIS_LOG;
seed 20260501 for anything stochastic; estimation decoupled from plotting.

## 8. Decision rules (pre-committed)

- Per event: report δ_e, exact p, floor; no strain toward significance — floor-bound
  panels are reported as floor-bound.
- Pooled qualitative claim ("routing effects replicate across chokepoint events,
  including events with no Gulf-conflict premium") is made **iff** H2 holds at its
  attainable floor AND H4 Fisher p < 0.05 on the §4 event set. Otherwise the paper
  reports per-event results without the pooled claim.
- Any sign flip in an included event, any borderline outcome, or any result that would
  tempt a spec change → SURFACE and HALT to PI.
- Deviations only via `docs/followon/pap_amendments.md` (append-only, timestamped).

## 9. What this PAP does NOT license

No acquisition, no estimation, no price-data assembly until PI approves and tags this
document. No BAM freight acquisition before the §5 gate is run and ruled. No reuse of
the Paper-1 BAM window (zero measured dose — memo §2). No pooled elasticity claim under
any outcome.
