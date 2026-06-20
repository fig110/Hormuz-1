# ANALYSIS_LOG — Hormuz 2026 Connectedness Study

Append-only analysis log (PROJECT_SPEC §3.2). Every analysis/estimation that
produces a number gets an entry, written WHEN it runs:

`analysis_id | what_it_computes | input_series (by series_id) | code_path + commit_sha | software_versions | output_artifact_path + sha256 | date_run`

Rules:
- Estimation is DECOUPLED from plotting: estimation writes a committed output;
  plotting READS that output and cannot recompute it.
- Every figure/table in the paper names the `analysis_id` and output artifact it
  draws from.
- A re-run that changes a committed number is a SURFACE event, logged with
  old→new and cause — never a silent overwrite.

> **APPEND-ONLY.** Add entries; never rewrite existing ones.

---

## Entries

*(none yet — no analysis has run. The setup session (2026-06-16) copied and
hash-verified inputs only; it ran no estimation. The first entry will be the
Gate-1 TVP-VAR connectedness estimation.)*
