# Binding Bottlenecks — Project Constitution

This file governs every Claude Code session in this repo. Read it fully on session start. If anything below conflicts with a user instruction, this file wins unless the user explicitly overrides a named rule.

## 0. Data inheritance (READ BEFORE §1)

This working directory inherits from a parent data repository at `../../`. The parent contains:

- `../../README.md` — full inventory of acquired data, processed files, and IO matrices
- `../../Data/raw/` — 62 acquired source datasets, hashed and provenance-tracked
- `../../Data/processed/` — 43 parquet/numpy outputs, rebuildable via `../../code/rebuild_all.py`
- `../../Data/manifest.json` — authoritative provenance for inherited raw data
- `../../Data/source_registry.yml`, `../../Data/source_feasibility_report.md`, `../../Data/failed_sources.md`, `../../Data/REPRODUCIBILITY.md`

**Authoritative provenance for inherited data is `../../Data/manifest.json`.** The `data/raw/manifest.yaml` referenced in §7 is required only for data *this* working directory fetches.

**Phase position.** The ladder in §4 is reset by inheritance: Phase 4 (acquisition) and most of Phase 5 (imputation/QC) are complete in the parent. This repo enters at Phase 1 (blueprint extraction) → 2 (PAP) → 3 (scaffolding) → 6 (estimation), consuming inherited inputs.

## 1. Single source of truth

`docs/blueprint.pdf` is the project specification. No claim, dataset, estimand, or theorem enters this repo unless it derives from the blueprint or from a verified external source with a provenance file. When the blueprint is silent on a detail, mark `[VERIFY]` and stop — do not infer.

For data-architecture questions, `../../README.md` is consulted alongside the blueprint: it documents what was acquired, what failed, and which gaps were accepted.

## 2. AI governance (updated 2026-05-06, PI instruction)

The original boundary was a conservative initial scaffold. Per explicit PI instruction, the
pipeline is now fully AI-driven under PI supervision. The PI controls all seeds, inputs,
and final review. The agent operates as a controlled research assistant that writes,
estimates, and synthesises — but reports everything and flags uncertainty.

**Agent MAY produce (all sections):**
- All manuscript prose: abstract, introduction, data, identification, results, robustness,
  conclusion, appendices
- Figure and table captions; mechanical and narrative robustness sections
- Code (acquisition, cleaning, imputation, estimation, plotting)
- Draft identification narrative backed by data; flags interpretation for PI sign-off
- Literature search and summary (with provenance files per §7)
- Brainstorming and proposals for robustness checks
- Draft theorem statements when purely mechanical/definitional; flag derivations for PI

**Non-negotiable traceability rules (replace prior "MUST NOT" list):**
1. Every factual claim in prose must cite an `artifact_id` in `results/` or a
   `docs/verification/<key>.md` provenance file. No citation = no claim.
2. Uncertain claims are marked `[FLAG-FOR-PI-REVIEW: <reason>]` inline.
   Reasons include: non-mechanical theory step, literature judgment call, welfare
   implication, policy recommendation, or any claim the agent is not confident
   a competent referee would accept without challenge.
3. Theorem statements and proofs that require non-mechanical reasoning are
   scaffolded with the logical structure but flagged: the agent states the claim,
   writes what it would need to establish it, and asks PI for the proof step.
4. Calibration parameter values (Phase 7) are never written without PI sign-off.
5. Citations to real-world events require a `docs/verification/` provenance file
   with snippet ≤15 words, URL, and fetch date (same as §7).

**Agent asks for help when:**
- A step requires non-mechanical mathematical reasoning
- Literature framing involves judgment about contribution vs prior work
- A result is surprising enough that the agent cannot rule out a code error
- A policy or welfare claim depends on value judgements the agent should not make

The dashboard (`papers/paper1/dashboard.html`) is the authoritative traceable
map of all claims. The agent updates it when new results land or claims change.

## 3. Forbidden content (from blueprint §1.3)

These are hallucinations from earlier AI drafts. Never reintroduce:
- Vallarino (2026) sandpile economics / loss-of-dissipativity
- Forman–Ricci curvature applied to production networks
- "Hulten's theorem fails" (correct framing: its first-order approximation becomes inadequate)
- Bundesbank BBKI series / 30 June 2026 SDMX migration (the real series is WAI)
- Suez 2021 "22-day disruption tail" (correct: ~11 days)

## 4. Phase discipline

The project runs in this order. Do not skip ahead.

1. Blueprint extraction → `docs/blueprint_map.md`
2. Pre-analysis plan → `docs/pre_analysis_plan.md`, git-tagged `pap-v1.0` before any estimation code runs
3. Full scaffolding (subagents, slash commands)
4. Data acquisition → `data/raw/` (hashed, immutable). **Inherited from `../../Data/raw/` — see §0. New acquisitions only for gaps documented in `docs/blueprint_map.md` and `../../Data/failed_sources.md`.**
5. Imputation + QC → must pass blueprint §6.3 four-test validation. **Inherited status documented in `../../Data/source_feasibility_report.md`. New imputation only when the blueprint requires a series the parent did not produce.**
6. Estimation → `results/exploratory/` first
7. Promotion to `results/frozen/` (see §6 below)
8. Red-team pass against frozen results
9. Manuscript assembly from frozen artifacts only

`paper/` is read-only until step 9.

## 5. Pre-analysis plan discipline

Once `docs/pre_analysis_plan.md` is git-tagged `pap-v1.0`, every estimation specification must match it. Deviations are not allowed silently — they go in `docs/pap_amendments.md` with timestamp, rationale, and what was learned that justified the change. The verifier blocks commits to `code/03_estimate/` whose specs do not match the PAP or an entry in amendments.

## 6. Exploratory vs frozen results

`results/exploratory/` — anything goes. Failed models, dead-end variants, scratch.

`results/frozen/` — promotion requires all of:
- Raw inputs hashed and committed: parent-repo inputs identified by `parent_dataset_id` resolving to `../../Data/manifest.json`; this-repo inputs in `data/raw/manifest.yaml`
- Code commit pinned by SHA in the artifact's metadata
- Specification matches PAP (or a logged amendment)
- Verifier-agent passes
- Zero `[VERIFY]` markers in the artifact or its inputs (see §8; `[INHERITED-LIMITATION]` markers are permitted when properly cross-referenced)
- Promotion logged via git tag `frozen-<artifact-name>-<date>`

Frozen artifacts are append-only. Never overwrite. Never force-push.

## 7. Provenance

Every external citation requires `docs/verification/<bibkey>.md` containing:
- Source URL
- Fetch date (ISO 8601)
- Quoted snippet ≤15 words supporting the specific claim it backs
- Which artifact(s) cite it

No provenance file → no `\cite{}`. The verifier blocks LaTeX builds with unprovenanced citations.

For raw data:
- **Inherited data** — no new manifest entry. Reference by `parent_dataset_id` from `../../Data/manifest.json` in artifact metadata that consumes it. The parent manifest is the source of truth for hashes, fetch dates, and license notes.
- **Newly-acquired data** (this repo fetches) — entry in `data/raw/manifest.yaml` with: source URL, fetch date, sha256, intended use, license note.

## 8. The `[VERIFY]` and `[INHERITED-LIMITATION]` discipline

`[VERIFY: <what>]` — the blueprint is silent or a fact has not been confirmed. The verifier counts these. Locked artifacts (PAP, frozen results, paper sections) cannot contain `[VERIFY]`. Exploratory artifacts can.

`[INHERITED-LIMITATION: <what> — see <parent-repo-path>]` — a known data gap accepted in the parent repo (e.g. AIS Feb 28 – May 3 gap; Iran treated as ROW in IO tables; 138 tankers/day used as a point estimate; AGSI+ pre-2024 storage gap; Iran JODI ends 2018-07). These are not defects to resolve — they are inherited constraints to acknowledge. Permitted in locked artifacts when each one cross-references a specific entry in `../../Data/source_feasibility_report.md`, `../../Data/failed_sources.md`, or `../../Data/docs/`. The verifier checks the cross-reference exists; it does not block on the limitation itself.

## 9. Reproducibility

- Pinned environment: `environment.yml` (conda) or `pyproject.toml` + lockfile (uv)
- Seeded RNG (`SEED=20260501` project-wide unless a script documents otherwise)
- Idempotent scripts (rerun produces identical hashes)
- Raw data sha256-hashed: inherited in `../../Data/manifest.json`, this-repo in `data/raw/manifest.yaml`
- Single-command rebuild for *this* repo: `make all` regenerates every figure and table from inherited processed data plus this repo's code. `make all` assumes `../../Data/processed/` exists; for upstream rebuild run `cd ../.. && python3 code/rebuild_all.py` first.

## 10. Session-start checklist

On every new Claude Code session, before any other action:
1. Read this file
2. Read `../../README.md` (parent data inventory)
3. Read `docs/blueprint_map.md` if it exists
4. Read `docs/pre_analysis_plan.md` if it exists
5. Check current phase (§4) — refuse work that skips ahead
6. If user asks for forbidden content (§2), refuse and cite the rule

## 11. When in doubt

Go with the answer that would enable us to reach a publishable academic paper at a top journal. If was really really necessary and you truely didn't know what to do then ask.

## 12. Command discipline (enforced — violations restart the session)

Two patterns only:

**File inspection / search** → shell tools: `grep`, `head`, `tail`, `wc`, `jq`, `find`. One Bash call, no Python.

**Multi-step logic** → write a `.py` file in `code/scripts/`, run with `python3 code/scripts/name.py`.

**Prohibited:**
- `python3 -c "..."` — never
- `<<'EOF'` heredocs — never
- Mixing multiple concerns in one script (e.g. fetching + logging) — split them

**Markdown corruption guard:** Before submitting any Python in a Bash call, scan for `[word](http://...)` link syntax inside method chains. `path.read_text()` must never appear as `[path.read](http://path.read)_text()`. If any such pattern is present, the code is corrupted — rewrite before submitting.

**One concern per script.** A fetcher does not update the manifest inline; it calls `upsert_manifest()`. A registration script does not re-fetch; it reads an existing file.

Scripts in `code/scripts/` are part of the reproducibility package and must be self-contained and rerunnable.

## 13. Lineage discipline

Every claim in the final paper must trace backward to a primary source URL with a fetch date. The AEA Data Editor and *Econometrica* referees expect a complete lineage graph; without one, the replication review fails.

### 13.1 Artifact lineage headers

Every artifact produced by code in this repo (intermediate parquet/numpy, exploratory result, frozen result, figure, table, paper section) carries either an inline metadata header (text formats) or a sidecar `<artifact>.lineage.yaml` file (binary formats) listing:

- `artifact_id` — stable snake_case identifier, unique within the repo
- `produced_at` — ISO 8601 UTC timestamp
- `produced_by` — `{script_path, git_sha}` at time of production
- `inputs` — list of `{source, sha256, role}` where `source` is one of `parent_dataset_id:<id>`, `this_repo_dataset_id:<id>`, or `upstream_artifact_id:<id>`; `role` describes how the input feeds this artifact (e.g., `instrument`, `outcome`, `control`, `prior`)
- `pap_version` — `pap-v1.0` (or future tags) for locked artifacts; `exploratory` otherwise
- `seed` — RNG seed if any random operation occurred (default `20260501`)

Forbidden: artifacts produced from no recorded input, or from inputs whose `sha256` does not match the manifest at production time. The verifier blocks promotion of any such artifact.

### 13.2 Manifest `consumed_by` field

Every entry in `data/raw/manifest.yaml` carries a `consumed_by:` list of downstream `artifact_id`s that depend on it. Register scripts add entries when an artifact reads the input. The field is optional at registration time (empty list) and grows as artifacts are produced.

Inherited parent-repo entries cannot be modified (the parent owns its provenance). A parallel index `docs/lineage/parent_consumers.yaml` maps each `parent_dataset_id` consumed by this repo to a list of this-repo `artifact_id`s. The lineage graph treats the two indexes symmetrically.

### 13.3 Lineage graph

`docs/lineage/graph.json` is the materialised dependency graph. Regenerate via `make lineage`. The file is **not committed** — it is rebuildable from artifact headers and manifest entries on any clean checkout. `make verify-lineage` walks the graph and confirms every paper claim resolves backward to a primary source within ≤6 hops.

### 13.4 Paper claims sidecars

For every numbered claim, statistic, figure number, or estimate appearing in `paper/<file>.tex` (or `.md`), a sidecar `paper/<file>.claims.yaml` lists each claim:

```yaml
claims:
  - claim_id: hormuz_main_irf_h4
    text_hash: <sha256 of the claim sentence>
    artifact_id: s1_wai_headline
    location: "Section 4.2 paragraph 3, equation (12)"
```

The verifier checks that every `claim_id` in a sidecar resolves to an artifact that exists in `results/frozen/` and that the artifact's lineage chain terminates at a primary source.

### 13.5 Enforcement

- **New artifacts** (produced from Session 3.8 onward) must carry full lineage headers.
- **Existing artifacts** are grandfathered with stub lineage entries pointing to their manifest entry, no `inputs` claimed. Backfill rules in `docs/lineage/backfill_plan.md`.
- **Verifier Check #9** (lineage integrity) triggers on commits to `results/frozen/` and `paper/`. It does not block commits to `code/`, `data/raw/`, or `results/exploratory/`.

## 14. Commit hygiene

Each commit must be scope-clean. The agent must not bundle uncommitted prior-session edits with new work. If unrelated uncommitted changes are detected at commit time, surface them and either commit them separately first (with their own scope-accurate message) or stash them. Do not let unrelated edits ride along on a scope-named commit.

Operationally:
- Run `git status` before every commit. If any modified or staged files fall outside the current session's stated scope, stop and decide.
- Untracked files do not bundle automatically and pose no ride-along risk on a `git add <specific paths>` commit. Surface them in the session reply, do not act on them without explicit instruction.
- If a separate-commit-first path is taken, the prior-scope commit must carry its own message describing what it actually contains (not the current session's name). The current session's commit then lands clean.

This rule was added in Session 3.96 after the agent repeatedly bundled un-committed prior-session edits with scope-named commits in Sessions 3.8 and 3.95. The pre-commit hook does not enforce this; it is an agent-discipline rule that the verifier-agent may inspect on `/verify` invocation by reading the staged diff and flagging out-of-scope file paths against the commit message.

### 14.1 Paper-use catalog discipline

Every session that produces or modifies a result artifact must update `docs/paper_use_catalog.md` *before* committing. The update either:

- (a) **adds new rows** for newly-produced artifacts mapping them to a `claim_id` and target paper section, status=`exploratory`;
- (b) **updates status fields** (`exploratory` → `locked` → `promoted`) when artifacts move through the §6 promotion pipeline;
- (c) **adds new pending claims** when a session reveals a new evidentiary need so future sessions know to produce it; or
- (d) **marks deprecated rows** as exceptions in the inventory cross-check (e.g., v1 superseded by v2).

The catalog is append-only by session. Status transitions are logged in the row's `last_updated` field. The schema and current rows are documented in `docs/paper_use_catalog.md` itself.

The verifier-agent Check #6 (frozen artifact metadata) is extended to require that any artifact promoted to `results/frozen/` has a corresponding catalog row with status `promoted` or `locked`. Block on missing catalog row.

The catalog is forward-looking plumbing — it records *planned* claims for human authorship per CLAUDE.md §2 (the agent does not write paper claims, only their structural mapping). Phase 9 manuscript assembly walks the catalog forward to draft each section against the locked / promoted artifacts.

This rule was added in Session 4.12 to prevent reverse-engineering of provenance during manuscript assembly.

## §15 — Flagship Fork Protocol

### §15.1 Purpose

The project has pivoted from a three-paper series to a single flagship paper (cross-commodity dose-response identification of a maritime-chokepoint supply shock), targeting AEJ:Macroeconomics. The original time-series Local Projection paper ("Paper 1") is frozen and folded into the flagship as the motivating single-asset case. This section defines the scope partition, the read-only rule, the catalog scope field, and the verification-first data gate that keep the repository — and therefore the replication package — clean.

### §15.2 Scope partition

Every path in the repository belongs to exactly one scope. The catalog (`docs/paper_use_catalog.md`) records the scope of every artifact via a `scope` field.

| Scope | Paths (non-exhaustive) | Mutability |
|---|---|---|
| `shared` | `code/01_acquire`, `code/02_build`, `shared.py`, HAC / wild-cluster-bootstrap utilities | Extend additively. Do not destructively alter logic the frozen paper depends on. |
| `paper1-frozen` | `papers/paper1/`, `code/03_estimate/` | **READ-ONLY.** Copy from, never edit in place. |
| `flagship` | `papers/flagship/`, `code/08_cross_commodity/` | Active development. |
| `archived` | Romano-Wolf / FWER apparatus, kitchen-sink robustness battery | Retained for audit trail; marked `status: archived`; not used in the flagship and not deleted. |

### §15.3 Read-only rule (frozen scope)

`papers/paper1/` and `code/03_estimate/` are frozen at git tag `paper1-frozen-v6` (recovery branch `paper1-archive`). To reuse their content in the flagship, **copy** the relevant file or fragment into the `flagship` scope and adapt the copy. **Editing a frozen path in place is a surface-and-stop condition** — stop and surface for direction rather than proceeding.

Rationale: the frozen paper must remain a legible, citeable artifact, and the replication package must show a clean separation between the superseded single-asset analysis and the flagship cross-sectional analysis.

### §15.4 Catalog scope field

Every catalog row carries `scope ∈ {shared, paper1-frozen, flagship, archived}`. Existing rows are tagged during the pivot. Every new flagship artifact is born tagged `flagship`. A reviewer (or any agent) can filter the catalog by scope to see exactly what is load-bearing for the submission.

### §15.5 Verification-first data gate (Phase 0)

No external factual claim or data series enters the flagship as a usable input until it has a **primary-source provenance file** under `docs/verification/`. This applies with particular force to figures originating from AI-generated research summaries, which may be confabulated.

Each load-bearing external claim is classified:
- **CONFIRMED** — primary source located; provenance file created (bibkey, source URL, fetch date, ≤15-word verbatim snippet, cited_by).
- **KILLED** — primary source contradicts the claim or cannot be located.
- **UNVERIFIABLE** — no accessible primary source exists.

A data series must additionally be **reproducibly acquirable** through a documented, accessible source (the standard set by PortWatch and FRED) to anchor identification. A real-but-unacquirable series is flagged and may not silently enter the analysis.

KILLED or UNVERIFIABLE load-bearing claims are surfaced for PI direction before the dependent analysis proceeds.

### §15.6 Verifier extension

The pre-commit verifier is extended for `flagship`-scope commits to enforce §15.5: a commit introducing a new data series or external figure must reference a corresponding provenance file. Existing pre-commit checks (forbidden content, citation provenance, lineage integrity, AI-governance claimref resolution) continue to apply unchanged.

### §15.7 AI-use disclosure

The paper is heavily AI-assisted in drafting and analysis orchestration. The resolution is disclosure per the target journal's policy, not detector evasion. Before submission, confirm the current AEA / AEJ:Macroeconomics AI-use disclosure requirement and prepare compliant disclosure language. Prose quality is pursued for its own sake (clear economics writing), not to defeat detection.

### §15.8 Superseded roadmap

`papers/SERIES_PLAN.md` (the original three-paper roadmap) is superseded by the single-flagship plan and is rewritten as part of the pivot. Until rewritten, it is non-authoritative; the flagship onboarding brief and this addendum govern.
