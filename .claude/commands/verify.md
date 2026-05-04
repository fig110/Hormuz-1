Invoke the verifier on a staged git diff or a named file/directory path.

## Usage

```
/verify                    # verify staged diff (pre-commit mode)
/verify docs/pre_analysis_plan.md   # verify a specific file
/verify results/frozen/    # verify all artifacts in a directory
```

## Steps the verifier runs (from verifier-agent.md)

1. **Forbidden content scan** — grep for Vallarino, sandpile, Forman-Ricci, Hulten fails, BBKI, SDMX migration, Suez 22-day. Exclusions: docs/blueprint_map.md, docs/pap_decisions.md, verifier-agent.md, CLAUDE.md, .claude/agents/, .claude/commands/, data/raw/acquisition_log.md, code/01_acquire/event_dates.yaml.

2. **Unresolved open-question markers** — grep for `[VERIFY` in locked paths: docs/pre_analysis_plan.md (locked once pap-v1.0 tag exists), results/frozen/**, paper/**.

3. **Citation provenance** — for every `\cite{key}` in paper/ or locked artifacts, confirm docs/verification/<key>.md exists with url, fetch_date, snippet (≤15 words), cited_by.

4. **PAP-specification match** — for files in code/03_estimate/, compare spec parameters against docs/pre_analysis_plan.md; require docs/pap_amendments.md coverage for any deviation.

5. **Raw data integrity** — for data/raw/ files in this repo: every file in data/raw/manifest.yaml has a sha256 that matches the file on disk. Passes vacuously if data/raw/ has no committed files.

6. **Frozen artifact metadata** — for results/frozen/ artifacts: require code_commit_sha, pap_version, produced_at, and either raw_data_hashes or parent_dataset_ids in the metadata header.

7. **AI-governance violations** — for paper/ commits: flag agent-authored sections without `# human-reviewed: <date>` that should be human-authored (theorems, abstract, introduction, conclusion, identification narrative).

8. **INHERITED-LIMITATION cross-references** — for every `[INHERITED-LIMITATION: ...]` in any committed artifact: the `see <path>` target must exist and contain a keyword match.

## Expected output format

```
VERIFIER: PASS
checks_run: [1, 2, 3, 4, 5, 6, 7, 8]
notes: <non-blocking observations>
```

or

```
VERIFIER: BLOCK
failed_check: <number and name>
location: <file:line>
reason: <one sentence>
remediation: <what to do>
rule: CLAUDE.md §<n>
```

If BLOCK: fix the issue and re-run /verify before committing.
