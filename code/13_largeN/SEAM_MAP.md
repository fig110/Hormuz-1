# SEAM MAP — flagship manuscript, post-five-session composition (read-targeting tool)

- **Scope**: `flagship` read-targeting reference (committed under `code/13_largeN/`)
- **Session date**: 2026-06-13 (Shape B — regenerate bundle + seam map)
- **Purpose**: target the PI's straight-through argument-integrity read at the three
  failure modes that five scoped single-session edits structurally could not check.
  This is a **read-targeting tool, not an edit list.** It says "look hardest here."
  It proposes no prose changes — those are the PI's call after the read.
- **Method**: built from `git log` / `git blame` per section + cross-reference grep
  (`code/scripts/seam_register_blame.py`, `code/scripts/verify_flagship_bundle.py`),
  not from re-judging prose tone.
- **NB on file location**: this is a *new* additive doc created at explicit PI
  instruction this session. The §15.3 read-only rule covers *editing existing*
  `code/13_largeN/*.md` gate docs; no existing gate doc was modified.

## Register legend (which session wrote in which voice)

| Register | Commits | Voice |
|---|---|---|
| `original` | `856afc7`, `eec802a`, `5d20d08`, `2dd4426`, `2eed1e7`, `c9d83bd`, `01bdb5f`, `71ec69b`, `5178603`, `e46c0c9` | original confident-method drafting |
| `path-A` | `7f75a50` | Path-A structural scale-back |
| `concession` | `ec987c3` (b2), `a37125a` (b3), `1881427` (b4), `5ae8de8` (b5) | harder-concession honest-scope |
| `mechanical` | `ce18950`, `4f81260`, `f2bce06` | ASCII/compile/figure-only (no register-bearing prose) |

---

## 2A — EDIT-SEAM TABLE (which seams to read hardest)

Per-section last register-bearing session, in paper order:

| # | Section | Registers present | Last concession touch |
|---|---|---|---|
| 1 | abstract | concession only | b2 `ec987c3` |
| 2 | introduction | original + concession | b5 `5ae8de8` (¶4), b2 `ec987c3` (¶6) |
| 3 | data | original + path-A | — (pre-pivot only) |
| 4 | identification | original only | — (**never touched post-pivot**) |
| 5 | results | original + path-A + concession | b5 `5ae8de8` (§4.2 only) |
| 6 | structural | original + path-A | — (pre-pivot only) |
| 7 | discussion | original + path-A + concession | b4 `1881427` |
| 8 | conclusion | original + concession | b4 `1881427`, b3 `a37125a` |
| 9 | appendix | original stub (empty bodies) | — |

### Section-boundary risk (setup in one section, payoff in the next, edited apart)

| Boundary | Sides (register) | Risk | Why |
|---|---|---|---|
| abstract → introduction | concession(b2) → concession(b5) | **LOW** | Both concession; abstract gas line is already soft ("consistent with a supply-disruption reading"). Aligned. |
| **introduction → data** | concession(b5) → original+path-A | **HIGH** | The intro's post-lock "what we identify" framing meets the pre-pivot data section. *Explicitly flagged by the task as the intro→body boundary.* Read whether intro ¶6's contribution list (see 2B-FLAG-2) still matches what the body delivers. |
| data → identification | original+path-A → original | **LOW** | Both largely pre-pivot/original; no cross-session payoff hinge here. |
| **identification → results** | original(pre-pivot) → concession(b5 §4.2) | **HIGH** | `identification.tex:32` forward-refs §4.2 as the place the in-sample placebo "disciplines itself within the event"; §4.2 now *opens by demoting* that check. See 2B-FLAG-1. Read the setup→payoff seam directly. |
| **results → structural** | concession/path-A(b5) → path-A+original | **HIGH** | §4 dose-response is the moment §5 calibrates against; the two were last edited in different sessions. Read that the §4.1 β the structural overlay matches is described identically on both sides. |
| **structural → discussion** | path-A → concession(b4) | **HIGH** | Scale-back structural close meets concession-voiced §6 limitations. Read for one-voice continuity across the §5→§6 hinge. |
| discussion → conclusion | concession(b4) → concession(b4) | **LOW** | Same session last touched both. Co-edited. |
| conclusion → appendix | concession(b4) → empty stub | **LOW** | Appendix bodies are empty (known-unfinished); no argument payoff to collide. |

### Internal (intra-section) seams to read hardest

| Internal seam | Registers | Risk | Why |
|---|---|---|---|
| **results §4.1 → §4.2** (`results.tex` L37→L68) | original/path-A setup → concession(b5) demotion | **HIGH** | *Explicitly flagged by the task.* §4.1 presents the cross-section confidently; §4.2 L68 demotes the within-gas comparison to "texture within" that cross-section. Internally consistent post-b5 (§4.1 does not over-promise the gas placebo as a standalone check), but the register *adjoins* here — read for tonal collision. |
| **introduction ¶4 → ¶6** (`introduction.tex` L14→L20) | concession-lock(b5) → concession(b2) | **HIGH** | ¶4 (b5) demotes the gas placebo; ¶6 (b2, *pre*-harder-concession) still co-bills "the within-commodity gas placebo" as a joint-identification leg. Same register name, different vintage, opposite claim. See 2B-FLAG-2. |

---

## 2B — REFERENCE RESOLUTION TABLE (orphaned-forward-reference scan)

**Mechanical `\ref`/`\eqref`/`\autoref`: 27/27 resolve** to a defined `\label` (0 broken;
`code/scripts/verify_flagship_bundle.py` + label/ref diff). **Cite keys: 28/28 resolve**
to a `references.bib` `@entry`. No broken cross-reference anywhere.

The flags below are **logical/prose** orphans — pointers whose *target changed meaning*
under a later session — which the mechanical `\ref` check cannot catch.

| Ref | Location | Points at | Verdict |
|---|---|---|---|
| "we will see in Section~\ref{sec:res-gas} that [Henry Hub's] event-window log return is +0.07% ... the cross-section ... disciplines itself within the event" | `identification.tex:32` (original, pre-pivot) | §4.2 gas placebo | **FLAG-1** — Henry-Hub-as-$s_c{=}0$-anchor role *survives* the demotion (§4.2 still anchors the cross-section on it), but the phrase "disciplines itself within the event" is pre-pivot confident-placebo voice and now points at a §4.2 that *opens* "We do not read this three-way contrast as a standalone identification check." Setup reads stronger than the payoff now delivers. |
| "identified within a single event by jointly using the cross-sectional dose-response coefficient, **the within-commodity gas placebo**, the futures-curve ... and the IEA emergency release" | `introduction.tex:20` (concession b2, *pre*-harder-concession) | the four identifying devices | **FLAG-2** — co-bills the gas placebo as a co-equal joint-identification leg. Build-5 ¶4 (L14) demoted it to "not independent corroboration ... three of the same nine points the cross-section is built from." ¶6 still lists it as a separate leg. Orphaned co-billing. |
| "an eight-chokepoint placebo at the single-asset level" | `discussion.tex:22`, `discussion.tex:48` | frozen companion paper | **PASS** — different object (cross-*chokepoint*, single-asset companion), not the within-gas placebo. |
| "The placebo-grade evidence is in the paper" | `discussion.tex:46` | §4.4 FX safe-haven | **PASS** — different object (FX), and "placebo-grade" is appropriately humble. |
| "no non-Hormuz chokepoint ... produces a comparable Brent response" | `identification.tex:29` | frozen companion placebo | **PASS** — companion cross-chokepoint object. |
| gas "consistent with the exposure ordering --- suggestive within-market texture, not a standalone identification check" | `conclusion.tex:4` (concession) | the gas benchmarks | **PASS** — already demoted; aligned with b5 lock. |
| "Within-commodity natural-gas benchmark differentials ... are consistent with a supply-disruption reading" | `abstract.tex:4` (concession b2) | the gas differentials | **PASS** — soft "consistent with"; aligned. |

**FLAGGED references: 2** (FLAG-1 `identification.tex:32`, FLAG-2 `introduction.tex:20`).
Both are gas-placebo-as-identifying-device pointers written *before* the build-5 lock and
not revisited when §4.2/¶4 demoted the check. Neither is a broken `\ref`; both are logical
orphans the PI should read against the locked §4.2/¶4 text.

---

## 2C — REGISTER INVENTORY (tonal-collision candidates)

Sections containing register-bearing text from **more than one** register (by last-touch
commit, not by tone judgment). `mechanical` lines excluded from the collision test.
Source: `code/scripts/seam_register_blame.py`.

| Section | Registers | Transitions (prose line : register) | Collision candidate |
|---|---|---|---|
| abstract | concession | — | **no** (single register) |
| identification | original | — | **no** register collision (but carries 2B-FLAG-1) |
| **introduction** | original + concession | L1:orig → L14:concession → L15:orig → L20:concession | **YES** — confident-method openers (¶1 L1, limits ¶ L15) adjoin concession ¶4 (L14) and ¶6 (L20). The ¶4→¶6 vintage split is also 2B-FLAG-2. |
| **data** | original + path-A | L1:orig → L55:path-A | **YES** — original body, path-A scale-back tail at L55. |
| **results** | original + path-A + concession | L1:orig → L16:path-A → L37:orig → L68:concession → L70:orig | **YES (strongest)** — three registers. The §4.2 concession (L68) is sandwiched between original cross-section text (L37–67) and the original JKM caveat (L70). Read L67→L68→L70 for one-voice continuity. |
| **structural** | original + path-A | L1:orig → L69/71/75/78:path-A (interleaved) → L105:orig → L136:path-A → L140:orig | **YES** — path-A scale-back bound edits interleave with the original derivation; several short path-A inserts inside original passages. |
| **discussion** | original + path-A + concession | L1:orig → L7:path-A → L9:orig → L18:concession → L31:concession → L37:concession → L46:concession → L48:orig | **YES** — three registers; concession §6 limitation inserts (L18, L31, L37, L46) among original future-work prose. |
| **conclusion** | original + concession | L1:orig → L4:concession → L6:orig | **YES** — concession ¶1 (L4, the demoted gas line) then original ¶2–4. |

Six of eight body sections are multi-register. The map points the PI to *where registers
adjoin*; the PI's read decides whether they collide. The two highest-value reads are
**results L67→L68→L70** (3-register sandwich around the §4.2 lock) and **introduction
L14↔L20** (the ¶4-lock vs ¶6-co-billing vintage split, = 2B-FLAG-2).

---

## Summary for the read

- **HIGH-RISK section boundaries (4):** intro→data, identification→results, results→structural,
  structural→discussion. Plus **2 internal HIGH-RISK seams:** results §4.1→§4.2, intro ¶4→¶6.
- **FLAGGED references (2):** `identification.tex:32` (FLAG-1, "disciplines itself" setup vs
  demoted §4.2 payoff) and `introduction.tex:20` (FLAG-2, ¶6 co-bills the gas placebo the
  b5 lock demoted). All 27 mechanical `\ref` and 28 cite keys resolve.
- **Register adjacencies (6 sections):** strongest reads are results L67–L70 and intro L14–L20.

The edits implied by FLAG-1, FLAG-2, and the register adjacencies are the **PI's call after
the read** — this map does not make them.
