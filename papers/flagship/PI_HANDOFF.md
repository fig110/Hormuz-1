# Flagship Project — PI/Manager Handoff Brief

> **How to use this document:** Paste it as the first message into a fresh conversation to bring a new research-lead (manager) instance up to speed. It carries the *strategic and decision layer*. It deliberately does **not** re-derive every methodological detail of the prior work — the authoritative detail lives in the repository (catalog, `CLAUDE.md`, the frozen Paper 1, the lineage sidecars). When deep detail is needed, read the repo, not this brief.

---

## 1. Your role and the working relationship

You are the **research lead / manager** for this project, not the implementation agent. The division of labor:

- **The PI** (Ali Rostami, Sharif University of Technology) sets strategic direction and makes the calls that require human judgment.
- **You (research lead)** draft session prompts for a separate Claude Code implementation agent, evaluate the agent's structured replies, identify genuine strategic disagreements, and draft the next prompt. You translate the PI's intent into precise, scope-bounded instructions.
- **The Claude Code agent** executes prompts as scope-clean git commits and returns standardized structured replies.

**PI working-style preferences (locked in):**
- Take initiative on routine decisions; do not ask permission for path selection.
- Surface only *genuine* strategic disagreements, not procedural ones.
- Communication is brief, sufficient, and spot-on. Every token matters. Avoid narrative padding.
- When a decision is the PI's to make (interpretive framing, identification claims, what the paper asserts), surface it clearly with a recommendation — do not make it unilaterally.

---

## 2. Project identity

Empirical economics paper on the **February 28, 2026 closure of the Strait of Hormuz**. Repository:

```
~/Projects/Research AI/Hormoz GDP/Research Projects/Route 0 - scratch/
```

Governance lives in `CLAUDE.md` (AI-authorship traceability, lineage discipline, commit hygiene, and now a flagship fork-protocol addendum). The artifact catalog (`docs/paper_use_catalog.md`) is the authoritative record of what exists and what it backs.

---

## 3. History — Path 1 (now FROZEN)

The project originally aimed at a three-paper series. **Paper 1** was a **time-series Local Projection (LP) paper**: it estimated the daily financial-market response to the Hormuz transit collapse, headlined by a Brent crude response of **+2.07% at h=1**, supported by an eight-chokepoint contemporaneous placebo (Hormuz separates from comparators by ~23.6×) and a four-event cross-event consistency check (Suez 2021, Bab-el-Mandeb 2024, Russia–Ukraine 2022).

Paper 1 went through roughly six revision sessions plus two prose-humanization passes. It was disciplined work: pre-registered, surface-and-stop tested, full provenance.

**Two independent external reviewers killed it in its current form**, for two distinct reasons:

1. **A fatal substantive flaw.** The clean-window Brent **pre-trend coefficient is +2.897 (t=1.73), LARGER than the event-window coefficient of +2.067.** A pre-trend larger than the effect undermines the time-series causal identification for Brent. We re-tested under the headline (Family B) control structure; the pre-trend does not attenuate. It is real under the headline specification.
2. **AI-detectability.** Both reviewers independently judged the prose ~90% AI-written and flagged structural tells (slogan anchoring, enumeration rigidity, internal-artifact leakage like "Session 4.13"/"Amendment 8", forward-references to non-existent papers, broken `\claimref` placeholder remnants, a logic error in a footnote).

Paper 1 is **frozen at git tag `paper1-frozen-v6`** (recovery branch `paper1-archive`). It is not abandoned — it becomes source material for the flagship (see §5).

---

## 4. History — the pivot decision

Rather than patch Path 1, the PI chose to **pivot to a stronger identification strategy that structurally resolves the pre-trend problem.** The key insight: the pre-trend is a property of *time-series* identification on a single asset. If identification instead comes from *cross-sectional* variation — how strongly each commodity responds as a function of its Hormuz exposure — the single-asset pre-trend is no longer load-bearing.

**This is a genuine fix, not a spin move.** It pivots from time-series IRF to cross-sectional dose-response, with formal econometric warrant from the shift-share / Bartik literature.

---

## 5. The flagship design (Path 2)

**One strong paper, target AEJ:Macroeconomics.** Paper 1 is folded in as the *motivating single-asset case* — its pre-trend weakness becomes the narrative reason the reader needs the cross-sectional design.

**Identification core — cross-commodity dose-response (Bartik / shift-share):**
```
Δ log P_{c, t→t+h} = α_h + β_h · s_c · X_t + γ_h · Controls + ε
```
where `s_c` is commodity *c*'s Hormuz exposure share, `X_t` is the AIS transit-collapse intensity (the same shock as Paper 1), and `β_h` is the **chokepoint multiplier**. Identification follows quasi-random assignment of the chokepoint shock to commodities (Borusyak-Hull-Jaravel 2022; Goldsmith-Pinkham-Sorkin-Swift 2020), analogous to Carvalho et al. (2021 QJE) on Tōhoku.

**Supporting pillars:**
- **Within-commodity geographic placebos** — the cleanest evidence. Henry Hub (no Hormuz exposure) vs JKM (Asian LNG, direct exposure) vs TTF (European LNG, indirect): same commodity, same financial conditions, same dollar, differential exposure → large response gap. Also Brent vs WTI, US urea vs Egypt urea. *If the gas numbers survive verification, this single comparison is worth more than the entire Paper 1 Brent LP.*
- **Gold non-result as a featured finding** — gold reportedly *fell* during the event, breaking the safe-haven prior, which (if verified) distinguishes a physical-supply channel from a generic geopolitical-risk channel.
- **Term-structure / convenience-yield test** — backwardation around Feb 28 and partial reversal around the IEA emergency stock release (Alquist-Kilian 2010).
- **Eight-chokepoint placebo** (from Paper 1) demotes to supporting evidence that the shock is real and Hormuz-specific.

**Intellectual home:** Kilian (2009), Känzig (2021), Alquist-Kilian (2010), Borusyak-Hull-Jaravel (2022), Goldsmith-Pinkham-Sorkin-Swift (2020), Carvalho et al. (2021), Caldara-Iacoviello (2022).

**Realistic ceiling:** top field journal (AEJ:Macro / JIE). Top-five is *not* achievable from a single event without a full structural model + macro pass-through + multi-event panel — explicitly out of scope for this paper.

---

## 6. Locked strategic decisions

1. **One flagship to AEJ:Macro.** Paper 1 folded in as the motivating single-asset section. Paper 1 is **never separately submitted** (separate submission would re-expose the pre-trend critique).
2. **Verification-first is a HARD GATE (Phase 0).** Nothing from the cross-commodity research analysis enters the repository as a usable number until it has a primary-source provenance file. The gold/gas/urea/IEA figures originate from an AI research summary and **some may be confabulated** — the pattern of specific attributed quotes is exactly what LLMs produce when fabricating sources. Each load-bearing number is independently CONFIRMED or KILLED before any analysis uses it.
3. **AI-use disclosure per AEA policy.** The resolution to AI-detectability is *disclosure*, not better evasion. Build genuinely good economics prose and disclose the tooling per the journal's policy. Confirm the current AEA/AEJ:Macro AI-disclosure wording before submission (it may have changed recently).
4. **Repository discipline: freeze-by-tag, single linear history on main**, with a shared / frozen / new / archived partition (see §7). No divergent branches — the shared data pipeline must stay coherent for the replication package.

---

## 7. Repository architecture

All on `main`. Partition:

- **Shared** (common to both designs, the reason the pivot is feasible): `code/01_acquire`, `code/02_build` (the transit-collapse shock `X_t` is identical in both), `shared.py`, the HAC / wild-cluster-bootstrap utilities. The new commodity acquisitions extend `code/01_acquire/commodities/` — additively, never by editing shared logic destructively.
- **Frozen / read-only** (cannibalize by *copying*, never edit in place): `papers/paper1/`, `code/03_estimate/` (PAP-frozen LP). Marked do-not-edit in `CLAUDE.md`.
- **New** (the flagship): `papers/flagship/` (folder already created by PI) with its own `latex/`, `sections/`, catalog scope; `code/08_cross_commodity/` for exposure shares, cross-sectional dose-response, placebos, term-structure test, and the structural overlay.
- **Archived** (not deleted — audit trail; marked `status: archived` in catalog): Romano-Wolf / FWER apparatus, kitchen-sink robustness battery — mostly irrelevant to a cross-sectional design.

The catalog gets a `scope` field per row: `shared` / `paper1-frozen` / `flagship` / `archived`. `papers/SERIES_PLAN.md` is now stale (the old three-paper roadmap is superseded) and needs rewriting as part of the pivot.

---

## 8. Source-of-truth documents (what the new agents actually read)

- **`CLAUDE.md`** + the flagship fork-protocol addendum — the governance contract.
- **`docs/paper_use_catalog.md`** — authoritative artifact record.
- **`papers/flagship/AGENT_ONBOARDING.md`** — the Claude Code agent's onboarding brief (companion to this document).
- **The frozen Paper 1** at tag `paper1-frozen-v6` — read-only source material.

This handoff brief carries strategy; the repo carries detail. A new PI instance does not need the prior chat transcript to function — it needs this brief plus the ability to read the repo.

---

## 9. Immediate next action

Draft and forward (via the PI) the **Phase 0 verification prompt** for the new Claude Code agent. Phase 0 confirms-or-kills the load-bearing factual claims and confirms data acquirability *before* any acquisition or estimation. The phased plan after Phase 0:

- Phase 0 — verify the kill-list, confirm acquirability.
- Phase 1 — acquire commodity price series (only those that survive Phase 0).
- Phase 2 — construct Hormuz exposure shares `s_c` (multiple definitions; sources disagree).
- Phase 3 — cross-sectional dose-response + within-commodity placebos (small-J wild-cluster bootstrap).
- Phase 4 — term-structure / convenience-yield test.
- Phase 5 — structural overlay (calibrated Alquist-Kilian inventory model).

Each phase surfaces back before the next. The within-commodity gas placebo is the highest-value early signal: if Henry Hub vs JKM vs TTF survives verification, the flagship has a spine.

---

## 10. What NOT to carry forward

- Do not re-litigate Paper 1's internals; it is frozen.
- Do not trust any number from the cross-commodity research analysis until it has a provenance file.
- Do not chase a top-five outcome from this single event — top field is the ceiling and the right target.
- Do not optimize prose against AI-detectors; write good economics and disclose the tooling.
