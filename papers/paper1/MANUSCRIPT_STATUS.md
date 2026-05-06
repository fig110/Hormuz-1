# Paper 1 — Manuscript Status

Final agent-side status as of Session 7.8 (2026-05-07).

After this session, the agent's structural work on Paper 1 is complete.
Remaining work is PI manuscript review, revision-pass agent session
applying PI edits, and submission preparation.

---

## High-level status

| Metric | Value |
|---|---|
| Open `\flagpi{}` macros (active) | **0** |
| Open verifier blockers | 0 |
| Single open issue | Carrière-Swallow citation pending PI confirmation (Session 7.8 reply (i)) |
| Last verifier run | PASS (8/8 checks) — Session 7.8 Stages 2–7 commit |
| Overleaf bundle | `papers/paper1/latex/overleaf_bundle/` (321 KiB) and `overleaf_bundle.tar.gz` (124 KiB) |
| HEAD commit | `4dc9219` (Session 7.8 Stages 2–7) |

---

## Section line counts and estimated page counts

Page estimates use ~30 line-equivalents per double-spaced page; ~50 for
single-spaced bibliography.

| Section | File | Lines | Est. pages |
|---|---|---:|---:|
| Abstract | `abstract.tex` | 47 | 1.5 |
| Introduction | `introduction.tex` | 160 | 5–6 |
| Data | `data.tex` | 252 | 8–9 |
| Identification | `identification.tex` | 307 | 10–11 |
| Results | `results.tex` | 204 | 7 |
| Robustness | `robustness.tex` | 207 | 7 |
| Discussion + Conclusion | `conclusion.tex` | 234 | 8 |
| Appendix A — Data | `appendix_data.tex` | 183 | 6 |
| Appendix B — Robustness | `appendix_robustness.tex` | 127 | 4 |
| Bibliography | `bibliography.bib` | 173 | 4 (1-col) |
| **Estimated total** | | **1,894 lines** | **~60–65 pages** |

The 60–65-page estimate assumes the current double-spacing setting in
`main.tex` (`\doublespacing`) and `[12pt,a4paper]`. With single-spacing
and a typical journal-submission template (e.g., AER, RFS), the
manuscript would compress to roughly 30–35 pages.

---

## Citation count

Unique active bibkeys cited in section files: **15**

1. `arslanalp_2025_imf_wp` — Arslanalp/Koepke/Verschuur 2025 IMF WP/25/93
2. `baumeister_hamilton_2019_aer` — AER 109(5) 1873–1910
3. `cerdeiro_2020_imf_wp` — IMF WP/20/47 (vessel-tracking dataset)
4. `cerdeiro_2020_imf_wp_ais` — IMF WP/20/57 (AIS proof-of-concept)
5. `fred_brent_documentation` — FRED DCOILBRENTEU
6. `hamilton_1983_jpe` — JPE 91(2) 228–248
7. `jorda2005estimation` — AER 95(1) 161–182
8. `kanzig_2021_aer` — AER 111(4) 1092–1125
9. `kilian_2009_aer` — AER 99(3) 1053–1069
10. `komaromi_2022_imf_wp` — IMF WP/22/59
11. `montieloleaplagborg2021` — Econometrica 89(4) 1789–1823
12. `neweywest1987` — Econometrica 55(3) 703–708
13. `paolo_2024_nature` — Nature 625 85–91
14. `portwatch_methodology_page` — IMF PortWatch web
15. `stock_watson_2018` — Economic Journal 128(610) 917–948

All 15 bibkeys have corresponding `docs/verification/<key>.md`
provenance files with URL, fetch_date, snippet (≤15 words), and
cited_by fields.

---

## Claim coverage

- Active `\claimref{}` invocations across section files: **86 total**
  (41 unique claim IDs).
- Catalog rows in `docs/paper_use_catalog.md`: **87**.
- Status mix: nearly all `confirmed`/`exploratory`/`mapped`; one row
  (`brent_historical_peak_comparison`) is exploratory and tied to a
  utility script rather than a frozen artifact.

---

## Figures and tables

**Figures bundled** (9 PDFs): `fig1_eight_chokepoint_placebo`,
`fig1_appendix_8chokepoints`, `fig2_lp_iv_irfs_family_b`,
`fig3_cross_event_brent_h1`, `fig4_hormuz_event_timeline`,
`fig5_ais_transit_collapse`, `fig6_trapped_vessel_index`,
`fig7_pretrends_clean`, `fig8_permutation_histogram`.

**Tables bundled** (6 LaTeX fragments): `tab1_lp_iv_family_b_hormuz`,
`tab2_cross_event_h1`, `tab3_family_a_vs_b`, `tab4_summary_stats`,
`tab6_hac_bandwidth`, `tab7_window_sensitivity`, `tab8_alt_xt`.

> Note: `tab2_cross_event_h1` is bundled but not currently `\input`'d;
> the manuscript uses `\ref{tab:crossevent}` which does not resolve to
> any active label. PI may wire this in during revision (see Session 7.8
> reply (i)).

---

## Open issues for PI review

1. **Carrière-Swallow citation (Session 7.8).** PI-supplied
   `carriere_swallow_2023_imf_wp` (proposed IMF WP/23/172, 2023) does
   not match any actual IMF paper. Closest match is WP/22/61 (2022)
   "Shipping Costs and Inflation," but its content (1992–2021 shipping
   cost shocks) does not match the PI-supplied prose framing about the
   2024 Bab-el-Mandeb disruption. Per S1 ("do not substitute"), the
   sentence has been omitted from the introduction maritime-literature
   paragraph and the conclusion three-literature paragraph; `%%`
   comments document the omission. PI confirmation needed.

2. **`tab:crossevent` dangling reference.** Pre-existing: the label
   referenced is `tab:cross_event_h1` in `tab2_cross_event_h1.tex`, and
   the table is not `\input`'d in the manuscript. Either rename the
   label or add the `\input` (with `\ref` updates) during revision pass.

3. **Author block.** `main.tex` line 51–53 still carries
   `\flagpi{Author names and affiliations --- PI to complete}`. This is
   deliberately retained — author identity is PI's call.

4. **Title-page formatting.** `main.tex` line 5 carries a top-of-file
   FLAG-FOR-PI-REVIEW comment about journal-style alignment (AER vs
   RFS vs Econometrica vs JFE templates differ in title-page handling).

---

## PI review checklist (next pass)

Suggested order:

1. **Compile the Overleaf bundle.**
   - Upload `papers/paper1/latex/overleaf_bundle.tar.gz` to Overleaf
     via `New Project` -> `Upload Project`.
   - Set main file to `main.tex`; click `Recompile`.
   - Confirm clean compile (modulo the noted dangling `tab:crossevent`
     reference, which produces a `??` not a fatal error).

2. **Read the full PDF** end-to-end. Mark up prose revisions in a
   separate document (annotated PDF, separate `.md`, or directly via
   the Overleaf interface).

3. **Check factual numbers** against `docs/paper_use_catalog.md`
   claim rows. Any number in the manuscript should be reproducible from
   the named artifact.

4. **Resolve the Carrière-Swallow citation.** Either supply the correct
   IMF WP number / journal article reference, or explicitly choose to
   omit the sentence; notify the agent for follow-up provenance creation
   if a citation is to be added.

5. **Confirm or adjust JEL codes.** Currently F14, Q43, C26, C53, C58
   in `abstract.tex`. PI override at any time.

6. **Author block and affiliations.** Update `main.tex` line 52.

7. **Decide submission timing.** The frozen 2026-05-04 data cut implies
   ~64 trading days of post-event observations. The decision-gate
   schedule in `docs/decision_gates.md` (if extant) indicates the next
   re-estimation point. PI may opt to:
   - submit now with the current sample (Hormuz Family B headline result
     stable), and request expanded sample at R&R; or
   - wait for the next decision-gate window before submission.

8. **Revision-pass agent session.** When PI markup is ready, a
   follow-up session can apply edits, regenerate the Overleaf bundle,
   re-run `/verify`, and produce a clean revision diff for PI sign-off.

---

## Reproducibility

- All raw data hashed; parent-repo provenance in `../../Data/manifest.json`,
  this-repo provenance in `data/raw/manifest.yaml`.
- All code commits traceable; HEAD `4dc9219`.
- Single-command rebuild from inherited processed data: `make all`
  (assumes `../../Data/processed/` exists; for upstream rebuild run
  `cd ../.. && python3 code/rebuild_all.py` first).
- Replication package URL: `[REPLICATION_PACKAGE_URL_TBD]` — to be
  replaced with Zenodo DOI at submission.

---

## Session timeline (Paper 1)

| Session | Scope |
|---|---|
| 7.0–7.2 | Empirical scaffolding; 8 readiness experiments; eight-chokepoint placebo; clean pre-trends |
| 7.3 | Identification §4 first draft; bibliography seeded |
| 7.4 | All factual sections drafted; 11 \\flagpi stubs queued |
| 7.5 | Stooq blocker; PortWatch/Paolo provenance; introduction draft; exclusion-restriction defense; conclusion + abstract finalisation |
| 7.6 | ECB SDW EURO STOXX 50 acquisition blocker surfaced (per S4) |
| 7.7 | Pillar 1 framing softened; mechanical \\flagpi stubs resolved (Brent peak, GFW citation); PI authorship queue created |
| 7.8 | 6 PI-authorship \\flagpi macros resolved with PI-supplied prose; 6 literature provenance files; Overleaf bundle generated |

Total commits across paper-drafting sessions: 30+ (see `git log`).
