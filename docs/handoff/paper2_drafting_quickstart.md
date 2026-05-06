# Quick-Start: Paper 2 Empirical Drafting

> **Direction B** in `PROJECT_HANDOFF.md` §4. Draft Paper 2
> (extended-window reduced-form paper, *AEJ:Macro* / *RES* target)
> using infrastructure built for Paper 1.

---

## Read in order before starting

1. `PROJECT_HANDOFF.md` (repo root)
2. `CLAUDE.md` — full constitution
3. `papers/SERIES_PLAN.md` — three-paper strategy and dependencies
4. `papers/paper2/description.md` — Paper 2 sketch (initial scoping)
5. `papers/paper1/CONTRIBUTION_FRAMING.md` — four-pillar framing that
   Paper 2 builds on (Paper 1 cites Paper 2; Paper 2 cites Paper 1
   for methodology)
6. `papers/paper1/latex/sections/` — reference for prose discipline,
   `\claimref{}`/`\flagpi{}` conventions, citation style
7. `docs/pap_amendments.md` — spec evolution; Paper 2 inherits all
   active amendments

> **Note on path conventions.** The Session 7.11 input referenced
> `papers/paper_2_empirical/README.md`; the actual path is
> `papers/paper2/description.md`. Use the actual path.

---

## Current state

Paper 2 scope is documented in `papers/paper2/description.md` (32-line
sketch). No drafting has begun. No `papers/paper2/latex/` directory
exists yet; the agent creates it from scratch following Paper 1's
structure.

Paper 1 is in submission preparation (Direction A); Paper 2 work can
begin once Paper 1 is submitted, or in parallel with Paper 1's R&R if
the directions are decoupled.

---

## Constraints

- **Cite Paper 1 for methodology.** Don't re-derive the LP-OLS
  identification strategy; reference the published version (or working
  paper if Paper 1 is in R&R).
- **Adds (relative to Paper 1):**
  - Extended post-event window (likely 6–12 months more data than
    Paper 1's 2026-05-04 cut).
  - Structural decomposition language — but **not** full structural
    identification (that's Paper 3's contribution).
  - Policy-response interpretation of $h=10$–$25$ reversals; Paper 1
    deferred this, Paper 2 begins to interpret.
  - More aggressive empirical claims about what the data shows.
- **Stays consistent with Paper 1's frozen claim chain.** Any
  numerical headline that contradicts Paper 1's frozen v1 result
  requires explicit framing as "extended-window estimate" with a
  comparison sentence to Paper 1's value.
- **Target journal:** *AEJ:Macroeconomics* (primary), *Review of
  Economic Studies* (secondary).

---

## First 5 tasks (in order)

**Task 1 — Re-acquire post-event data through current date.** Run
the existing acquisition pipeline with extended event window:

  - PortWatch transit counts: re-fetch through current date.
  - Brent: re-fetch FRED `DCOILBRENTEU` through current date.
  - OVX, VIX, MOVE: re-fetch through current date.
  - STOXX 600 (Yahoo Finance ^STOXX): re-fetch with caveat preserved.
  - EUR/USD: re-fetch ECB SDW EXR.D.USD.EUR.SP00.A.

Update `data/raw/manifest.yaml` with new SHA-256 hashes and fetch
dates. Run `code/02_build/prepare_daily_panel.py` with the extended
event-window cut to regenerate `data/processed/daily_lp_iv_panel.parquet`.
Re-estimate Family B LP for all six outcomes; write results to
`results/exploratory/daily_lp_iv/hormuz_results_family_b_paper2.parquet`
with a `.lineage.yaml` sidecar.

**Task 2 — Document any change in headline numbers from Paper 1's
frozen v2 state.** Write a comparison note (`papers/paper2/HEADLINE_DELTA.md`)
listing each $\hat{\beta}_h$ for each outcome in Paper 1 vs Paper 2's
extended window. Two scenarios:

  - **Reversals strengthen with extended data.** This is a strong
    Paper 2 finding. Frame as confirmation of the regularity.
  - **Reversals attenuate.** This is also publishable but with reduced
    impact; frame as "the regularity is event-specific to the
    Hormuz 2026 episode" or similar.

PI decides framing based on the actual delta.

**Task 3 — Build new dashboard for Paper 2 at
`papers/paper2/dashboard.html`.** Re-use Paper 1's dashboard
structure (HTML template, claim-by-claim audit, lineage links).
Each Paper 2 claim gets a row; cross-references to Paper 1's
dashboard for shared claims (the eight-chokepoint placebo, the
pre-trends test, etc.) point at the Paper 1 dashboard rather than
duplicating.

**Task 4 — Draft Paper 2 sections.** Same discipline as Paper 1:

  - Every claim with `\claimref{}` tag, registered in
    `docs/paper_use_catalog.md`.
  - Every citation provenance-filed at `docs/verification/<key>.md`.
  - Every figure with a `.lineage.yaml` sidecar.
  - Use `code/scripts/build_overleaf_bundle.py` adapted for Paper 2
    (small fork: change paths from `paper1` to `paper2`).
  - Section structure can re-use Paper 1's: Introduction, Data,
    Identification (cite Paper 1, don't re-derive), Results, Robustness,
    Discussion, Conclusion, Appendices A and B.

**Task 5 — Coordinate with PI on positioning.** Two strategic decisions
that need PI input:

  - **Which findings are central?** The two-period IRF is now a
    structural feature documented across 4 events — strong
    candidate for headline. Cross-event sign unanimity at $h=1$ is
    locked in from Paper 1.
  - **Which interpretive claims to make?** The SPR/IEA causal
    attribution becomes more defensible with the extended window
    if SPR releases in early 2026 do correlate with the $h=15$/$h=25$
    reversal timing. PI judgment on whether to claim causation,
    correlation, or just temporal coincidence.

Surface a positioning-options memo before drafting the Introduction.

---

## What success looks like

- Paper 2 submission-ready draft pointing at *AEJ:Macro* or *RES*.
- Paper 1 already in submission or in revision at JAE (Direction A
  ahead of Direction B).
- New `papers/paper2/MANUSCRIPT_STATUS.md` mirrors the Paper 1
  format.
- Paper 2 has its own dashboard, catalog rows, provenance files,
  lineage sidecars.

---

## Surface to PI before proceeding when…

- Any new identification claim that exceeds Paper 1's. The exclusion
  restriction discussion in Paper 1 §4.4 is the standing position;
  Paper 2 can extend but not contradict.
- Any disagreement between extended-window estimates and Paper 1's
  frozen numbers. Even sign-preserving but magnitude-different results
  warrant PI sign-off on framing.
- Any new citation needed (per CLAUDE.md §7, every `\cite{}` requires
  a provenance file; agent creates the file after PI approves the
  source).
- Any policy-response interpretation that goes beyond temporal
  coincidence (i.e., any causal attribution).
- Any decision about the post-event window cutoff date (the choice
  affects N, statistical power, and the interpretation of the
  reversals' persistence).
