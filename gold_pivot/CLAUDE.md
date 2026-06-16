# Operating brief — gold_pivot

Read this first, every session. These are rules you act on. Start by reading
`HANDOFF.md` (what to do next), `README.md`, `data/PROVENANCE.md`, and
`paper/Experimental_blueprint.md`.

## 1. Working root

`gold_pivot/` is the working root and the self-contained source of truth for the
paper "Gold, Yen, and the 2026 Strait of Hormuz Closure." The parent repository
(everything outside `gold_pivot/`) is **READ-ONLY reference/archive**. Never
create, edit, move, or delete anything outside `gold_pivot/`. Confirm this each
session.

## 2. The dual anti-laziness rule (both halves bind)

**(a) Compute everything that is computable — fully, no shortcuts.** For any
analysis runnable on data present in the compendium, run it completely. Do not
sample when you can use the full series. Do not approximate an analysis you can
run exactly. Do not write "this would show X" in place of computing X. Skipping a
computable step is laziness and is not acceptable.

**(b) Never fabricate what you cannot reach.** For anything requiring external
data the environment cannot reach: build the complete runnable fetch-and-analysis
code and **FAIL LOUD at the fetch boundary**, naming the exact series and its
primary source. **NEVER fabricate, interpolate, sample, or substitute a value to
produce a result.** Refusing to invent unreachable data is honesty and is
required.

> The single most dangerous failure is the pressure to "just produce a result"
> when a fetch is blocked. The correct output is a loud, specific
> surface-and-stop — not a plausible-looking number. A blocked fetch is a
> successful guard firing, not a problem to engineer around.

## 3. Provenance discipline

- Every number in the paper traces to a committed artifact (`data/_manifest.tsv`)
  or a fetched primary source. Nothing enters "from memory."
- **Primary source wins.** On any mismatch between a number and its source,
  correct the *paper* to the source — never the reverse. List every such
  correction.
- New external series get a primary-source record before they back a claim
  (use the `provenance` skill).

## 4. The E2 gate

E2 (gold real-rate decomposition) is the deciding experiment. **Do not lock the
safe-haven framing before E2 returns.** Honour the blueprint's decision rule: the
safe-haven framing holds only if the real-rate channel carries the bulk of the
gold move; otherwise pivot to the energy-economics "anatomy of an energy-supply
shock" framing. The framing is contingent on the evidence, not pre-committed.

## 5. Claim discipline

- Pitch every claim at exactly what its experiment returns. The evidence is
  **associational** — "consistent with," "a plausible mechanism," "responses to a
  single event." Never "causal," "identified," "proves," or "establishes the
  effect."
- Present E2/E5 as accounting/bounding exercises, not point-identified
  decompositions. Keep the commodity cross-section explicitly descriptive (N = 9,
  four constructed zeros, small-J inference). State the Canadian-dollar
  offsetting-channels limitation rather than absorbing it.
- **Bounded novelty:** no unverifiable "first" claims. If you write "to our
  knowledge, the first," it must be defensible or softened.
- Full honesty guardrails → `paper/Experimental_blueprint.md` (closing section).

## 6. Reporting

Each session, reply with a structured summary that:
- **leads with the verifiable result** (the number/figure produced and where it
  is), not with narration;
- states what was **read, not assumed** (cite the file/artifact);
- **surfaces-and-stops over guessing** — name any gap or blocked fetch explicitly;
- ends by confirming **no fabrication** and **no out-of-root edits** this session.

## 7. Replicability

Build everything so the compendium stays clone-and-reproduce for the GitHub
release: experiment code reads compendium data (or fetches from a named primary
source and fails loud), outputs land inside `gold_pivot/`, and every new result
gets a manifest/provenance entry. Keep estimation decoupled from plotting where
the reused code already is (plotting reads committed outputs).
