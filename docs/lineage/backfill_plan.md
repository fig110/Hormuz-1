# Lineage Backfill Plan

CLAUDE.md §13 requires every artifact to carry a lineage record. This file
documents how the rule applies to artifacts that already exist or are
inherited from the parent repo.

Generated: Session 3.8 (2026-05-05). Update as the project advances.

---

## Three classes of artifact

### A. Inherited parent-repo artifacts (`../../Data/processed/**`)

**Rule:** No retrofit. The parent repo owns its own provenance via
`../../Data/manifest.json` and `../../Data/REPRODUCIBILITY.md`. This repo
references inherited artifacts by `parent_dataset_id` in the `inputs:` list
of each consuming artifact's lineage record. The parent's manifest is the
authoritative hash source; this repo does not duplicate or re-hash it.

`docs/lineage/parent_consumers.yaml` is this repo's reverse index — for each
parent `dataset_id` consumed by a this-repo artifact, the file lists the
consuming `artifact_id`s. Maintained by `code/utils/lineage.py:update_consumed_by(scope="parent")`.

### B. This-repo raw inputs (entries in `data/raw/manifest.yaml`)

**Rule:** Manifest entry IS the lineage anchor. Every entry already carries
`source_url`, `fetch_date`, `sha256`, `intended_use`, and `license_note`.
Adding a `consumed_by:` list (downstream `artifact_id`s) is the only
extension. Maintained by `code/utils/lineage.py:update_consumed_by(scope="this_repo")`
when an artifact reads the input.

No retrofit needed for the existing entries; `consumed_by` populates as
artifacts are produced.

### C. This-repo derived artifacts

**Rule depends on artifact age.**

#### C1. New artifacts (Session 3.8 onward)

Full enforcement. Every new artifact under `results/exploratory/`,
`results/frozen/`, `data/processed/`, or `paper/` must carry a complete
lineage sidecar at production time. Producers call
`code/utils/lineage.py:write_lineage_header(...)` immediately after writing
the artifact.

#### C2. Pre-3.8 artifacts (none currently exist)

As of Session 3.8, the repo contains zero this-repo derived artifacts.
`results/exploratory/` and `results/frozen/` are empty (only `.gitkeep`).
No backfill is needed because nothing pre-dates the rule.

If, in a later session, an artifact is discovered that pre-dates §13 and
cannot be re-produced from current code (e.g. an external collaborator's
contribution), it is **grandfathered** with a stub lineage record:

```yaml
artifact_id: <id>
produced_at: <best-known timestamp or "unknown">
produced_by:
  script_path: "grandfathered (pre-§13)"
  git_sha: "grandfathered"
inputs: []   # empty, but every grandfathered artifact must list the
             # manifest entries OR parent_dataset_ids it logically depends
             # on, in a `presumed_inputs:` list with no sha256s claimed
presumed_inputs:
  - source: parent_dataset_id:<id>
    role: <one-line description>
pap_version: exploratory
seed: 20260501
grandfathered: true
grandfather_reason: <one-sentence explanation>
```

The `grandfathered: true` flag exempts the artifact from Check #9 input
resolution. The artifact CANNOT be promoted to `results/frozen/` while
grandfathered — it must be re-produced under the full rule first.

---

## Enforcement timeline

| Phase | Date / commit | Rule |
|---|---|---|
| Pre-3.8 | up to 8ee8096 | No lineage rule. Zero derived artifacts exist. |
| 3.8 onward | this commit forward | Full rule for all new artifacts. Grandfathering available only with `grandfathered: true` flag and only for `results/exploratory/`. |
| First frozen promotion | future Session 6+ | Verifier Check #9 begins blocking. No grandfathered artifact may be promoted. |

---

## Per-class checklist

When a producer creates an artifact, the producer's script must:

1. Compute `inputs` list with each input's `source`, `sha256` (looked up at production time), and `role`.
2. Call `write_lineage_header(artifact_path, artifact_id, inputs, produced_by, pap_version, seed)` after writing the artifact.
3. For every `this_repo_dataset_id` input: call `update_consumed_by(input_id, artifact_id, "this_repo")`.
4. For every `parent_dataset_id` input: call `update_consumed_by(input_id, artifact_id, "parent")`.
5. For every `upstream_artifact_id` input: no consumed_by update needed (the upstream artifact's sidecar is unchanged; the new artifact's sidecar already records the dependency).

Failure to perform steps 1–5 means the artifact will not appear in the
lineage graph and the verifier will block its promotion.

---

## Open questions for future sessions

- **Imputed series (BDTI, BCTI, JWC AP, daily inflation):** these are
  derived, not raw. The imputation pipelines should treat each imputed
  series as a derived artifact with `inputs` listing the parent and
  this-repo raw covariates that fed the imputation. Then estimation code
  reads the imputed series via `upstream_artifact_id`.

- **Robustness battery (34 specs, PAP §10):** each spec produces a
  separate artifact under `results/exploratory/robustness/`. Each must
  carry its own lineage record; the lineage graph will show 34 fan-out
  edges from the headline data inputs.

- **Figure regeneration (Phase 7):** figures are re-produced at the very
  end of the pipeline. Each figure needs its own claims sidecar (paper
  side) AND its own lineage sidecar (figure-PDF side) so a referee can
  trace any chart line backward to a primary source.
