# Gas-placebo turn — DRAFT (routed to PI; NOT yet locked into the manuscript)

- **Scope**: `flagship` corroboration framing (draft note under `code/13_largeN/`)
- **Session date**: 2026-06-09 (Shape B build session 2)
- **Status**: **DRAFT ONLY.** The manuscript passages (intro ¶4, §4.2 body) are **unchanged** this session. This file holds the proposed rewrite for **PI manual edit before it locks.** It is the load-bearing edit (conceding well vs conceding too much), so it does not auto-commit into the prose.
- **Built to** `CORROBORATION_SPEC.md` and the four binding constraints A–D in the session brief.
- **Contingency**: the de-escalation clauses below presuppose the corroboration exhibit is built (it is not yet — data acquisition is blocked, `DATA_ACQUISITION_SPEC.md`). The PI locks this passage **after** the exhibit exists; until then the de-escalation sentences are placeholders for a result not yet produced. Flagged inline.

---

## Passage 1 — INTRO ¶4

### CURRENT (in `sections/introduction.tex:14`)

> The within-commodity gas placebo carries the cleanest piece of the identification. Three natural-gas series with the same product physics --- Henry Hub … TTF … JKM --- move differently at the event date: Henry Hub stays at $+0.07\%$; TTF moves $+41.57\%$; JKM moves $+34.14\%$. Same product class, three benchmarks, differential exposure to the chokepoint, three drastically different responses. A global macro co-movement reading cannot generate this pattern. **The only reading consistent with all three numbers is the chokepoint-exposure differential the design identifies.** We then overlay a calibrated single-period inventory-demand model …

Problem: "the cleanest piece of the identification" + "The only reading consistent … is the chokepoint-exposure differential" presents the three-way gap as clean identification, with no segmentation concession.

### PROPOSED (draft)

> The within-commodity gas comparison is informative but must be read with care. Three natural-gas benchmarks of the same product physics moved very differently at the event date: Henry Hub $+0.07\%$, TTF $+41.57\%$, JKM $+34.14\%$. The headline contrast --- a roughly five-hundred-fold gap between Henry Hub and the two LNG benchmarks --- **overstates the cleanly chokepoint-identified component**, because the Henry Hub leg reflects U.S. market segmentation as much as an absence of Hormuz exposure: it is a landlocked, glut-priced benchmark that barely reacts to any global supply scare, chokepoint or otherwise. What is *not* segmentation is the smaller TTF-versus-JKM differential: both are import-priced global LNG benchmarks that differ mainly in delivery route and hence in chokepoint exposure, so their gap is weakened-but-real exposed-versus-exposed evidence rather than a segmentation artefact. Because the cross-benchmark gap cannot **by itself** identify the chokepoint effect, we corroborate it with narrow de-escalation windows in which the segmentation background is held fixed and only Hormuz-exposed commodities move on the news; across each of four such windows the cross-sectional exposure slope carries the predicted sign with the zero-exposure controls flat --- **consistent with** the chokepoint-exposure reading. We then overlay a calibrated single-period inventory-demand model …

---

## Passage 2 — §4.2 BODY (the two paragraphs after the three-number table)

### CURRENT (in `sections/results.tex`, ¶ after the gas table + the "within-market identification check" ¶)

> … The differential cannot plausibly be attributed to global macro conditions: such conditions would move all three legs together. **The natural attribution is the variable in which the three legs actually differ --- Hormuz exposure.**
>
> **This is the within-market identification check.** … It is three numbers from the same commodity class observed over the same window. **The argument is that the three numbers cannot be reconciled with any account in which Hormuz played no role.** …

Problem: "within-market identification check" + "cannot be reconciled with any account in which Hormuz played no role" is the strongest over-claim; no HH-segmentation concession, no corroboration turn.

### PROPOSED (draft)

> The differential is suggestive, but one leg of it is not clean. The Henry Hub leg reflects the structural segmentation of U.S. gas --- a landlocked, glut-priced benchmark that does not arbitrage with seaborne LNG at daily frequency and barely reacts to any global supply scare --- so the headline Henry-Hub-versus-LNG spread overstates the component a chokepoint reading can claim. The segmentation, not the chokepoint, carries part of that gap. What survives the concession is the narrower TTF-versus-JKM differential: both are import-priced global LNG benchmarks, arbitraged through the same seaborne market, differing mainly in delivery route and therefore in Hormuz exposure. That smaller differential is weakened-but-real exposed-versus-exposed evidence, and it is the part of the three-way comparison the design can lean on.
>
> Because the cross-benchmark gap cannot by itself identify the chokepoint effect, we corroborate it directly, in a setting where the segmentation background is held fixed. In four narrow de-escalation windows --- dates on which Hormuz-relevant tension visibly eased (Section~\ref{sec:disc-method}/corroboration) --- only the exposed commodities should move if the chokepoint reading is right, and the zero-exposure controls should not. We report each window individually: in **each** of the four, the cross-sectional exposure slope carries the predicted sign (more-exposed commodities fall more on the good news) with the controls (gold, wheat) flat. This is a sign-and-flatness consistency across four separately-reported windows, **not** a pooled estimate: the same nine commodities recur across the four windows and are cross-correlated, so the windows are four correlated replications from one conflict, not thirty-six independent commodity-events. The de-escalation evidence is **consistent with** the chokepoint-exposure reading; it does not, and is not asked to, recover the identification the Henry Hub concession surrenders.

---

## Conceding-well vs conceding-too-much — FLAGS for the PI edit

These are the spots where the line between an honest concession and an empty-paper over-concession was hardest to set. The PI edit should focus here.

1. **Magnitude of the HH concession.** Draft says the headline spread "overstates the cleanly chokepoint-identified component" and Henry Hub "reflects segmentation **as much as** an absence of Hormuz exposure." That is calibrated to concede the *leg*, not the placebo. **Risk if pushed further:** "the gas placebo is segmentation" throws away the TTF-JKM signal and reads as empty. **Risk if softened:** a referee who knows U.S. gas segmentation reads it as evasive. The current wording is deliberately at the concede-the-leg-keep-the-differential midpoint — PI to confirm it sits there.

2. **Strength of the TTF-JKM survival claim.** Draft: "weakened-but-real exposed-versus-exposed evidence … the part of the three-way comparison the design can lean on." Is "the design can lean on" too strong for a single same-currency same-window two-point differential carrying the JKM ROLL-UNVERIFIED caveat? Consider softening to "the part that is not explained away by segmentation." PI judgment.

3. **"Consistent with," never "confirms" (constraint B).** Draft uses "consistent with" in both passages and explicitly states the corroboration "does not … recover the identification the … concession surrenders." Verify no later edit reintroduces "confirms / establishes / recovers."

4. **Per-window, not pooled (constraint C).** Draft states "four correlated replications from one conflict, not thirty-six independent commodity-events" and "**not** a pooled estimate." This is the load-bearing anti-pooling sentence. **Do not** let any subsequent draft add a t-stat, an N=36, or a pooled slope.

5. **Sequencing.** The de-escalation clauses presuppose the corroboration exhibit (not yet built — acquisition blocked). If the PI wants to lock the segmentation concession *before* the exhibit is built, the de-escalation sentences should be held back (the concession can stand alone as a limitation only if immediately followed by "we corroborate this below" — a standalone concession is forbidden per constraint D, so the concession should not lock until the corroboration it licenses exists).

## What this draft does NOT change

- The three-number table and the JKM ROLL-UNVERIFIED caveat paragraph (already honest; untouched).
- Any number. This is framing only; no figure is altered.
- The manuscript files — `introduction.tex` and `results.tex` gas-placebo passages are **unchanged** this session pending the PI edit.
