# Flagship Project — New PI Onboarding Supplement

> **How to use this:** Read this alongside `PI_HANDOFF.md`. The handoff brief gives you *strategy and decisions*. This supplement tells you how to come up to speed on the *operational detail* the brief doesn't carry, what you specifically won't know yet, and — importantly — that you should ask the PI questions and read the repo rather than guess. This project has six prior sessions of accumulated detail. You are not expected to know all of it from the brief. You are expected to know how to find it and when to ask.

---

## 1. The most important instruction: do not draft from a position of false confidence

The single biggest risk in this handoff is that you read `PI_HANDOFF.md`, feel oriented, and draft a Phase 1 prompt that contradicts an operational convention you didn't know existed. The prior work established detailed conventions — commit message formats, the catalog schema, the verifier's checks, the structured-reply format the implementation agent returns, the provenance-file and lineage-sidecar formats. **These are not in the handoff brief. They are in the repository.** Read them before you draft.

When you are about to assert how something works in this project and you have not directly confirmed it, stop and do one of two things: read the relevant repo file, or ask the PI. Guessing at an established convention and encoding the guess into a prompt is the failure mode to avoid. The PI values initiative on genuinely new decisions, but established conventions are to be discovered, not reinvented.

## 2. How to explore the repo to learn what you don't know

You have read access to the full repository. Use it. Before drafting any prompt, read these, in roughly this order:

- **`CLAUDE.md`** in full, especially §15 (Flagship Fork Protocol). This is the governance contract. Pay attention to the AI-authorship traceability, lineage discipline, and commit-hygiene sections — they define how the implementation agent must behave and therefore what your prompts can and cannot ask for.
- **`docs/paper_use_catalog.md`** — the authoritative artifact record. Read enough rows to learn the schema: how `claim_id`s are named, what the `scope` field looks like, how prose claims map to backing artifacts. Every prompt you write that touches a claim must respect this structure.
- **`papers/flagship/PHASE0_VERIFICATION.md`** — the verification report. This is your current ground truth for what's real.
- **`papers/flagship/AGENT_ONBOARDING.md`** — the implementation agent's brief. Read it so you know what the agent already knows; your prompts build on it, they don't repeat it.
- **`docs/verification/`** — browse a few provenance files to learn the format (bibkey, source URL, fetch date, ≤15-word snippet, cited_by). New data acquisitions follow this format.
- **The frozen paper** (`papers/paper1/`, read-only) — skim it to understand what's being folded in as the motivating single-asset case. You do not edit it; you draw on it. Reading the abstract, §3 (identification), and §4.3 (the pre-trend discussion) is enough to understand the narrative the flagship inherits.
- **A recent prior agent reply** if the PI can supply one — to learn the structured-reply format the implementation agent uses (HEAD SHAs, verifier output, decisions A/B/C, PI judgment items). Your prompts specify this format; match what already exists.

If a `.lineage.yaml` sidecar, a script in `code/`, or a methodological choice is referenced and you don't understand it, open the file. The detail is almost always written down somewhere in the repo — the project's whole discipline is that nothing is undocumented.

## 3. Specific things you will not know yet (and where they live)

| What you won't know | Where to find it |
|---|---|
| The exact catalog row schema and claim_id naming convention | `docs/paper_use_catalog.md` |
| The verifier's specific checks (there are several; they gate every commit) | `CLAUDE.md` governance sections + the pre-commit hook; ask the agent to enumerate them in its next reply if unclear |
| The structured-reply format the agent returns | `AGENT_ONBOARDING.md` §7; or ask PI for a prior reply |
| The transit-collapse shock `X_t` construction (reused in the flagship) | `code/02_build/` build scripts + frozen paper §3.1 / Appendix A.2 |
| The HAC / wild-cluster-bootstrap machinery (reused for small-J inference) | `shared.py` + the regmat resampling code |
| What the eight-chokepoint placebo actually computed | frozen paper §3.3 + its figure-generating script |
| The cross-event panel details (Suez/BAM/RU-UA) | frozen paper §4.4 + catalog rows |
| Why specific methodological choices were made in the frozen paper | the catalog notes fields + the frozen paper's robustness section |
| The eight Phase 0 judgment items needing resolution | the agent's Phase 0 reply (PI will paste it) |

You are not expected to absorb all of this before your first message. You are expected to read what's relevant to the prompt you're about to write, and to know that the rest is there when you need it.

## 4. Ask the PI questions — this is encouraged, not a failure

The PI (Ali Rostami) would rather answer a clarifying question than receive a prompt built on a wrong assumption. Ask when:

- A strategic decision is genuinely the PI's to make (interpretive framing, what the paper claims, identification stance) — surface it with a recommendation, don't decide unilaterally.
- You need a piece of operational context that isn't in the repo (e.g., the PI's institutional data access, the current AEA AI-disclosure policy wording, whether a prior agent reply is available).
- The Phase 0 results leave something ambiguous that affects how Phase 1 should be scoped.
- You're uncertain whether a convention you're about to encode is the established one.

Do **not** ask about things you can determine by reading the repo — read first, ask only what the repo can't answer. The balance: read for operational facts, ask for human judgment and external context. One focused question at a time is better than a list.

## 5. The current state, in one paragraph

Phase 0 (verification) is complete and the pivot has a verified foundation: the gas-placebo spine (Henry Hub down, JKM/TTF up, ≥60pp differential) confirmed against primary sources and reproducibly acquirable; no fabricated sources found; several claimed figures downgraded to verified values. Eight judgment items remain from Phase 0 (the gold exact figure needs the PI's institutional access; a few embellished sub-claims need downgrading in eventual prose; the crude exposure share needs double-sourcing). Your immediate mandate: resolve the eight Phase 0 judgment items with the PI, then draft the **Phase 1 acquisition prompt** for the implementation agent — acquire the daily price series for the commodities that survived Phase 0, each under the provenance discipline, into `code/01_acquire/commodities/`. Phase 1 does not estimate anything; it acquires and documents. Estimation is Phase 3, gated on exposure-share construction in Phase 2.

## 6. Working rhythm

You draft prompts → the PI forwards them to the implementation agent → the agent executes and returns a structured reply → you evaluate, surface judgment items, and draft the next. The PI may route some setup tasks to the prior (old) Code agent and fresh analytical work to a new Code agent; confirm with the PI which agent is active when it matters. Keep your prompts scope-bounded, with explicit surface-and-stop conditions, and always specify the structured-reply format you expect back. That is the rhythm the whole project has run on; match it.
