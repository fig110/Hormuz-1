# Gas-placebo turn — REDRAFT (harder concession; routed to PI; NOT locked)

- **Scope**: `flagship` framing draft (under `code/13_largeN/`)
- **Session date**: 2026-06-09 (Shape B build session 4)
- **Status**: **DRAFT ONLY.** Manuscript intro ¶4 and §4.2 body are **unchanged** this session; this file holds the proposed rewrite for the PI manual edit before it locks.
- **SUPERSEDES** `GAS_PLACEBO_TURN_DRAFT.md` (session 2). That draft's de-escalation pivot is **dropped**: the de-escalation exhibit failed its confound screen (`code/13_largeN/corroboration/CONFOUND_SCREEN.md` — 2 clean windows < floor; OPEC+ Apr 5 contaminated Apr 7-8; Apr 17/21 collapsed). Do not lock or reuse the old draft.

## The harder concession (governing decision)

The within-gas three-benchmark comparison is conceded **entirely** as a clean-identification claim. It does **not** pivot to the de-escalation windows (they failed their screen) and it does **not** rest on the TTF-versus-JKM differential as a surviving clean landing, because that differential does not survive its own screen:
- **JKM is roll-unverified** in this paper's own panel (the $+34.14\%$ carries unverified roll injection; the paper flags it).
- The **gap is small** (TTF $+41.57\%$ vs JKM $+34.14\%$, ~7 points) and our leave-one-out shows dropping JKM moves the headline $\hat\beta$ by ~$7.4\%$.
- **Europe-vs-Asia demand** confounds the TTF-JKM gap and cannot be separated on one episode.

Landing the paper's most load-bearing concession on a small differential between a clean series and a roll-unverified one, confounded by demand, would put a thin number in the most important passage — one referee question from collapse. **The correct landing: concede the within-gas comparison as a standalone identification check entirely, and route the gas evidence's weight into the EXISTING §4.1 cross-section, where the gas benchmarks were always exposure-ranked points.** This introduces **no new exhibit and no new computation** — back to the spine that already exists and is already defended. The concession concedes more, claims less, and leaves nothing fresh to screen.

---

## Passage 1 — INTRO ¶4

### CURRENT (`sections/introduction.tex:14`)

> The within-commodity gas placebo **carries the cleanest piece of the identification**. … Henry Hub stays at $+0.07\%$; TTF moves $+41.57\%$; JKM moves $+34.14\%$. … A global macro co-movement reading cannot generate this pattern. **The only reading consistent with all three numbers is the chokepoint-exposure differential the design identifies.** We then overlay a calibrated single-period inventory-demand model …

### PROPOSED (draft)

> The three natural-gas benchmarks --- Henry Hub for U.S. domestic gas, TTF for European LNG, JKM for Asian LNG --- moved very differently at the event date ($+0.07\%$, $+41.57\%$, $+34.14\%$), and we initially read that three-way contrast as a clean within-market identification check. On reflection it is not one. The Henry Hub leg reflects U.S. market segmentation --- a landlocked, glut-priced benchmark that barely reacts to any global supply scare --- rather than an absence of Hormuz exposure, so the headline Henry-Hub-versus-LNG spread overstates the cleanly identified component. The Henry-Hub-excluded differential that remains, TTF versus JKM, is directionally consistent with the chokepoint reading but cannot be rested on either: JKM enters our panel as a roll-unverified series, the TTF-JKM gap is small, and Europe-versus-Asia demand differences cannot be separated from chokepoint exposure on a single episode. We therefore do not rest identification on the within-gas comparison. The gas benchmarks instead carry their weight as exposure-ranked points in the cross-sectional dose-response of Section~\ref{sec:res-cross}, where TTF's and JKM's large moves and Henry Hub's near-null are consistent with the exposure ordering --- suggestive within-market texture, not a standalone identification check. We then overlay a calibrated single-period inventory-demand model …

(The structural-overlay sentences that follow are unchanged; only the gas-placebo lead is demoted. Note: the stray $96.2 / 3.8$ point figure later in this same paragraph is handled separately when this passage locks --- defer to Table~\ref{tab:struct-decomp} per the §5/§6 bounded language.)

---

## Passage 2 — §4.2 BODY (`sections/results.tex`, the "within-market identification check" ¶)

### CURRENT (`sections/results.tex:68`)

> **This is the within-market identification check.** … It is three numbers from the same commodity class observed over the same window. **The argument is that the three numbers cannot be reconciled with any account in which Hormuz played no role.** The Henry Hub leg is the in-sample placebo …

### PROPOSED (draft)

> We do not read this three-way contrast as a standalone identification check, although our first pass did. One leg is not clean: the Henry Hub return reflects the structural segmentation of U.S. gas --- a landlocked, glut-priced benchmark that does not arbitrage with seaborne LNG at daily frequency and barely reacts to any global supply scare --- so the headline Henry-Hub-versus-LNG spread overstates the component a chokepoint reading can claim. The differential that survives excluding Henry Hub, TTF versus JKM, is directionally consistent with the chokepoint reading but we do not rest on it: JKM is roll-unverified in our panel (Section~\ref{sec:data-panel}), the gap is small, and Europe-versus-Asia demand cannot be separated from chokepoint exposure on one episode. The gas benchmarks earn their place in the evidence not here, as a standalone check, but in the cross-sectional dose-response of Section~\ref{sec:res-cross}, where Henry Hub sits at $s_c = 0$ and the two LNG benchmarks at $s_c = 0.20$ and $0.25$: their event-window moves are consistent with that exposure ordering. We treat the within-gas comparison as suggestive within-market texture that motivates the cross-section, not as identification in its own right.

(The three-number table and the JKM ROLL-UNVERIFIED caveat paragraph are unchanged; both are already honest.)

---

## Flags for the PI edit

1. **The concession now concedes the whole within-gas check.** Verify this does not read as "the gas evidence is worthless" --- it is not: the same gas benchmarks remain exposure-ranked points in the §4.1 cross-section (Henry Hub the $s_c=0$ anchor), which is defended. The draft routes the weight there explicitly; confirm the routing reads as relocation, not deletion.
2. **No "weakened-but-real standalone TTF-JKM landing"** (the session-2 draft's error) survives: TTF-JKM is named directionally-consistent-but-not-rested-on, with all three reasons (roll-unverified, small gap, demand confound). Confirm no later edit reintroduces it as a standalone result.
3. **"Consistent with" / "suggestive texture," never "identifies / confirms / cleanest piece."** Verify on lock.
4. **No new exhibit, no new computation, no de-escalation windows** appear in either passage. Confirmed by construction. The de-escalation extension is named only as a limitation (§6.3, added this session), with the OPEC+ Apr 5 confound cited.

## What this draft does NOT change

- Any number. Framing only.
- The three-number table and JKM caveat paragraph (untouched).
- The manuscript files --- `introduction.tex` ¶4 and `results.tex` §4.2 body are **unchanged** this session, pending the PI edit.
