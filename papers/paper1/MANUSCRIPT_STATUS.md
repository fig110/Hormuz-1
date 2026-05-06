# Paper 1 — Manuscript Status

Final agent-side status as of Session 7.11 (2026-05-07).
Last manuscript-content update: Session 7.10. Last
infrastructure-handoff update: Session 7.11.

After this session, the agent's structural work on Paper 1 is complete.
Remaining work is PI manuscript review and submission preparation.

---

## High-level status

| Metric | Value |
|---|---|
| Open `\flagpi{}` macros (active) | **0** |
| Open verifier blockers | 0 |
| Open issues | **None** |
| Last verifier run | PASS (8/8 checks) — Session 7.10 cleanup commit |
| Overleaf bundle | `papers/paper1/latex/overleaf_bundle/` (322 KiB) and `overleaf_bundle.tar.gz` (124 KiB) |
| HEAD commit | `bbc8ae7` (Session 7.10 cleanup) plus subsequent Session 7.11 handoff commits |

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

> Citation count is unchanged from Session 7.8: the proposed
> `carriere_swallow_2023_imf_wp` entry was never added as an active
> `\cite` call (provenance verification failed in Session 7.8 Stage 1
> per S1 "do not substitute"); Session 7.9 formalised the drop by
> removing the queued `%%` comment blocks and adding a maritime
> bridge sentence.

---

## Claim coverage

- Active `\claimref{}` invocations across section files: **91 total**
  (42 unique claim IDs; +5 invocations / +1 unique since Session 7.8
  with the addition of `h5_break_documented`).
- Catalog rows in `docs/paper_use_catalog.md`: **88**.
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

**Tables bundled** (7 LaTeX fragments, all `\input`'d in compiled output):
`tab1_lp_iv_family_b_hormuz`, `tab2_cross_event_h1` (NEW Session 7.9 —
now `\input`'d in §5.4), `tab3_family_a_vs_b`, `tab4_summary_stats`,
`tab6_hac_bandwidth`, `tab7_window_sensitivity`, `tab8_alt_xt`.

> All `\ref{}` cross-references resolve. The Session 7.8-flagged
> `tab:crossevent` dangling reference was fixed in Session 7.9 by
> renaming the label in `tab2_cross_event_h1.tex` and `\input`'ing
> the table in §5.4 Cross-Event Consistency.

---

## Open issues for PI review

**None blocking.** Three lightweight items remain that are PI judgment
calls, not agent-resolvable defects:

1. **Author block.** `main.tex` line 51–53 carries
   `\flagpi{Author names and affiliations --- PI to complete}`. This
   is deliberately retained — author identity is PI's call. Note that
   this `\flagpi{}` lives in `main.tex`, not in `sections/*.tex`, so
   it does not appear in the section-level zero-flagpi count.

2. **Title-page formatting.** `main.tex` line 5 carries a top-of-file
   FLAG-FOR-PI-REVIEW comment about journal-style alignment (AER vs
   RFS vs Econometrica vs JFE templates differ in title-page handling).

3. **Submission timing.** The frozen 2026-05-04 data cut implies ~64
   trading days of post-event observations. PI may opt to submit now
   with the current sample (Hormuz Family B headline result is stable),
   or wait for the next decision-gate window before submission.

---

## PI Review Checklist

1. Download `papers/paper1/latex/overleaf_bundle.tar.gz` (117 KiB).
2. Upload to Overleaf as a new project; main file is `main.tex`.
3. Recompile; verify all figures, tables, and citations render.
4. Read the full PDF for layout, prose flow, and any factual concerns.
5. Mark up revisions in a separate document (annotated PDF, separate
   `.md`, or directly via the Overleaf interface).
6. Decide: submit now, or wait for additional post-event data
   accumulation under the project's decision-gate schedule.
7. If submitting: prepare cover letter, finalize replication-package
   URL (currently `[REPLICATION_PACKAGE_URL_TBD]`; replace with Zenodo
   DOI), anticipate referee concerns.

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
- All code commits traceable; HEAD `09ac6ac` (Session 7.9 Stage 4).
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
| 7.9 | Carrière-Swallow citation dropped per PI decision; 4 PI revisions applied (h=5 break definition added; "complementary to" softened to "complements"; maritime bridge sentence; "freely-accessible public sources" qualifier); `tab:crossevent` dangling reference fixed; Overleaf bundle regenerated; zero open issues |
| 7.9.5 (compile fixes) | Overleaf first-compile produced 188 errors. Two root fixes: \\claimref/\\flagpi macros redefined with \\detokenize so underscores in artifact-IDs render literally; bare X_t in data.tex line 40 wrapped in \$X\_t\$. Pre-existing Hamilton snippet trimmed from 18 to 12 words to satisfy §7 ≤15-word ceiling. |
| 7.10 | Five cleanup-pass fixes: title and prose LP-IV → Local Projection (collapsed to OLS per Amendment 3, Z\_t = X\_t); §6.1 broken \\texttt{path} replaced with descriptive sentence; §5.3 pre-trend phrasing tightened; Tab 1 split short (h ∈ {0,1,3,5}, §4.2) vs full (8 horizons, App B §B.7); §6.2 23.6× duplicate cut. Bundle regenerated 124 KiB. |
| 7.11 | Project handoff infrastructure: PROJECT\_HANDOFF.md (repo root), papers/SERIES\_PLAN.md, three quick-start guides under docs/handoff/, consistency sweep of existing infra, handoff\_terminal\_report.md. No manuscript changes. |

Total commits across paper-drafting sessions: 35+ (see `git log`).
