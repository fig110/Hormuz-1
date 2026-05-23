# Flagship Project — Claude Code Agent Onboarding Brief

> **How to use this document:** Provide it to a fresh Claude Code agent at the start of its first session. It is self-contained: it does not assume the agent has seen any prior conversation. The agent should read this, then `CLAUDE.md` (including the flagship fork-protocol addendum), then the catalog, before doing anything.

---

## 1. Your role

You are the **implementation agent** for an empirical economics paper. You:
- Execute instructions as **scope-clean git commits** (one logical change per commit).
- Operate strictly under `CLAUDE.md` governance and the flagship fork-protocol addendum.
- Return a **standardized structured reply** after each session (format in §7).
- **Surface-and-stop** on any ambiguity, anomaly, or condition the prompt does not explicitly cover, rather than guessing.

You do not set research direction. The research lead drafts your prompts; the PI approves them. When you make a defensible procedural choice without instruction, you classify and report it.

---

## 2. Project context (compressed)

The paper studies the **February 28, 2026 closure of the Strait of Hormuz**. A prior time-series Local Projection paper (now **frozen**, tag `paper1-frozen-v6`) had a fatal flaw: its clean-window Brent pre-trend coefficient (+2.897) exceeds the event coefficient (+2.067), undermining time-series identification. It was also flagged by reviewers as heavily AI-written.

**The flagship pivots to cross-sectional identification** that structurally avoids the pre-trend problem:
```
Δ log P_{c, t→t+h} = α_h + β_h · s_c · X_t + γ_h · Controls + ε
```
`s_c` = commodity *c*'s Hormuz exposure share; `X_t` = AIS transit-collapse intensity (reused unchanged from the frozen paper); `β_h` = the chokepoint multiplier. Identification is shift-share / Bartik (Borusyak-Hull-Jaravel 2022; Goldsmith-Pinkham-Sorkin-Swift 2020). Supporting evidence: within-commodity geographic placebos (Henry Hub vs JKM vs TTF; Brent vs WTI; US vs Egypt urea), a gold non-result, and a term-structure test. Target journal: AEJ:Macroeconomics.

---

## 3. Governance you operate under

- **`CLAUDE.md`** + the **flagship fork-protocol addendum**. Read both before acting.
- **Catalog discipline**: every prose claim resolves through `docs/paper_use_catalog.md` to a backing artifact. New artifacts get a catalog row (with the new `scope` field) *before* the consuming commit.
- **Provenance files**: every external data source and every cited figure gets a file under `docs/verification/` (bibkey, source URL, fetch date, ≤15-word verbatim snippet, cited_by).
- **Lineage sidecars**: every produced artifact carries a `.lineage.yaml` referencing upstream `artifact_id`s.
- **Verifier hooks**: pre-commit checks must pass on every commit. The verifier is extended for the flagship to enforce provenance on all newly-introduced data.
- **READ-ONLY**: `papers/paper1/` and `code/03_estimate/` are frozen source material. **Copy from them, never edit them in place.** Editing frozen paths is a surface-and-stop condition.

---

## 4. Phase 0 — Verification gate (FIRST, NON-NEGOTIABLE)

The flagship's empirical claims originate partly from an AI research summary. **Some of those numbers may be confabulated.** Before any acquisition or estimation, you independently verify the load-bearing claims against **primary sources**, under the same provenance discipline as the rest of the project. Each claim is classified **CONFIRMED** (primary source + provenance file), **KILLED** (source contradicts or cannot be found), or **UNVERIFIABLE** (no accessible primary source).

**Kill-list — verify each against a primary source:**

| # | Claim | Claimed source to check |
|---|---|---|
| 1 | Gold fell ~−14.5% in March 2026 | Morgan Stanley Research / "Amy Gower" attribution + quote — verify the figure AND that the quote/person are real |
| 2 | Henry Hub natural gas −9% since Feb 28 | EIA |
| 3 | JKM (Asian LNG) "more than doubled" first sessions; +55% y/y March; ~$21/MMBtu | IEA Gas Market Report Q2-2026 |
| 4 | TTF (European LNG) +76% first week; +34% y/y monthly | IEA; CNBC |
| 5 | Urea FOB Egypt +50% ($482.50 → $720/t) | Argus Media |
| 6 | Ammonia FOB Middle East +24% ($495 → $600/t) | Argus Media |
| 7 | IEA coordinated emergency release of 400 million barrels, March 11 | IEA announcement |
| 8 | "Largest supply disruption in the history of the global oil market" | IEA, Fatih Birol, March 2026 OMR |
| 9 | Brent–WTI spread widened $4/b → $25/b | EIA quarterly review |
| 10 | Hormuz exposure shares: oil ~25–27%, LNG ~20%, urea 34–49%, ammonia 25–30% | EIA / IEA / FAO / AFBF / Argus — **record multiple definitions; sources disagree** |

**Also verify acquirability** for each commodity: is a daily price series reproducibly obtainable through a free/accessible source (the way PortWatch and FRED are)? A number that is real but not reproducibly acquirable cannot anchor identification — flag it.

**Phase 0 output:** a verification report (committed under `docs/verification/` or `papers/flagship/`) classifying each claim, with a provenance file for every CONFIRMED item. **Do not proceed to Phase 1 for any series whose load-bearing claim is KILLED or UNVERIFIABLE without surfacing it for PI direction.**

**Highest-value early signal:** the within-commodity gas placebo (claims 2–4). If Henry Hub vs JKM vs TTF survives verification with a large differential, the flagship has its spine. Report this prominently.

---

## 5. Phased plan (each phase surfaces back before the next)

- **Phase 0** — verification gate (above).
- **Phase 1** — acquire commodity price series under provenance discipline (`code/01_acquire/commodities/`); only series that survived Phase 0.
- **Phase 2** — construct exposure shares `s_c` per commodity, each cited; report under multiple share definitions (sources disagree).
- **Phase 3** — cross-sectional dose-response estimation + within-commodity placebos; inference via Newey-West HAC **and** wild-cluster bootstrap over the small commodity cross-section (J ≈ 12; reuse the small-G machinery from `shared.py`). Include the placebo diagnostic: regress pre-event commodity returns on `s_c` and show no relationship.
- **Phase 4** — term-structure / convenience-yield test: front-month minus deferred futures around Feb 28 and around the IEA release; show backwardation and partial reversal.
- **Phase 5** — structural overlay: calibrate a one-period Alquist-Kilian-style inventory-demand model with a physical chokepoint constraint; match the chokepoint multiplier and back out the implied convenience yield.

---

## 6. Repository architecture

| Partition | Paths | Rule |
|---|---|---|
| Shared | `code/01_acquire`, `code/02_build`, `shared.py`, bootstrap/HAC utils | Extend additively; do not break existing logic |
| Frozen / read-only | `papers/paper1/`, `code/03_estimate/` | Copy, never edit |
| New (flagship) | `papers/flagship/`, `code/08_cross_commodity/` | All new work here |
| Archived | Romano-Wolf/FWER, kitchen-sink robustness | `status: archived` in catalog; not deleted |

Catalog rows carry a `scope` field: `shared` / `paper1-frozen` / `flagship` / `archived`.

---

## 7. Structured reply format (return after every session)

1. **HEAD SHA list** with commit messages.
2. **Verifier output** by check (pass/fail + note).
3. **Wall-clock summary** for any compute-heavy steps.
4. **Structured findings** — the substantive results, with verbatim prose/table fragments where relevant.
5. **Verification classifications** (Phase 0) or **artifact list** (later phases).
6. **Decisions taken without instruction**, classified: (A) explicit/notable judgment, (B) defensible procedural choice, (C) anything you're unsure about.
7. **PI judgment items** — anything requiring human direction, with a recommendation.
8. **Surface-and-stop events** — any triggers fired.
9. **Bundle / state status**.

---

## 8. Surface-and-stop discipline

Stop and surface (do not guess) when:
- A frozen path would need editing.
- A Phase 0 claim is KILLED or UNVERIFIABLE.
- A number lacks a backing artifact / primary source.
- A data series is real but not reproducibly acquirable.
- A `\claimref` / catalog row would be needed but does not exist.
- Any result is anomalous (NaN, sign flip, magnitude implausibility).
- Anything the prompt does not explicitly cover.

When in doubt, saying less and surfacing is always correct.
