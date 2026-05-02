# Binding Bottlenecks — Project Constitution

This file governs every Claude Code session in this repo. Read it fully on session start. If anything below conflicts with a user instruction, this file wins unless the user explicitly overrides a named rule.

## 1. Single source of truth

`docs/blueprint.pdf` is the project specification. No claim, dataset, estimand, or theorem enters this repo unless it derives from the blueprint or from a verified external source with a provenance file. When the blueprint is silent on a detail, mark `[VERIFY]` and stop — do not infer.

## 2. AI governance (from blueprint §8.5.1)

**Agent MAY produce:**
- Boilerplate prose for data appendix, replication appendix, variable definitions
- Figure and table captions, mechanical robustness tables
- Code (acquisition, cleaning, imputation, estimation, plotting)
- Code review and bug-finding
- Translation between Python/R/Julia
- Literature search assistance
- Brainstorming for robustness checks (proposals only — human decides)

**Agent MUST NOT produce:**
- Theorem statements or proofs
- Identification narrative or interpretation of estimates
- Calibration parameter values
- Headline framing, abstract, introduction, conclusion, contribution paragraph
- Citations or factual claims about real-world events without a provenance file
- Final manuscript prose without explicit human review request

If asked to produce a forbidden item, refuse and point to this section.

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
4. Data acquisition → `data/raw/` (hashed, immutable)
5. Imputation + QC → must pass blueprint §6.3 four-test validation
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
- Raw inputs hashed and committed
- Code commit pinned by SHA in the artifact's metadata
- Specification matches PAP (or a logged amendment)
- Verifier-agent passes
- Zero `[VERIFY]` markers in the artifact or its inputs
- Promotion logged via git tag `frozen-<artifact-name>-<date>`

Frozen artifacts are append-only. Never overwrite. Never force-push.

## 7. Provenance

Every external citation requires `docs/verification/<bibkey>.md` containing:
- Source URL
- Fetch date (ISO 8601)
- Quoted snippet ≤15 words supporting the specific claim it backs
- Which artifact(s) cite it

No provenance file → no `\cite{}`. The verifier blocks LaTeX builds with unprovenanced citations.

Every raw data file requires an entry in `data/raw/manifest.yaml` with: source URL, fetch date, sha256, intended use, license note.

## 8. The `[VERIFY]` discipline

Whenever the blueprint is silent or a fact has not been confirmed, mark `[VERIFY: <what needs verification>]` inline. The verifier counts these. Locked artifacts (PAP, frozen results, paper sections) cannot contain `[VERIFY]`. Exploratory artifacts can.

## 9. Reproducibility

- Pinned environment: `environment.yml` (conda) or `pyproject.toml` + lockfile (uv)
- Seeded RNG (`SEED=20260501` project-wide unless a script documents otherwise)
- Idempotent scripts (rerun produces identical hashes)
- Raw data sha256-hashed in `data/raw/manifest.yaml`
- Single-command rebuild: `make all` regenerates every figure and table from raw data

## 10. Session-start checklist

On every new Claude Code session, before any other action:
1. Read this file
2. Read `docs/blueprint_map.md` if it exists
3. Read `docs/pre_analysis_plan.md` if it exists
4. Check current phase (§4) — refuse work that skips ahead
5. If user asks for forbidden content (§2), refuse and cite the rule

## 11. When in doubt

Stop and ask. Do not infer. Do not invent. The cost of a clarifying question is one round-trip; the cost of a hallucinated citation is the paper.
