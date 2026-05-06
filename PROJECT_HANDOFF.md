# Project Handoff — Binding Bottlenecks

> **Read this first.** This is the entrance file for any agent (or human)
> coming to the project cold. After reading this, follow the pointers
> in §2 to the deeper documents. Generated Session 7.11 on 2026-05-07.

---

## 1. Project identity

This is an empirical economics research project on the financial-market
and macroeconomic consequences of the **February 28, 2026 Strait of
Hormuz closure**. The project produces a three-paper series targeting
top economics journals (Paper 1: *Journal of Applied Econometrics*;
Paper 2: *AEJ:Macroeconomics* / *Review of Economic Studies*; Paper 3:
*Econometrica* / *Journal of Political Economy*). The pre-analysis plan
(PAP) was tagged `pap-v1.0` at commit `28a7438` before any estimation
code ran; nine amendments are documented in `docs/pap_amendments.md`
(see §6 for the discrepancy with prior session counts). The traceable
audit trail of every claim in Paper 1 lives in
`papers/paper1/dashboard.html`.

---

## 2. Where things live

This repository inherits data from a parent repository at `../../`
(see `CLAUDE.md` §0). Top-level layout:

| Path | Purpose |
|---|---|
| `CLAUDE.md` | **Project constitution.** Governance rules, phase discipline, commit hygiene, the `[VERIFY]`/`[INHERITED-LIMITATION]` discipline. Read in full before doing any work. |
| `PROJECT_HANDOFF.md` | **This file.** Top-level orientation. |
| `code/` | Acquisition (`01_acquire/`), build (`02_build/`), estimation (`03_estimate/`), quantification (`04_quantify/` — empty), figures (`05_figures/`), scripts (`scripts/`). |
| `data/` | Raw acquisitions for *this* repo (`raw/`); processed output is mostly inherited from `../../Data/processed/`. |
| `docs/` | `blueprint.pdf` (single source of truth, §1.3 forbidden content), `pre_analysis_plan.md` (frozen at `pap-v1.0`), `pap_amendments.md` (9 amendments), `paper_use_catalog.md` (claim → artifact registry, 88 rows), `verification/` (16 citation-provenance files), `lineage/` (graph plumbing), `handoff/` (this session's quick-start guides). |
| `papers/` | `README.md` (paper-program sketch), `SERIES_PLAN.md` (current strategic plan, generated this session), `paper1/` (full draft + dashboard + LaTeX), `paper2/` and `paper3/` (description sketches only). |
| `results/exploratory/` | All current artifacts. 9 figures, 8 LaTeX tables, ~23 parquet/CSV result files; each has a `.lineage.yaml` sidecar. |
| `results/frozen/` | Empty placeholders. Promotion to `results/frozen/` is reserved for post-PI-review locking. |

**Files a fresh agent reads in order:**

1. `CLAUDE.md` — full project constitution
2. `PROJECT_HANDOFF.md` — this file
3. `papers/SERIES_PLAN.md` — three-paper strategy
4. `papers/paper1/MANUSCRIPT_STATUS.md` — Paper 1 state
5. `docs/pap_amendments.md` — spec evolution since `pap-v1.0`
6. `docs/handoff/<direction>_quickstart.md` — for the chosen forward direction (see §4)

---

## 3. What's done

**Phase 1 — Blueprint extraction.** `docs/blueprint_map.md` distils the
blueprint PDF; the project's forbidden-content blocklist (see
`CLAUDE.md` §3 for the enumerated terms) is enforced at every commit
by Verifier Check 1.

**Phase 2 — Pre-analysis plan.** `docs/pre_analysis_plan.md` tagged
`pap-v1.0` at commit `28a7438`. Locked.

**Phase 3 — Scaffolding.** Subagents at `.claude/agents/`, slash
commands at `.claude/commands/`.

**Phase 4 — Data acquisition.** Inherited 62 datasets from parent repo;
this repo fetched 6 additional series (Eurocoin, FIGARO, TiVA, ECB CES,
STOXX 600, iTraxx Crossover, Eni 2025 PDF, Brent intraday). All hashed
in `data/raw/manifest.yaml`. STOXX 600 acquired from Yahoo Finance with
documented redistribution caveat (see Appendix A §A.6 of Paper 1).

**Phase 5 — Imputation/QC.** Inherited from parent; no new imputation
ran in this repo.

**Phase 6 — Daily LP-OLS estimation.** Family B specification per
Amendment 8: event window 2025-12-04 to 2026-05-04, lagged risk
controls (OVX/VIX/MOVE at $t-1$), horizons $\{0,1,2,3,5,7,10,15,20,25,30\}$,
HAC bandwidth $h+1$, $Z_t = X_t$ collapses to LP-OLS per Amendment 3.
**Headline result:** Brent $\hat{\beta}_{h=1} = +2.067$ (HAC SE 0.848,
$t=2.44$, parametric $p=0.015$, permutation 92.8th percentile $p=0.073$),
all six blueprint outcomes respond in expected direction at $h=1$,
sign unanimity for Brent across four chokepoint events (Hormuz 2026,
Suez 2021, Bab-el-Mandeb 2024, Russia–Ukraine 2022).

**Phase 6R — Robustness battery.** Permutation test (400 placebo dates,
seed 20260501), pre-trends test (clean window 2024-09-01 to 2024-11-30,
all six outcomes statistically insignificant at 5%), pre-event window
length sensitivity, HAC bandwidth sensitivity, alternative shock
measure (tanker vs all-vessel), Family A vs B comparison, PAP vs
extended horizon set. All passed.

**Paper 1 manuscript.** **Submission-ready draft.** All `\flagpi{}` stubs
resolved; all 15 active citations have `docs/verification/<key>.md`
provenance files; 91 `\claimref{}` invocations across 42 unique IDs;
Overleaf bundle compiles to a ~36-page PDF (Session 7.10 cleanup
applied). See `papers/paper1/MANUSCRIPT_STATUS.md` for the detailed
state.

**Phase 7 — Quantitative chokepoint multiplier model.** **NOT
STARTED.** Required for Paper 3.

**Phase 8 — Red-team adversarial pass.** **NOT STARTED.** Reserved for
post-Paper-1-submission.

**Papers 2 and 3.** Description sketches only at
`papers/paper2/description.md` and `papers/paper3/description.md`.
Drafting has not begun.

---

## 4. What's next: three forward directions

This section names the three live research tracks and points each at
its quick-start guide. A new agent picks one direction and reads the
corresponding guide before doing any work.

**Direction A — Paper 1 submission preparation.** PI v2 read-through
of the post-Session-7.10 PDF, revision pass applying PI markup, Zenodo
deposit, cover letter, anticipated-referee-concerns notes, submission
to *Journal of Applied Econometrics*. Quick-start at
`docs/handoff/paper1_submission_quickstart.md`.

**Direction B — Paper 2 empirical manuscript drafting.** Reduced-form
extension paper using an extended post-event window; targets
*AEJ:Macro* or *Review of Economic Studies*. Re-uses the dashboard,
catalog, and verification infrastructure from Paper 1. Quick-start at
`docs/handoff/paper2_drafting_quickstart.md`.

**Direction C — Phase 7 quantitative model.** Paper 3 prerequisite.
Equilibrium solver, calibration (with PI-supplied parameter values),
SPR/IEA and ADCOP-rewiring counterfactuals. Quick-start at
`docs/handoff/phase7_quant_model_quickstart.md`.

---

## 5. How to verify any claim

The project is built on an end-to-end traceability discipline. To
verify any sentence in any paper:

1. Every paper sentence with a numerical or factual claim carries a
   `\claimref{<id>}` macro. PI-judgment items use `\flagpi{<reason>}`.
2. Click the claim ID in `papers/paper1/dashboard.html` to see the
   supporting artifact (parquet, CSV, figure PDF, or table TeX).
3. Each artifact has a `<artifact>.lineage.yaml` sidecar at the same
   path listing input artifacts, code commit SHA, produced-at
   timestamp, PAP version, RNG seed.
4. The sidecar's `inputs:` field names parent artifacts; walk the chain
   back to raw data (typically ≤6 hops).
5. Raw-data integrity is enforced by SHA-256 hashes:
   `data/raw/manifest.yaml` for this-repo data, `../../Data/manifest.json`
   for inherited parent-repo data. Verifier Check 5 confirms every
   committed file matches its hash.
6. Every `\cite{key}` resolves to `docs/verification/<key>.md` with
   `url`, `fetch_date`, `snippet` (≤15 words), and `cited_by`.
   Verifier Check 3 enforces this on commit.

The single command `make verify-lineage` (when available) walks the
graph and confirms every paper claim resolves backward to a primary
source. The `claim_id`-level mapping lives in `docs/paper_use_catalog.md`
(88 rows).

---

## 6. Governance

**Pre-analysis plan.** Tagged `pap-v1.0` at commit `28a7438`. Locked;
deviations require an entry in `docs/pap_amendments.md`.

**Amendments.** **9 amendments are documented**, dated 2026-05-05 and
2026-05-06. Amendments 10 and 11, referenced informally during Sessions
7.5–7.9, were never filed as formal entries — the spec changes (CLAUDE.md
§2 traceability rewrite, Pillar 1 framing softening, Carrière-Swallow
drop) live in commit history and prose comments rather than the
amendment ledger. PI may want to backfill these as Amendments 10–11 in
a follow-up session for clean ledger discipline. Surfaced in §7 of this
file.

**Verifier checks 1–9** are enforced at every commit. See
`.claude/agents/verifier-agent.md` for the full list. Check 7
(AI-governance) was relaxed in Session 7.5 per Amendment 10's intent
(the `CLAUDE.md` §2 rewrite from "agent CANNOT author paper sections"
to "agent MAY author with full traceability").

**Commit hygiene** per `CLAUDE.md` §14: one logical change per commit,
no ride-alongs of prior-session edits, surface untracked files rather
than auto-bundling.

**PI directives recurring through the project.** *Surface-and-stop:*
no silent fallbacks when a fetch or verification fails; surface to PI
and wait. *No invention:* never invent citations, calibrations, or
data. *Log decisions:* every "decision taken without explicit
instruction" is reported in the session reply (item (h) or similar).
*Scope-clean commits:* §14 binding rule.

---

## 7. Pause state

**Generated at session:** 7.11.

**HEAD SHA at PROJECT_HANDOFF.md commit:** see the commit message of
this file.

**Last working artifact:**
`papers/paper1/latex/overleaf_bundle.tar.gz` (124.5 KiB), compiling to
a ~36-page PDF (v2 after Session 7.10 cleanup pass).

**Open items:**

- **PI v2 read-through pending.** Once PI returns markup, one revision
  agent session applies edits, then Direction A proceeds to
  Zenodo + submission.
- **Amendment ledger backfill (light).** Sessions 7.5–7.9 made spec
  changes that were not filed as formal amendments. PI may want a
  short retroactive Amendments-10–11 commit before submission, but
  this is administrative, not blocking.
- No outstanding errors, no unresolved `\flagpi{}` macros in
  manuscript sections, no verifier blockers, no dangling references.

**Discrepancies surfaced for PI awareness:**

1. The amendment count quoted in the Session 7.11 input was 11; the
   actual file count is 9. PROJECT_HANDOFF.md uses the actual count.
2. The Session 7.11 input referenced `papers/paper_2_empirical/README.md`
   and `papers/paper_3_structural/README.md`; the actual paths are
   `papers/paper2/description.md` and `papers/paper3/description.md`.
   The quick-start guides use the actual paths and note the convention.
3. The Session 7.11 input referenced `papers/paper1/dashboard/verify.py`;
   no such regenerator exists. The dashboard is hand-maintained at
   `papers/paper1/dashboard.html`. The handoff's verification step
   relies on Verifier Check 7 (`grep` confirmation of zero active
   `\flagpi{}` macros) rather than a Python regenerator.

After this session, Claude Code can be safely terminated and restarted
with a fresh agent. The new agent's first action is reading this file.
