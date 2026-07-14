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
