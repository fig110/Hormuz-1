# Parent-manifest description correction (documented once, 2026-07-15)

The parent repo is READ-ONLY from this working directory (CLAUDE.md §0), so the
correction is logged here instead of editing `../../Data/manifest.json`.

**Entry:** `parent_dataset_id: imf_portwatch_chokepoints_daily`
(`../../Data/raw/block_a_chokepoint/portwatch/portwatch_chokepoints_daily.csv`).

**Discrepancy:** the manifest `description` says the file covers "8 maritime
chokepoints". **Measured 2026-07-15:** the committed file contains **28 distinct
`portname` values**, including `Cape of Good Hope`, `Panama Canal`, and all four
follow-on candidate chokepoints, with full daily coverage 2019-01-01 → 2026-04
(74,844 data rows). Hashes and data are unaffected; the description simply
undersells the acquisition.

**Why it matters:** the follow-on BAM feasibility gate (PAP §5, PASS at commit
`9bb2d73`) and the dose-commensurability measurements depend on chokepoints
outside the described eight. Any auditor reconciling the manifest description
against consumers of this dataset should read this note rather than suspect a
data substitution.

**Verification:** `cut -d, -f6 <file> | sort -u` lists the 28 portnames; see also
`code/scripts/inspect_crossevent_coverage.py` and
`results/exploratory/followon_scoping/ANALYSIS_LOG.md`.
