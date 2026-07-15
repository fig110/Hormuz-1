# PAP amendments — follow-on multi-event paper (append-only)

Amendments to the tagged `followon-pap-v0.1`. Each entry is a PROPOSAL until it
carries an explicit PI sign-off line; only signed entries bind.

---

## Amendment A1 — BAM panel entry (REVISED PROPOSAL v2, 2026-07-15 — awaiting PI sign-off)

**Revision note:** v1 (single plateau-window design) was returned unsigned. PI concern:
the plateau window (2024-07-31→08-14) sits ~5 months after the ramp-start crossing
(2024-02-21); measured against the 2023-10-31 pre-anchor it would capture nine months
of cumulative drift from the entire 2024 macro environment, not an isolable shock
response — a different object from Hormuz's 5-day repricing, and not fit to enter the
Fisher combination alongside a sharp event-study p. v2 replaces the single window with
the PI-directed two-object design below. No BAM price data has been assembled under
either version.

**Trigger:** PAP §5 gate VERDICT PASS (commit `9bb2d73`; 242 consecutive days above
m+2s vs rule ≥60; peak +89.6% vs rule ≥15%). Per §5, BAM enters the panel with the
Cape-excess rerouting dose, window/baseline set by this amendment.

### A1.1 Dose (as pre-registered at the gate)
Cape-of-Good-Hope excess transits over the fixed 2023-06-01→10-31 baseline, in % and
SD units, from the committed parent panel. Daily series committed as
`cape_daily_ramp.csv` (sha256 `ce47cb53…48ac2`, commit `9bb2d73`).

### A1.2 Analysis objects (TWO, per PI-directed revision — replaces v1's single window)

**Object 1 — Onset window (enters the Fisher combination, H2–H4).** The closest analog
to the Hormuz 5-day repricing. Pre-stated rule: event window = the **5 trading days**
starting at the ramp-start crossing date, **2024-02-21** (first day the 30-day rolling
Cape mean exceeds m+2s — same detection rule as A1, v1); pre-anchor = last close on the
trading day immediately before 2024-02-21. This is a short-window, sharp-onset
construction and is what H1's exact RI and H2/H3/H4 pooling consume for BAM.
Rationale: if the diversion was priced incrementally as attacks accumulated, the crossing
date is the best-available proxy for "the market first has enough information to reprice
the routing risk," even though — per the anticipation/slow-onset secondary hypothesis
(H5) — a null onset-window result is itself the expected finding for a rerouting event,
not a design failure.

**Object 2 — Cumulative-drift measure (OUTSIDE the Fisher combination; feeds H5 only).**
Pre-anchor = last close on or before **2023-10-31** (fixed pre-disruption baseline,
same family as the gate); measurement window = the peak plateau, **2024-07-31 →
2024-08-14** (unchanged from A1 v1's derivation; artifact:
`results/exploratory/followon_scoping/bam_window_derivation.txt`). Reported as a
**descriptive dose-exposure correlation over the full diversion** — explicitly labeled
as capturing nine months of cumulative repricing plus macro drift, not an isolated
shock response. This object is barred from H1–H4; it is evidence for H5
(anticipation/slow-onset attenuation) only, and any exposed-vs-unexposed contrast
computed on it is reported with that caveat attached in the same sentence it appears.

**Decision rule for what BAM contributes to the headline pooled claim (pre-committed
now):** if Object 1's exact RI p is not below its attainable floor's significance
region, that null is reported as *the finding* for BAM under H1 — consistent with
A1.5's attenuation prediction — and BAM's H1 result still enters H2 (sign, even if
weak/insignificant) and H4 (its exact p, however large) as pre-registered. It is not
dropped, downweighted, or re-specified because it comes back null. Only the §5 gate and
this amendment's freeze can change what enters the combination; a null result cannot.

### A1.3 Pre-anchors
Object 1: last trading-day close immediately before 2024-02-21 (short-window
convention, matching flagship). Object 2: last close on or before 2023-10-31 (fixed
pre-disruption baseline, matching the gate). The two pre-anchors are deliberately
different because the two objects answer different questions; using the same anchor
for both was the v1 defect. No convention is switched *within* either object.

### A1.4 Exposure-set freeze (per PAP §7.1 — frozen at SIGN level now, before any
BAM-window price data is assembled)
Routing-geography logic: the BAM/Suez lane carries Asia/Middle-East ↔ Europe flows;
diversion via the Cape adds transit time/cost to those flows and leaves
non-lane-dependent benchmarks untouched.
- **Exposed (predicted +):** European diesel/refined products (ME/Asia→Europe products
  lane); TTF European gas (Qatar→Europe LNG lane). Both currently
  **defensible-by-construction at sign level** — routing-geography anchor documents to
  be acquired before estimation (candidates in `exposure_share_feasibility.md` §4);
  every share stays FLAGGED until anchored.
- **Unexposed (predicted ≈ 0):** Henry Hub (landlocked, flagship argument), gold
  (non-shipped numeraire), WTI (US domestic delivery point), iron ore
  (Australia→China lane, does not transit BAM) — all constructed, disclosed.
- **Excluded from BAM leg:** Brent (blend of exposed and non-exposed routings —
  ambiguous sign; excluded rather than assigned), wheat (Black Sea/Atlantic routings,
  ambiguous). Exclusions are pre-registered here to prevent post-hoc assignment.
This freeze binds on PI sign-off; any change after any BAM-window price observation
is prohibited by PAP §4.

### A1.5 Structural caution (per PI ruling — the prediction, stated in advance)
The BAM dose is a **cost/delay shock, not a supply cut**: the quantity largely arrives,
later and dearer. The pre-registered prediction is therefore a **positive but
attenuated** exposed-vs-unexposed contrast relative to Hormuz on Object 1 (onset
window), possibly concentrated in freight-sensitive spreads rather than outright price
levels, and possibly indistinguishable from zero given a gradual, incrementally-priced
diversion (H5). An attenuated or null Object-1 magnitude is the *prediction*, not a
failure; under H3 (ordering) BAM's |δ| is predicted to rank below Hormuz's. This is
stated now so the Fisher combination's later interpretation cannot be accused of
rationalizing a weak or null BAM result ex post — and per A1.2's decision rule, a null
Object-1 result does not change what enters the combination.

### A1 status update (2026-07-15, following the outcome-instrument sweep)
Per the directed sequence: BAM's TTF leg is now LOCKED (Apr24 fixed contract,
`code/scripts/bam_ttf_contract_check.py`, both coverage and roll-boundary checks
PASS). BAM's gasoil leg is ruled descriptive-only (PI, 2026-07-15) — dropped from
the inferential exposed set. The resulting 1-exposed-vs-4-unexposed panel has an
exact-RI floor of 0.40 (mathematical fact, `bam_panel_definition_report.txt`),
which the PI's own pre-registered collapse criterion routes to **Tier 2
(descriptive)**. A1 is therefore SUPERSEDED by Amendment A2 below for BAM's final
disposition; A1's exposure-set freeze (A1.4) and structural caution (A1.5) are
retained as the descriptive-tier narrative content, not as an inferential
specification.

### A1 interpretation note (PI ruling 2026-07-15, resolving an A1.6 ambiguity)
A1.6's "no freight-rate acquisition" bar applies **only to freight/shipping-cost data**
(the rerouting dose is measured from Cape transit counts precisely to avoid depending
on freight data). It does **not** bar acquisition of commodity **price** series — those
are ordinary outcome data, required for every event exactly as Hormuz required them.
Logged here per PI instruction so the scope of A1.6 is not re-litigated.

### A1.6 What A1 does not license
No BAM price-data assembly until PI signs this amendment. No revision of A1.4 after
any BAM-window price observation. No freight-rate acquisition (out of scope; the dose
is the committed Cape series). No use of Object 2 in H1–H4 under any outcome —
that restriction cannot be revised by a later amendment invoking a disappointing
Object 1 result; it can only be revised, if ever, by a PAP-level amendment made before
any BAM price data is observed under the revised design.

**PI sign-off:** APPROVED (v2, two-object design) — signed off in chat 2026-07-15;
recorded here per PAP amendment discipline. Lineage: proposal `e176bb0` → revision
`64d8e49` (v1→v2 per PI directive: split single plateau window into onset-window
Fisher-eligible Object 1 + drift-only H5 Object 2) → this signature. A1 is now LIVE:
licenses BAM Object-1 (onset-window) price assembly under the frozen A1.4 exposure
set. Object 2 remains descriptive/H5-only; still no freight-rate acquisition.
**Superseded 2026-07-15 by Amendment A2 below** for BAM's final tier disposition —
A1's mechanics (window, pre-anchor, contract selection) stand as the descriptive-tier
methodology; only the inferential (Fisher-eligible) status changes.

---

## Amendment A2 — BAM final tier: Tier 2 (descriptive), excluded from Fisher (PROPOSAL, 2026-07-15 — awaiting PI confirmation)

**Trigger:** outcome-instrument reproducibility sweep (`docs/followon/
outcome_instrument_sweep.md`) plus the directed-sequence checks
(`results/exploratory/followon_scoping/directed_sequence_report.md`, steps 1-2).

### A2.1 What changed
1. BAM's TTF leg is now a locked, roll-clean, primary-sourced instrument: the ICE
   Apr24 fixed-month contract via DBnomics (`ICE/DUTCH_TTF_GAS_FUTURES`,
   CONTRACT=5756699), both the coverage rule and the roll-boundary/liquidity
   diagnostic PASS (§ Step 1 of the directed-sequence report).
2. BAM's gasoil leg is ruled descriptive-only by PI (2026-07-15): the EU Weekly Oil
   Bulletin is a weekly retail/wholesale reference, not an exchange settlement — two
   mismatches with the flagship object (frequency and instrument type) — and does not
   enter the Fisher combination, to keep H2-H4 instrument-homogeneous.
3. With gasoil excluded, BAM's Object-1 (onset-window) exposed set collapses to
   **TTF only** (n_exposed=1) against 4 unexposed commodities (HH, gold, WTI,
   iron ore), n=5 total. The exact-RI two-sided p-value floor for this panel is a
   **combinatorial fact**: C(5,1)=5 assignments, floor = 2/5 = **0.40**. No possible
   observed contrast can reach conventional significance in this panel.

### A2.2 Disposition (applying the pre-registered collapse criterion)
Per the standing rule (PAP §5/§8 spirit, and PI's own framing when authorizing step 2
— "if it collapses to triviality, BAM stays Tier 2 descriptive"): **BAM is Tier 2
(descriptive).** BAM does NOT enter H1's per-event exact-RI/WCR inference, H2 (sign
pooling), H3 (ordering), or H4 (Fisher combination).

**BAM's descriptive-tier content** (narrative only, reported with full transparency,
no significance claimed):
- The dose: Cape-of-Good-Hope excess transits, PAP §5 gate (PASS, commit `9bb2d73`).
- The measured TTF onset-window move: Δlog = −0.79% (Apr24 contract), same-signed
  and monotonic across adjacent maturities (Mar24/May24), small and not
  distinguishable from noise at this panel size.
- The EU Weekly Oil Bulletin's weekly gasoil/diesel move around the onset window and
  the peak-plateau period (Object 2, cumulative drift) — reported descriptively, per
  A1.2/A1.3, unchanged.
- A1.5's structural caution (cost/delay shock, attenuated-or-null prediction) is
  RETAINED and, per the measured TTF move, **borne out**: the response is close to
  zero and slightly negative, consistent with "null," not "attenuated positive."

### A2.3 What this means for the paper's inferential core (Fisher H2-H4)
Per PI's tiering ruling: Hormuz (Tier 1) + Panama (Tier 1, modulo the corn/soy
ROLL-UNVERIFIED flag, Step 3) are the Fisher-eligible pair. Suez remains Tier 2
(TTF leg unresolvable for 2021; diesel/gasoil leg ruled descriptive per A2.1.2's
logic applied symmetrically). **The Fisher combination is therefore a 2-event
combination (Hormuz x Panama)**, not the originally-scoped 3-or-4-event design.
See the revised power statement, `docs/followon/pap_skeleton.md` §9 (to be added).

### A2.4 What A2 does not license
No BAM price-panel assembly for inferential use (barred permanently under this
design, not just pending). No re-opening of A2 to re-admit BAM to Fisher without a
new PAP-level amendment made before any further BAM analysis. BAM's descriptive
content may still be assembled and reported (dose + measured moves), consistent with
A1.2/A1.3, once PI confirms this amendment.

**PI confirmation:** SIGNED (2026-07-15). "Your reading of 'collapse to triviality' is
exactly my intent. The 2/5 = 0.40 floor is a mathematical certainty — no data could
rescue it — so BAM's TTF-only inferential entry is undefined, full stop." A2 is now
LIVE: BAM is Tier 2 descriptive (Cape dose + Apr24 TTF onset move + weekly-Bulletin
gasoil move, all narrative); A1's window/contract mechanics retained as descriptive
methodology; no BAM Fisher-eligible re-entry without a new pre-observation amendment.

---

## Amendment A3 — Panama exposure-set freeze + window/pre-anchor (PROPOSAL, 2026-07-15 — awaiting PI sign-off)

**Trigger:** PI ruling 2026-07-15, "Panama price-panel assembly — AUTHORIZED as the
next concrete step," with the standing rule to freeze the exposure set at sign level
BEFORE examining any Panama price data.

### A3.0 Window-shape check (run first, before any freeze — read-only, no price data)
PI directed using the already-detected window (2023-12-07 → 2024-03-05) "consistent
with" prior use, i.e. without necessarily re-deriving a BAM-style onset/drift split.
Before adopting that instruction uncritically, I checked whether Panama's detected
window suffers the same far-removed-plateau problem BAM's did. Pre-registered rule
(`code/scripts/panama_window_shape_check.py`): find the first date Panama's 90-day
rolling `n_total` falls 2 SD below its own trailing 120-day baseline (a Panama
analogue of BAM's ramp-start rule); compare the gap to the detected window's start.
**Result: crossing = 2023-12-17, detected window start = 2023-12-07 — gap = −10 days
(the crossing occurs 10 days INTO the window, i.e. essentially concurrent).** This is
categorically different from BAM's 161-day gap. **Conclusion: Panama's detected
window IS an onset-adjacent object, not a delayed plateau; no two-object split is
needed.** The single detected window is adopted as both the dose window and the
price event window, per PI's original instruction — now verified rather than
assumed.

### A3.1 Event window and pre-anchor
Event window: **2023-12-07 → 2024-03-05** (rule-derived: min-90-day-rolling
`n_total`, committed pre-registered rule from the dose-commensurability memo,
verified onset-adjacent per A3.0). Pre-anchor: last close on or before the day
before the window start, **2023-12-06** (flagship convention, matching Hormuz's
"last close ≤ pre-anchor cutoff" construction — no cumulative-drift baseline needed
here since A3.0 confirms this is an onset object, unlike BAM's Object 2).

### A3.2 Exposure-set freeze (sign level, BEFORE any Panama price is examined)
Routing-geography logic: Panama's exposure runs opposite to Hormuz/BAM/Suez — the
exposed commodities are **US-Gulf-origin exports to Asia-Pacific** that use the
canal to avoid the Cape Horn/Suez-reverse detour; a capacity-rationed canal raises
delivered cost/time for those specific flows and leaves non-US-Pacific-export
commodities untouched.
- **Exposed (predicted +, US-origin correct-instrument by construction):**
  Henry Hub (US natural gas — proxy for US LNG export economics; FLAGGED
  defensible-by-construction, since Henry Hub is a domestic benchmark and the
  Panama-routing channel to it is indirect — export-terminal congestion feeding
  back to domestic storage/pricing — weaker mechanism than a direct export price;
  disclosed, not hidden), propane (FRED `DPROPANEMBTX`, Mont Belvieu TX spot — same
  US-origin correct-instrument logic), corn (yfinance `ZC=F`, ROLL-UNVERIFIED per
  Step 3 of the directed-sequence report), soybean (yfinance `ZS=F`,
  ROLL-UNVERIFIED).
- **Unexposed (predicted ≈ 0, non-Panama-dependent basins):** Brent (Middle
  East/Europe-priced, not Panama-routed), TTF (European gas, not Panama-routed),
  gold (non-shipped numeraire, same construction as every other event), iron ore
  (Australia→China Pacific-direct route, does not transit Panama).
- **Excluded from Panama leg (ambiguous, pre-excluded rather than assigned):** WTI
  (some US crude does move via Panama to Asia, but predominantly via Suez/Cape on
  larger tankers due to the canal's tanker-size constraints — genuinely ambiguous,
  same treatment as Brent/wheat's exclusion from BAM), diesel (NY Harbor ULSD — US
  benchmark but Atlantic-basin delivery point, ambiguous Panama relevance), wheat
  (US wheat exports to Asia can route via either Pacific Northwest direct ports OR
  Gulf-via-Panama; no clean single-direction assignment). Exclusions pre-registered
  here to prevent post-hoc assignment, per standing discipline.

**Panel composition: n=8 (4 exposed, 4 unexposed)** — the same balanced 4-vs-4
structure as the flagship's JKM-free headline panel, giving an exact-RI floor of
C(8,4)=70, two-sided floor = 2/70 = 0.0286 (informative, unlike BAM's collapsed
n=5 panel).

### A3.3 Comtrade share-upgrade status (as of this amendment)
Per PI's paced-re-query ruling: any Comtrade-derived share that survives
verification upgrades that commodity's row from defensible-by-construction to
primary-anchored; any query that cannot be made to return a plausible figure
stays defensible-by-construction, logged as "Comtrade-attempted, unresolved." This
freeze binds at SIGN level regardless of Comtrade's ultimate resolution — Comtrade
may sharpen a magnitude/share value later, but does not change which commodities
are in the exposed/unexposed/excluded sets above.

### A3.4 What A3 does not license
No Panama price-panel assembly until PI signs. No revision of A3.2's exposed/
unexposed/excluded assignment after any Panama-window price is observed. No
re-derivation of the window (A3.1) after this sign-off.

**PI sign-off:** Treated as OPERATIVE under the batch authorization in PI's ruling of
2026-07-15 ("Panama price-panel assembly — AUTHORIZED as the next concrete step,"
followed by an explicit ordered sequence ending "HALT before computing the Fisher
combination"), which pre-approved this freeze as a step in that sequence rather than
requiring a separate resubmit-for-signature pause (unlike A1/A2, which needed two
correction rounds). Final confirmation requested alongside the standalone result in
this session's report — flagged explicitly rather than self-ratified without saying
so.

---

## Amendment A4 — Panama ACP corroboration check: two-outcome reading pre-registered (SIGNED, 2026-07-15)

**Trigger:** PI instruction, 2026-07-15, in advance of the ACP files being provided
next session: "pre-register that reading now so the corroboration check can't become
outcome-contingent when you run it."

**Rule (supersedes PAP §6's original "surface to PI / re-derive" language — see
`docs/followon/pap_skeleton.md` §6, updated in the same commit as this amendment):**
the Panama detected window (2023-12-07 → 2024-03-05) is **not contingent on the ACP
corroboration check's outcome, in either direction.**
- ACP announcements bracket the window → corroborating evidence, stated in the data
  section; window unchanged.
- ACP announcements do not bracket the window → disclosed caveat, stated in the
  limitations discussion; window unchanged; NOT a trigger to re-derive the window,
  re-run the Panama standalone estimate, or touch any already-completed result
  (`panama_standalone_*`, commit `630a800`; Henry-Hub LOO, commit `3a81d2a`).
- ACP unacquirable → logged in `docs/acquisition_failures.md`; window stands with the
  caveat, same disposition as "does not bracket."

**Why fixed now, before the files exist:** the corroboration check's only job is to
add or withhold one sentence of context around an already-locked, already-used
window. Fixing the reading before the ACP dates are seen removes any possibility that
next session's write-up favors one outcome's narrative over the other's.

**PI sign-off:** SIGNED (2026-07-15), given in the same message as the trigger
instruction.

**EXECUTED (2026-07-15):** ACP Advisories A-35-2023 and A-48-2023 acquired,
hashed, and provenance-filed (`docs/verification/acp_advisory_a35_2023.md`,
`acp_advisory_a48_2023.md`). Outcome: the announcements precede and progressively
tighten into the detected window — **corroborating** per the rule fixed above.
Written into `papers/followon/draft_v1.md` §4 exactly as pre-registered: window
unchanged, read as supporting evidence plus reinforcement of the anticipation
argument. Check closed.
