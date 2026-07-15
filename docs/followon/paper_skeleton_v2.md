# Follow-on paper — revised skeleton (v2, post-tiering, 2026-07-15)

**Status:** planning document for PI review. NOT manuscript prose — no text below is
intended for direct use in `papers/`; it is a structural map to be approved before any
prose is written. Supersedes the provisional "2-3-or-4-event Fisher paper" framing
from earlier sessions.

**One-line reframing (per PI, 2026-07-15):** the paper's claim shrinks honestly from
"the method generalizes across chokepoint events" to "the method is demonstrated
deeply on one event, applied transparently and pre-registered to three others, and
its external-validity boundary is mapped rather than assumed."

**REFINEMENT 3 (PI, 2026-07-15) — abstract claim ceiling, locked BEFORE any prose is
drafted, binding on §1/abstract when it is written last:**
- No sentence in the abstract may imply pooled multi-event identification.
- Panama appears in the abstract as a **null replication** (stated as a finding),
  not omitted and not softened into an aside.
- **The Fisher combination does NOT appear in the abstract at all** — it is
  secondary and under-powered by the paper's own §7/§9 framing and does not belong
  in the headline.
- The abstract leads with what is solid: the Hormuz deep result, and the
  measurement/reproducibility architecture (the outcome-instrument gate, the dose
  atlas) as the paper's second pillar.
- **Write the abstract to the body, never the reverse** — it is drafted last, after
  §2–§6 are fixed, specifically so it cannot drift upward from what the finished
  sections actually show.

---

## Section map

**1. Introduction**
- Motivating question: does a cross-sectional exposure-ordered repricing design,
  validated on Hormuz 2026 (the flagship), generalize to other chokepoint
  disruptions?
- Framed as a methods contribution with an honest scope: one deep result, one
  pre-registered null replication, two data-availability-limited descriptive cases,
  and — as the actual deliverable — a transparent map of where public,
  free, reproducible outcome-instrument data does and doesn't support inference.
- State up front (not buried): the paper does NOT claim the design generalizes; it
  reports where it was tested and what was found, including a boundary case where
  it did not replicate.

**2. Design and the outcome-instrument reproducibility gate**
- The core method (inherited from the flagship): exposed-vs-unexposed exact-RI
  contrast, restricted-null WCR corroboration, pre-registered exposure sets.
- NEW methodological contribution: the outcome-instrument reproducibility gate
  itself — correct-instrument (basin/mechanism match) and roll-clean/genuine-spot
  requirements, applied uniformly across four candidate events, with the full
  source-by-source reachability sweep as an appendix (`outcome_instrument_sweep.md`
  content). This is presented as a template other researchers can reuse for their
  own candidate events, not just a filter that happened to apply here.
- The four-tier outcome: Hormuz (Tier 1, primary), Panama (Tier 1, standalone —
  outcome: null), BAM (Tier 2, descriptive — TTF leg locked but panel collapses by
  construction), Suez (Tier 2, descriptive — no Fisher-eligible leg survives).

**3. Hormuz 2026 — the inferential core**
- Unchanged from the flagship: frozen binary contrast β=+0.2485, exact RI
  p=0.0286 (floor), WCR corroboration, all flagship robustness carried over by
  reference (not re-derived).
- This section's job in the follow-on paper is short: establish it as the anchor
  against which Panama's replication attempt and BAM/Suez's descriptive readings
  are compared, not to re-argue it.

**4. Panama 2023-24 — a pre-registered replication attempt that returns null**
- Full pre-registration trail: dose detection (min-90d-rolling n_total, rule fixed
  before any price data), window-shape verification (onset-adjacent, gap=−10d, NOT
  a delayed-plateau artifact), exposure-set freeze at sign level BEFORE any price
  observation (A3), coverage verification before estimation code was written.
- The result, reported as the finding, not softened: β=+0.0346 (correctly signed),
  exact RI p=0.7714, restricted-null WCR p=0.7443 — **not significant**.
- Leave-one-out disclosure: the two ROLL-UNVERIFIED legs (corn, soybean — no
  free fixed-contract source exists on any platform probed) both move β by >20%
  under the flagship's own fragility threshold (+27.5%, +38.5%), though neither
  flips sign. Reported as an honest limitation, not smoothed over.
- Descriptive-only observation (per PI's bounded exception): unexposed TTF moved
  −27.9% over the window, a large but plausible winter-2023/24 European gas price
  decline. Noted in text as a feature of the window; **explicitly not used to
  re-weight, exclude, or re-specify anything** — the null stands as computed.
- Candidate explanations offered, NOT claimed as identified (single-event
  limitation, same discipline as Hormuz's own observational-equivalence
  caveat): (i) Panama's shock is anticipated/gradual (drought-driven, forecastable)
  vs. Hormuz's sudden unanticipated closure — the design's exact-RI construction may
  be better suited to sharp discrete shocks; (ii) Panama's exposed set is
  agricultural/energy-adjacent rather than the tightly energy-complex-linked set at
  Hormuz, which may carry weaker or noisier commodity-specific transmission;
  (iii) capacity rationing (partial, continuous) may simply produce a smaller true
  effect than a supply cut (near-total closure). The paper states these as
  candidates a single event cannot adjudicate between — this is the honest limit,
  explicitly not resolved.
- Framing sentence (per PI, verbatim intent): "the sharp Hormuz result does not
  automatically generalize to any chokepoint closure — it appears cleanly for a
  deep, sudden, energy-supply shock and does not appear, on this measurement, for a
  shallow, anticipated, capacity-rationing one."
- **REFINEMENT 2 (PI, 2026-07-15) — pre-empt the "your method returns null, why
  trust it on Hormuz" attack, explicitly, in this section (not deferred to §8):**
  Hormuz and Panama differ on three axes simultaneously — shock depth (Hormuz's
  transit-loss dose is measured at ~4.1–4.5 SD below baseline vs. Panama's
  ~1.2–2.3 SD, `dose_atlas_final.csv`), anticipation (Hormuz's pre-closure placebo
  is FLAT, flagship Gate A, commit `d0fc2a5`; Panama's restriction was
  drought-driven and forecastable), and exposure-set composition (tightly-linked
  energy complex vs. agricultural/energy-adjacent). A null on a shallower,
  anticipated, structurally different shock is **consistent with a working method
  meeting a weak shock**, not with an unreliable method — and is the outcome a
  working exact-RI design SHOULD produce when the true effect is small: it should
  not manufacture significance from noise. State explicitly that distinguishing
  "weak shock" from "method failure" is exactly what a third, independent event
  would resolve, and that this paper does not have the third event yet. This
  argument belongs in §4 as the section's own defense, reinforced (not repeated) in
  §8's summary.

**5. Bab-el-Mandeb 2024 and Suez 2021 — descriptive tier**
- BAM: Cape-of-Good-Hope excess-transit dose (PAP §5 gate, PASS, clean mathematical
  criterion fixed before inspection); the TTF onset-window move (Apr24 fixed
  contract, roll-clean, locked) is small and slightly negative (−0.79%); reported
  narratively with the panel-collapse arithmetic shown transparently (why n=1
  can never be Fisher-eligible, not just asserted).
- Suez: the 2021 blockage dose (well-measured, brief and severe by the day, muted
  by the window); diesel/gasoil descriptive move from the EU Weekly Oil Bulletin
  (weekly, disclosed frequency/instrument-type mismatch); no inferential claim.
- Both sections are short and honest about *why* they stopped at descriptive: the
  specific instrument gap (2021 TTF unavailable at any free reproducible source;
  gasoil has no free exchange-traded instrument anywhere probed) is named, not
  gestured at.
- **REFINEMENT 1 (PI, 2026-07-15) — sharp, load-bearing sentence, not a footnote:**
  somewhere prominent in this section (opening or closing paragraph, not buried),
  state plainly: **"We draw no inference about Suez's TTF response or BAM's
  gasoil response; we could not construct a reproducible instrument for either,
  and absence of measurement is not evidence of absence of effect."** Keep the
  data-availability framing (correct, per the sweep) but make it stark and
  explicit rather than softly implied — a careless reader must not be able to
  read Tier 2 as "no effect."

**6. The four-event dose atlas**
- One consolidated table/figure (`dose_atlas_final.csv`): window, shock type,
  anticipated y/n, tier, transit-loss magnitude (%, SD units) for all four events,
  regardless of Fisher-eligibility.
- This is presented as a standalone contribution independent of the inferential
  results — a reusable measurement of chokepoint disruption magnitude across
  heterogeneous shock types, useful to future researchers even where this paper's
  own inference stops.

**7. Cross-event pooling — Hormuz x Panama Fisher combination (secondary)**
- Stated plainly as secondary and under-powered BEFORE the number is given: K=2,
  H2 sign floor 0.25, H3 ordering floor 0.5.
- The number: χ²(4)=7.6297, combined p=0.1061 — reported once, with the reading
  that it pools one significant and one null event and is therefore uninformative
  as a standalone claim.
- No claim of "the design generalizes" or "routing effects replicate" is made from
  this number, consistent with PAP §9 and the memo's original Option-C
  identification-cost statement (never a pooled elasticity, never more than the
  evidence supports).

**8. Discussion — the methodological contribution, stated as such**
- The paper's actual deliverable is the reproducibility-gated tier map plus one
  clean replication attempt with an honest null, not a four-event confirmation.
- Explicit statement (per PI): a forced four-event pool built on mismatched
  instruments would have been the *less* credible paper; the process that produced
  a null it couldn't wish away is what makes the significant Hormuz result
  credible by association — the paper earns trust by showing what it does NOT
  find, not only what it does.
- Future-event guidance: the outcome-instrument gate and the dose-measurement
  pipeline are now templated (all code/scripts, all pre-registered rules) so the
  marginal cost of testing a fifth event is data assembly, not method-building —
  echoing the flagship's own closing framing.
- Reinforce (briefly, not re-argue) REFINEMENT 2 from §4: the Panama null is
  consistent with a working method meeting a weak, anticipated shock, not with an
  unreliable method; a third event is what would resolve "weak shock" vs. "method
  fails," and this paper does not have it.

**9. Limitations**
- Single-event-per-tier bounds: even Panama's "replication" is one event: its null
  doesn't establish that the design never generalizes, only that it didn't here.
- Free-data ceiling: several instrument gaps (2021 TTF, any gasoil exchange future)
  are DATA-AVAILABILITY limits, not necessarily EFFECT-ABSENCE — Suez and BAM might
  show something on paid/institutional data this project didn't access; stated
  honestly as an open question, not resolved by assumption.
- Comtrade exposure-share upgrade is partial (magnitudes obtained, routing-share
  conversion not yet resolved) — Panama's shares remain largely
  defensible-by-construction with Comtrade magnitudes as corroboration, not a full
  primary-anchored upgrade.

---

## What changed from the prior (v1) skeleton framing
- Removed: "2-3-or-4-event Fisher paper" language implying the pooled combination
  is a load-bearing result.
- Added: Panama's null as a first-class section with its own honest weight, not
  folded into a robustness appendix.
- Added: explicit "what this paper earns by not overclaiming" framing in the
  Discussion, per PI's closing note this session.

## HALT
This skeleton is submitted for PI review before any manuscript prose is written.
No text has been added to `papers/flagship/` or any new `papers/followon*`
directory. Awaiting approval or revision direction.
