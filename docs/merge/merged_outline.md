# Merged outline — Hormuz + Follow-on as one JCM paper

**Status:** OUTLINE ONLY, per PI kickoff (2026-07-15). No prose, no LaTeX, no
figures generated this session. **HALT after this document for PI + Ali
sign-off before any writing begins.**

**Sources:** `papers/flagship/jcm/` (accepted-with-minor content, revised at
commit `0d9cf3a`, pending Ali's compile confirmation) and
`papers/followon/latex/` (frozen draft, formatted at commit `ab0318a`). Word
counts below are measured from the actual committed section files
(`wc -w`), not estimated from memory.

---

## What this merge cuts, and why it's stronger

Two "lean accept" papers become one strong paper by **subtraction**, not
concatenation. The follow-on's own honesty is what licenses the cut: because
Panama returned a null and BAM/Suez stayed descriptive, the follow-on never
had a second inferential leg to stand on independently — its real content
was always "here is how deep and well-identified Hormuz is, and here is how
far that specific result does *not* automatically travel." That is not a
second paper; it is the necessary honesty check on the first paper's
implicit generalization claim. Merging removes the follow-on's own
introduction, discussion, and framing scaffolding (which existed only
because it was a standalone submission) and keeps only the evidentiary
core: the reproducibility gate, the Panama null with its disclosed
fragility, the BAM/Suez descriptive readings, and the dose atlas. The
flagship's structural overlay and FX corroboration — real work, but
previously flagged by referees as scope creep off the critical path — move
to appendices, freeing the body to argue one thing well: Hormuz is a deep,
correctly-identified result, and its generalization is bounded by evidence
rather than assumed by silence. The Fisher combination, which both referees
independently flagged as decorative at N=2, is cut outright rather than
demoted, because a merged paper that discusses two events individually has
no need for it and keeping it invites exactly the "why is this here"
question that sank it as a follow-on section.

**Estimated main-body length:** raw combined body word count (excluding
appendices) is flagship 11,447 + follow-on 5,582 = 17,029 words across the
two current drafts, with real duplication in framing/methodology exposition
between the two introductions and the two descriptions of the exact-RI
machinery. Target for the merged body: **~13,000–15,000 words (~30–33 pages
at JCM's `elsarticle` preprint density)**, achieved by cutting the
duplicated framing, cutting Fisher entirely (~170 words but disproportionate
narrative weight), demoting the structural overlay's in-body prose from
~2,260 words to a ~150-word pointer paragraph, and tightening the follow-on's
own introduction/discussion (which together run ~1,900 words largely
re-arguing points the merged Section 6 will make once) into shared material
written once. Appendices absorb the structural derivation, the FX detail,
the wild-cluster audit, the nine-panel appendix, and replication overview —
roughly 2,400 words already in the flagship appendix, plus new appendix
material for BAM/Suez instrument-sweep detail currently in follow-on body
text (~800–1,000 words moved). **Total package (body + appendices): roughly
40–45 pages**, well short of a "60-page staple job."

---

## Section-by-section architecture

### 1. Introduction
- **Source:** unify `papers/flagship/jcm/sections/introduction.tex` (1,114
  words) and `papers/followon/latex/sections/introduction.tex` (538 words)
  into one.
- **Kept:** the flagship's event narrative (closure date, transit collapse,
  the four-largest-returns headline) as the opening hook — it is the
  strongest opening either paper has. The follow-on's framing move — "does
  this generalize, and what would it even mean to test that" — becomes the
  paper's second paragraph, motivating Sections 4–5 before they arrive.
- **Cut:** the follow-on's own recap of its four candidate events in
  narrative form (Houthi rerouting / Ever Given / Panama drought,
  ~150 words) — compressed to one sentence each, since Section 5 will
  introduce them properly. The follow-on's "the paper that results is
  smaller than the one we set out to write" paragraph (~200 words) — that
  meta-narrative belonged to a standalone submission explaining its own
  scope; in a merged paper the scope is simply what the paper is, stated
  once, not explained as a retreat.
- **Target length:** ~900–1,000 words (down from combined 1,652).

### 2. Setting, data, and the transit-collapse measure
- **Source:** `papers/flagship/jcm/sections/data.tex` (1,865 words),
  tightened.
- **Kept:** the $X_t$ construction from PortWatch AIS data, the exposure-share
  sourcing (IEA/Kiel/IFPRI), the nine/eight-commodity panel definition. This
  section now also functions as the shared infrastructure section for
  Section 5's dose atlas (same $X_t$ construction, same PortWatch source,
  reused not re-explained).
- **Cut:** none of substance; light trim of redundant restatement between
  paragraphs (flagship's `data.tex` runs long on exposure-share sourcing
  detail that can move partly to a table).
- **New:** one paragraph flagging that this same measurement pipeline is
  reused unmodified for three further events in Section 5 — forward
  pointer, not new content.
- **Target length:** ~1,600 words.

### 3. The Hormuz result (core)
- **Source:** `papers/flagship/jcm/sections/identification.tex` (1,306
  words) + `sections/results.tex` (2,691 words), merged and trimmed.
- **Kept, in full:** the exposed-vs-unexposed exact-RI contrast (floor
  $p=0.0286$), the anticipation placebo, the like-for-like spot-series
  robustness check, the instrument-heterogeneity defenses, and — explicitly
  per PI instruction — **the term-structure/convenience-yield evidence
  (flagship §4.5)** kept in full as the strongest measured object in either
  paper, co-headlined as it was in the flagship's own accepted revision.
- **Cut:** the flagship's own within-energy-gradient robustness subsection
  can compress (it's a null-result disclosure already, ~400 words → ~200),
  since the merged paper's Section 5 will carry a second, larger
  null-result discussion and doesn't need two full treatments of "here is a
  null and here is why it doesn't hurt us" in the same paper at full length.
- **Target length:** ~3,200 words (down from combined 3,997), the paper's
  longest and most load-bearing section.

### 4. Does it generalize? The reproducibility gate
- **Source:** `papers/followon/latex/sections/design.tex` (881 words).
- **Kept, nearly in full:** the outcome-instrument reproducibility gate
  definition, the source-by-source sweep (EEX/DBnomics/EU Weekly Oil
  Bulletin/Nasdaq Data Link/OpenBB/UN Comtrade), the Tier 1/Tier 2 sort, and
  the BAM panel-collapse arithmetic (exact-RI floor $=0.40$ at $n=5$) as the
  "a gate that only checks instrument quality can still admit an
  uninformative event" point — this is genuinely novel apparatus and stays
  intact.
- **Reframed, not cut:** the section's opening currently argues the gate as
  a standalone methodological contribution ("we therefore introduce...").
  In the merged paper it is framed explicitly as *serving Section 3's
  question* — the apparatus built to test whether Hormuz generalizes, not a
  free-standing contribution presented for its own sake. One sentence of
  reframing, not new content.
- **Target length:** ~750 words.

### 5. The multi-event attempt
- **Source:** `papers/followon/latex/sections/panama.tex` (1,539 words) +
  `sections/descriptive.tex` (731 words) + `sections/atlas.tex` (217 words),
  merged into one section with subsections.
- **5.1 Panama (Tier 1, null).** Kept: the rule-derived window and its
  onset-adjacency verification, the ACP corroboration (kept in full — it's
  primary-sourced, cheap, and directly supports the "anticipated shock"
  reading), the frozen exposure set and its table, the null result itself
  (β, exact $p$, WCR), the Henry Hub leave-one-out. **Changed per judge
  feedback:** Henry Hub's LOO is reported as a disclosed sensitivity check
  in one paragraph, not the extended tension-and-defense treatment it
  currently gets (~400 words → ~150); the "why a null doesn't impeach
  Hormuz" argument (currently ~450 words of load-bearing rhetoric) is
  cut to a plain 3–4 sentence bounding statement — the full argument moves
  to Section 6, where it belongs once, not twice. Corn/soybean fragility
  stays disclosed but the "correctly signed" phrase is used once, not
  repeated as if it substitutes for significance.
- **5.2 Bab-el-Mandeb and Suez (Tier 2, descriptive).** Kept in full at
  roughly current length: the sharp "absence of measurement is not
  evidence of absence of effect" sentence, the TTF contract-selection
  detail (compressed — the full DBnomics coverage/roll-boundary narrative
  moves to an appendix, keeping only the result and the fact that it was
  verified), the Suez blockage dates now primary-sourced (UK P&I Club +
  SCA).
- **5.3 Four-event dose atlas.** Kept as-is (217 words is already tight);
  becomes the section's closing exhibit, explicitly framed as the
  "measurement generalizes" half of the paper's thesis, contrasted directly
  against 5.1/5.2's "inference mostly doesn't."
- **Cut:** BAM's full DBnomics contract-selection prose (~350 words) →
  appendix, keeping a one-sentence summary in body.
- **New analysis needed (Phase 2, not run this session):** a **power
  calculation for Panama** — what effect size, at conventional power
  (80%, $\alpha=0.05$), the $n=8$ binary exact-RI design could detect,
  computed from the committed Panama panel's residual variance. This
  converts "the design is underpowered for a shallow shock" from narrative
  claim into a quantified one, as the second referee requested. Cheap: uses
  only the already-committed `panama_standalone_panel.csv`
  (`results/exploratory/followon_scoping/`, commit `630a800`) — no new
  acquisition. Flagged here; not run in this outline-only session.
- **Target length:** ~1,700 words (down from combined 2,487, before
  accounting for the new power-calculation paragraph, which adds ~100–150
  words once written).

### 6. What one deep event and one null bound
- **Source:** merges `papers/flagship/jcm/sections/discussion.tex` (1,459
  words) + `papers/followon/latex/sections/discussion.tex` (545 words) +
  `sections/limitations.tex` (387 words).
- **Kept:** the flagship's own honesty apparatus (observational-equivalence
  caveat, single-event bound, within-energy null) and the follow-on's core
  argument for why Panama's null doesn't impeach Hormuz — but now stated
  **once, at plain-bounding-statement weight**, absorbing the trimmed
  version deferred from Section 5.1. The free-data-ceiling statement
  (Bab-el-Mandeb/Suez: absence of measurement ≠ absence of effect) is
  restated here as the section's closing methodological legacy point,
  mirroring its Section 5 opening.
- **Cut:** the follow-on's "this is a better/more credible paper than a
  forced four-event confirmation" self-congratulatory framing (~300 words)
  — appropriate for a standalone paper defending its own scope choice to a
  referee; redundant in a merged paper where the scope was never in
  question because Hormuz already stands on its own in Section 3.
- **Target length:** ~1,300 words (down from combined 2,391).

### 7. Conclusion
- **Source:** `papers/flagship/jcm/sections/conclusion.tex` (462 words),
  lightly extended with one paragraph on the bounded-generalization finding
  and the reusable reproducibility-gate/dose-atlas deliverables.
- **Target length:** ~600 words.

---

## Cut entirely (not demoted, not appendixed)

- **Fisher cross-event combination** (`papers/followon/latex/sections/
  fisher.tex`, 169 words + its supporting artifact
  `fisher_hormuz_panama.txt`). Both referees flagged it as decorative/
  uninformative at $N=2$. In the merged paper, Hormuz and Panama are each
  discussed on their own terms (Sections 3 and 5.1); there is no remaining
  reason to pool them, and keeping the pooling — even in an appendix —
  invites the same "why is this here" question that flagged it in review.
  **The underlying committed artifact stays in the replication package**
  (nothing is deleted from `results/`) but is not referenced in the
  manuscript.

---

## Appendices

| Appendix content | Source | Treatment |
|---|---|---|
| Structural overlay (Alquist–Kilian inventory-demand calibration) | `papers/flagship/jcm/appendix.tex` §"Structural model derivation" (part of the 2,403-word appendix) | Compressed appendix version retained; **one-paragraph pointer in Section 3 body at most** (per PI instruction — referee already flagged this as "unidentified by their own admission, eats 8 pages"; must not be in the critical path) |
| FX / gold–yen safe-haven analysis | `papers/flagship/jcm/sections/discussion.tex`, subsection "Gold, the yen, and the safe-haven prior" (verified location; not a separate numbered section) | Short body paragraph (~100 words, corroborating color only) + appendix detail |
| Wild-cluster bootstrap audit | flagship appendix | Kept as appendix, unchanged |
| Pre-specified nine-commodity panel | flagship appendix | Kept as appendix, unchanged |
| Replication package overview | flagship appendix | Kept as appendix, extended to cover the follow-on's Panama/BAM/Suez replication material in the same package description |
| BAM TTF contract-selection detail (DBnomics coverage + roll-boundary diagnostic) | follow-on `sections/descriptive.tex` | New appendix subsection; body keeps only the verified result |
| Outcome-instrument sweep detail (full source-by-source table: EEX/DBnomics/EU WOB/Nasdaq/OpenBB/Comtrade reachability) | `docs/followon/outcome_instrument_sweep.md` | New appendix table — currently only summarized in follow-on body prose; the full sweep belongs in an appendix as replication-package documentation, not body argument |
| Panama exposure-set table, BAM/Suez descriptive-dose table | follow-on `tables/*.tex` (already generated as committed LaTeX fragments) | Move into the relevant appendix or keep in-body at Section 5 — **decide at Phase 2**, flagged here as an open placement call, not a content question |

---

## Judge-driven fixes — checklist mapped into the outline above

- [x] **Cut Fisher entirely** — see "Cut entirely" above. Not demoted, not appendixed.
- [x] **Henry Hub** — disclosed sensitivity check only (Section 5.1), one paragraph, not load-bearing.
- [x] **Soften "null doesn't impeach Hormuz"** — trimmed to a plain bounding statement in 5.1, full argument stated once in Section 6.
- [ ] **Power calculation for Panama** — flagged as new Phase 2 analysis (Section 5, "New analysis needed"), not run this session. Uses only committed data.
- [x] **Corn/soy fragility** — kept disclosed, "correctly signed" used once not repeated.

---

## What is NOT changing (per PI instruction, restated for the sign-off record)

- Every number stays traceable to its already-committed artifact (flagship
  frozen panel; follow-on Panama/dose-atlas/BAM-gate artifacts). No
  re-derivation, no re-estimation, in this outline or the writing phase
  that follows it.
- The honest-null spine (Panama) and the reproducibility-gate contribution
  are preserved intact in substance — this outline re-houses and compresses
  their *presentation*, not their content or conclusions.
- Claim ceiling, unchanged from both source papers' own discipline: the
  merged paper claims a deep, well-identified Hormuz result plus an
  honestly-bounded (not assumed) generalization finding. It does not claim
  the exposure-ordered-repricing method generalizes across chokepoint
  events.

---

## Open items for PI + Ali sign-off (not decided in this outline)

1. Target venue/framing confirmation: JCM, single paper, confident-core (A) — confirmed per kickoff, restated here for the record.
2. Placement call on the Panama-exposure-set and BAM/Suez-descriptive-dose
   tables (body vs. appendix) — flagged above, low-stakes, decide at Phase 2 kickoff.
3. Author list — the follow-on's own draft never specified one (flagged in
   the prior LaTeX-formatting session); the merge should settle this once,
   here, rather than carry the placeholder forward again.
4. Confirm the Phase 2 sequencing: does the power calculation run before or
   after prose drafting begins? (Recommend before, since a null power
   result could change how strongly Section 5.1's fragility disclosure is
   worded — but this is a scheduling call, not decided here.)

**HALT. No prose, no LaTeX, no figures generated this session, per instruction.**
