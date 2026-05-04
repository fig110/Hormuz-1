Promote a result artifact from results/exploratory/ to results/frozen/.

This command runs the full verifier (all 8 checks), generates the artifact's metadata header, copies the file, and creates the git tag.

## Usage

```
/promote results/exploratory/estimation/s1_wai_headline.parquet
/promote results/exploratory/imputation/bdti_imputed.parquet
```

## Steps

### Step 1 — Pre-flight checks
1. Confirm the artifact exists in `results/exploratory/`
2. Confirm the file is NOT already in `results/frozen/` (no overwrite allowed)
3. Read the artifact's embedded metadata header; confirm all required fields present:
   - `code_commit_sha` — must exist in `git log`
   - `pap_version` — must equal `pap-v1.0`
   - `produced_at` — ISO 8601 timestamp
   - Either `parent_dataset_ids` (IDs from `../../Data/manifest.json`) or `raw_data_hashes` (from `data/raw/manifest.yaml`) or both

### Step 2 — Full verifier run
Run /verify on the artifact path. All 8 checks must pass. If BLOCK on any check: stop, report the failure, do not copy.

### Step 3 — Generate frozen metadata header
Append to the metadata header (or write a companion `<artifact>.meta.yaml`):
```yaml
frozen_at: <ISO 8601>
frozen_by: <git config user.name>
code_commit_sha: <git rev-parse HEAD>
pap_version: pap-v1.0
verifier_pass: true
parent_dataset_ids:
  - <id1>
  - <id2>
raw_data_hashes:
  <series>: <sha256>
```

### Step 4 — Copy to results/frozen/
```bash
cp results/exploratory/<path> results/frozen/<path>
```
Preserve the directory structure under results/frozen/.

### Step 5 — Commit and tag
```bash
git add results/frozen/<artifact>
git commit -m "Promote <artifact> to frozen"
git tag frozen-<artifact-basename>-<YYYY-MM-DD>
```

## Rules

- Never overwrite an existing frozen artifact
- Never force-push a frozen tag
- If any step fails, stop and report; do not create a partial promotion
- The human must confirm before the git tag is applied (ask for confirmation in this step)
- Frozen artifacts are append-only per CLAUDE.md §6
