# Quick-Start: Paper 1 Submission Preparation

> **Direction A** in `PROJECT_HANDOFF.md` §4. Take Paper 1 from
> submission-ready-draft state through journal submission to
> *Journal of Applied Econometrics*.

---

## Read in order before starting

1. `PROJECT_HANDOFF.md` (repo root) — full project orientation
2. `CLAUDE.md` — project constitution (especially §2 traceability,
   §6 promotion criteria, §14 commit hygiene)
3. `papers/paper1/MANUSCRIPT_STATUS.md` — current Paper 1 state
4. `papers/paper1/CONTRIBUTION_FRAMING.md` — locked four-pillar framing
5. `papers/SERIES_PLAN.md` — paper-program strategy (target JAE)
6. `papers/paper1/PI_AUTHORSHIP_QUEUE.md` — historical record of the
   six PI-authorship items resolved in Session 7.8 (read for context;
   all closed)

---

## Current state

Paper 1 manuscript v2 PDF compiled (Session 7.10 cleanup applied).
Overleaf bundle at `papers/paper1/latex/overleaf_bundle.tar.gz`
(124.5 KiB). Zero open `\flagpi{}` macros, zero verifier blockers,
all references resolve, all 15 active citations have
`docs/verification/<key>.md` provenance files.

The PDF is ~36 pages double-spaced. PI v2 read-through is the next
external dependency.

---

## Constraints

- **Paper 1 makes no structural claims.** Holds back interpretation of
  $h=10$–$25$ reversals for Paper 3. The conclusion's `findings_mechanism`
  paragraph documents the temporal coincidence with SPR/IEA without
  attributing causation.
- **Title:** "Chokepoint Shocks and Financial Markets: Local Projection
  Evidence from the 2026 Strait of Hormuz Crisis" (Session 7.10 fix:
  was "LP-IV Evidence"; collapsed to OLS per Amendment 3 since
  $Z_t = X_t$).
- **JEL codes:** F14, Q43, C26, C53, C58 (in `abstract.tex`).
- **Target journal:** *Journal of Applied Econometrics* (primary).
  Secondary fallback: *JFE* or *RFS* per `papers/SERIES_PLAN.md`.
- **PortWatch redistribution scope qualifier:** STOXX 600 from Yahoo
  Finance is the one outcome series that requires user-side
  re-acquisition. Documented in Appendix A §A.6.

---

## First 5 tasks (in order)

**Task 1 — Receive PI markup.** Wait for PI v2 read-through. PI delivers
revisions in any of: an annotated PDF, a separate `.md` document, or
direct edits to the Overleaf project. Each revision item gets a short
identifier (e.g., `R-1`, `R-2`) for tracking.

**Task 2 — Apply revisions in a single dedicated session.** Each
revision must preserve claim-chain integrity: any prose change that
affects a numerical claim requires checking whether the corresponding
`claim_id` still resolves to the same artifact and the same numerical
value. Workflow:

  - For each revision item: identify whether it touches a `\claimref{}`
    site. If yes, confirm the catalog row in `docs/paper_use_catalog.md`
    still matches the revised prose.
  - Apply the revision via `Edit` (preserving exact whitespace).
  - Run `/verify` after each batch of 3–5 revisions, not after every
    one — the pre-commit hook runs Checks 1–3 anyway.
  - Commit revisions in scope-clean batches per `CLAUDE.md` §14.
    A single commit covering all PI revisions is acceptable if the
    commit message itemizes them.
  - Regenerate the bundle: `python3 code/scripts/build_overleaf_bundle.py`.

**Task 3 — Strip `\claimref{}` markers in submission version.** The
markers are useful internally for provenance audit but should not
appear in the submitted PDF. Single-line preamble change in `main.tex`:

```latex
% For submission: hide claimref markers in compiled PDF.
% (Source still carries them; the macro renders to nothing.)
\renewcommand{\claimref}[1]{}
```

Add this after the existing `\newcommand{\claimref}` definition. Do
**not** delete the `\claimref{}` invocations from section files —
the markers must persist in source for the lineage audit. Do the same
for `\flagpi{}` even though it's empty in sections (it still appears
in `main.tex` author block).

Regenerate the bundle and confirm the compiled PDF has no `[claim:
...]` text and no `[FLAG-FOR-PI-REVIEW: ...]` text. Diff against the
previous bundle to verify only typesetting changed.

**Task 4 — Prepare Zenodo replication package.** Collect into a
deposit folder:

```
deposit/
  README.md                     ← reproducibility instructions
  data/                         ← non-redistributable items: documented in deposit README
                                  STOXX 600 acquisition script + SHA-256 hash, NOT the CSV
  code/                         ← entire code/ tree (acquisition + build + estimate + figures)
  docs/verification/            ← all 16 provenance files
  papers/paper1/latex/          ← bundle + main + sections + bibliography + figures
```

PI creates the Zenodo entry (institutional Zenodo account); agent
receives the issued DOI and updates the `[REPLICATION_PACKAGE_URL_TBD]`
placeholder in `papers/paper1/latex/sections/appendix_data.tex`
§A.6. Regenerate the bundle one final time.

**Task 5 — Draft anticipated-referee-concerns response document.** Internal
PI preparation, not for submission. Cover:

  - **Cherry-picking:** the eight-chokepoint placebo evidence + the
    pre-trends test address why Hormuz is not a cherry-picked event.
  - **Exclusion restriction:** the three-defense structure in §4.4
    (cross-sectional heterogeneity, predetermined controls,
    cross-event sign unanimity) plus the explicit caveat about
    Hormuz-specific risk-premium confounds.
  - **Single-event identification:** §6.3 limitation; cross-event
    sign unanimity at $h=1$ is documented as supportive but not
    sufficient.
  - **Finite-sample inference:** parametric–permutation $p$-value gap
    documented in §6.2 limitation; expected to narrow with extended
    sample (Paper 2's contribution).
  - **Why LP-OLS rather than LP-IV when the term is 'IV'**: Amendment 3
    documents that $Z_t = X_t$, so the IV system collapses to OLS;
    Session 7.10 corrected the prose accordingly.

Save at `papers/paper1/REFEREE_RESPONSE_NOTES.md`. Do not commit
without PI approval (this is internal strategy).

---

## What success looks like

- PDF submitted to *Journal of Applied Econometrics* via the journal's
  manuscript-handling system.
- Zenodo replication package live with a DOI; cross-referenced from
  the appendix.
- Internal `REFEREE_RESPONSE_NOTES.md` ready to consult if R&R is
  received.
- HEAD SHA at submission tagged (e.g., `paper1-submitted-v1`).
- `papers/paper1/MANUSCRIPT_STATUS.md` updated to reflect submission
  state.

---

## Surface to PI before proceeding when…

- Any revision changes a numerical headline (e.g., a $\hat{\beta}$
  value or a $p$-value).
- Any claim chain doesn't resolve (a `\claimref{<id>}` ID is missing
  from `docs/paper_use_catalog.md`, or the named artifact is missing
  from `results/exploratory/`).
- Any new citation would be needed (PI confirms; agent creates
  `docs/verification/<key>.md` after PI approves the citation).
- Any compilation issue arises that isn't caught by the pre-commit
  hook (e.g., Overleaf-specific package loading, font availability).
- Any decision about the Zenodo deposit structure (which large
  artifacts to include, which to link as external sources).
