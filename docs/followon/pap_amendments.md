# PAP amendments — follow-on multi-event paper (append-only)

Amendments to the tagged `followon-pap-v0.1`. Each entry is a PROPOSAL until it
carries an explicit PI sign-off line; only signed entries bind.

---

## Amendment A1 — BAM panel entry (PROPOSAL, 2026-07-15 — awaiting PI sign-off)

**Trigger:** PAP §5 gate VERDICT PASS (commit `9bb2d73`; 242 consecutive days above
m+2s vs rule ≥60; peak +89.6% vs rule ≥15%). Per §5, BAM enters the panel with the
Cape-excess rerouting dose, window/baseline set by this amendment.

### A1.1 Dose (as pre-registered at the gate)
Cape-of-Good-Hope excess transits over the fixed 2023-06-01→10-31 baseline, in % and
SD units, from the committed parent panel. Daily series committed as
`cape_daily_ramp.csv` (sha256 `ce47cb53…48ac2`, commit `9bb2d73`).

### A1.2 Analysis window (rule-derived, not hand-picked)
Pre-stated rule (docstring of `code/scripts/followon_bam_window_derive.py`, written
before running): ramp start = first day the 30-day rolling Cape mean exceeds m+2s;
event window = the maximal contiguous plateau containing the peak with R ≥ 0.90·peak.
**Dates the rule yields (measured):** ramp start **2024-02-21**; peak **2024-08-08**;
event window = peak plateau **2024-07-31 → 2024-08-14** (15 days).
Artifact: `results/exploratory/followon_scoping/bam_window_derivation.txt`.

### A1.3 Pre-anchor (convention-consistent with the dose)
Price pre-anchor = last close on or before **2023-10-31** — the endpoint of the same
fixed pre-disruption baseline the gate used. No convention switch between dose and
price analysis. Because the event is anticipated/gradual, the H5 secondary hypothesis
applies: the ramp between anchor and window is *reported* (announcement-to-event
contrast), not assumed away.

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
attenuated** exposed-vs-unexposed contrast relative to Hormuz, possibly concentrated
in freight-sensitive spreads rather than outright price levels. An attenuated
magnitude is the *prediction*, not a failure; under H3 (ordering) BAM's |δ| is
predicted to rank below Hormuz's. This is stated now so the Fisher combination's
later interpretation cannot be accused of rationalizing a weak BAM result ex post.

### A1.6 What A1 does not license
No BAM price-data assembly until PI signs this amendment. No revision of A1.4 after
any BAM-window price observation. No freight-rate acquisition (out of scope; the dose
is the committed Cape series).

**PI sign-off:** ______ (pending — HALTED)
