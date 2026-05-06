# Paper 1 — Section Readiness Report
Generated: 2026-05-06 (Session 7.2)

Status legend: READY = can draft/finalize prose now | PARTIAL = some confirmed, some pending | BLOCKED = PI decision required before prose

---

## Section-by-Section Assessment

### §0 Abstract
**Status: PARTIAL (PI-write for interpretation sentence + JEL)**

| Claim | Status | Gap |
|-------|--------|-----|
| Headline Brent h=1 number | CONFIRMED | — |
| Six-outcome joint significance | CONFIRMED | — |
| Two-period IRF regularity | CONFIRMED | — |
| Economic interpretation sentence | FLAG-FOR-PI | PI to write 1-sentence "what this tells us" |
| JEL codes | PROPOSED (F14, Q43, C26, C53) | PI to confirm |

**Agent can write:** All numeric claims in the abstract are ready. The final sentence interpreting the result requires PI authorship.

---

### §1 Introduction
**Status: BLOCKED (PI-only section)**

All 8 `\flagpi{}` items are PI-required:
- Opening motivation paragraph
- Historical context (prior crises comparison)
- Literature review (Hamilton 1983, Kilian 2009, LP literature)
- Three contribution paragraphs (framing pillars)
- Policy significance / closing

**Agent contribution:** Four-pillar contribution framing drafted in dashboard claim F2 as a scaffold. PI writes the prose.

---

### §2 Data
**Status: PARTIAL (one confirmed item not yet inserted; two PI items pending)**

| Item | Status | Gap |
|------|--------|-----|
| Data sources table (Tab datasources) | READY | — |
| X_t construction description | READY | — |
| SAR data notes | READY | — |
| Financial data transformations | READY | — |
| Summary statistics table (Tab 4) | CONFIRMED data available | exp2_summary_stats.parquet ready to typeset into LaTeX |
| PortWatch citation | BLOCKED | needs docs/verification/portwatch_paper.md |
| STOXX 600 vendor confirmation | FLAG-FOR-PI | PI to confirm data vendor name |
| PortWatch port ID for Hormuz | FLAG-FOR-PI | PI to confirm PortWatch port ID |

**Next action:** Typeset Tab 4 from exp2_summary_stats.parquet into results/exploratory/tables/tab4_summary_stats.tex.

---

### §3 Identification
**Status: PARTIAL — mechanics ready; narrative blocked**

| Item | Status | Gap |
|------|--------|-----|
| LP-IV spec equation (I1) | CONFIRMED | — |
| Z_t = X_t collapse (I2) | CONFIRMED | — |
| Pre-trends clean window (I3) | CONFIRMED | All 6 outcomes n.s. in clean window ✓ |
| Fig 7 (pre-trends plot) | NEEDED | Script exists; figure artifact not yet generated |
| Tab 5 (first-stage / instrument strength) | NEEDED | I4 not yet run |
| Event dates sourcing | FLAG-FOR-PI | PI to verify against docs/verification/ |
| Exclusion restriction narrative | FLAG-FOR-PI | PI must write the economic argument |
| Lag-augmentation justification | FLAG-FOR-PI | PI to write technical discussion |

**Agent can write:** LP-IV mechanics, equation, lag-augmentation implementation note, pre-trends factual description (all outcomes n.s.). Cannot write: exclusion restriction credibility argument, event date provenance claims.

**Blocking items:**
- Fig 7 pre-trends plot (run `code/07_readiness/exp1b_pretrends_clean.py` → generate figure from exp1b parquet)
- Tab 5 first-stage (I4 not yet run — low priority since Z=X LP-OLS)

---

### §4 Results
**Status: READY (all confirmed numbers; one PI-only interpretation)**

| Item | Status | Gap |
|------|--------|-----|
| h=1 estimates, all 6 outcomes (R1–R6) | CONFIRMED + in LaTeX | — |
| Joint sign test (R7) | CONFIRMED + in LaTeX | — |
| Two-period IRF regularity | CONFIRMED + drafted in §7.2 | — |
| Horizon dynamics interpretation | FLAG-FOR-PI | PI writes causal explanation of h=10+ attenuation |
| Tab 1 (full LP coefficient matrix) | EXPLORATORY (exists) | — |

**Agent has written:** All numeric results, two-period regularity statement (without causal attribution), figure/table references. PI writes: interpretation of SPR mechanism, causal attribution of reversal.

---

### §5 Robustness
**Status: READY (all confirmed stubs filled in Session 7.2)**

| Item | Status | Gap |
|------|--------|-----|
| Cross-event consistency (RB1) | CONFIRMED + in LaTeX | — |
| Family A vs B comparison (RB2) | CONFIRMED + in LaTeX | — |
| HAC bandwidth sensitivity (RB3) | CONFIRMED + drafted Session 7.2 | — |
| Window sensitivity (RB4) | CONFIRMED + drafted Session 7.2 | — |
| Alternative X_t (RB5) | CONFIRMED + drafted Session 7.2 | — |
| Permutation test (RB6) | CONFIRMED + framed Session 7.2 | — |
| PAP-horizon comparison (RB7) | CONFIRMED + drafted Session 7.2 | — |
| Suez event dates | FLAG-FOR-PI | PI to confirm exact dates from event_dates.yaml |

**This section is substantially complete.** The Suez date flag is a one-line fill-in once PI confirms.

---

### §6 Conclusion
**Status: BLOCKED (PI-only section)**

All 7 `\flagpi{}` items are PI-required:
- Policy implication paragraph
- Literature contribution paragraph (what does this add to Kilian, Hamilton, etc.)
- Limitations and future work (single event, short window, Paper 2/3 roadmap)
- Closing sentence

**Agent contribution:** Factual summary of results is confirmed. Dashboard F2 pillar (c) and (d) describe the contribution framing the conclusion can draw on. PI writes the forward-looking and policy content.

---

### Appendix A — Data Appendix
**Status: PARTIAL (two PI confirmations pending; body is complete)**

| Item | Status | Gap |
|------|--------|-----|
| Data sources table | READY | STOXX 600 vendor = PI to confirm |
| X_t construction formula + baseline | READY | — |
| SAR data notes | READY | — |
| Financial transformations | READY | — |
| PortWatch port ID | FLAG-FOR-PI | PI to confirm PortWatch ID for Hormuz |

**Near-complete.** Two one-line fills from PI. No blocking for the body of the appendix.

---

### Appendix B — Robustness Appendix
**Status: PARTIAL — tables can be generated; Fig 7 still needed**

| Item | Status | Gap |
|------|--------|-----|
| Pre-trends figure (Fig 7) | NEEDED | Generate from exp1b_pretrends_clean_window.parquet |
| HAC bandwidth table (Tab 6) | DATA READY | Typeset from exp4_hac_bandwidth.parquet |
| Window sensitivity table | DATA READY | Typeset from exp3_window_sensitivity.parquet |
| Alternative X_t table | DATA READY | Typeset from exp5_alt_xt.parquet |

**Next action:** Generate Tab 6, window-sensitivity table, and alt-X_t table from Session 7.1 parquets. Generate Fig 7 from exp1b parquet.

---

## Summary

| Section | Status | CONFIRMED items | FLAG-FOR-PI items | Next action |
|---------|--------|-----------------|-------------------|-------------|
| Abstract | PARTIAL | 3 | 2 | PI writes interpretation + confirms JEL |
| Introduction | BLOCKED | 0 | 8 | PI writes (agent provides F2 scaffold) |
| Data | PARTIAL | 4 | 3 | Typeset Tab 4; PI confirms STOXX/PortWatch |
| Identification | PARTIAL | 3 | 4 | Generate Fig 7; PI writes narrative |
| Results | READY | 8 | 1 | PI writes h=10+ interpretation |
| Robustness | READY | 7 | 1 | PI confirms Suez event dates |
| Conclusion | BLOCKED | 0 | 7 | PI writes (agent provides result summary scaffold) |
| Appendix A | PARTIAL | 4 | 2 | PI confirms STOXX vendor + PortWatch ID |
| Appendix B | PARTIAL | 0 | 4 | Generate Tab 6 + Fig 7 from confirmed data |

**Drafting order recommendation:**
1. **Results** (ready now — all numbers confirmed, two-period regularity written)
2. **Robustness** (ready now — all stubs filled in Session 7.2)
3. **Appendix B** (tables ready to typeset; Fig 7 is one script run)
4. **Data** (after Tab 4 typeset + PI confirms STOXX/PortWatch)
5. **Identification** (after Fig 7 generated + PI writes exclusion restriction argument)
6. **Appendix A** (after PI confirmations)
7. **Abstract** (after PI writes interpretation sentence + confirms JEL)
8. **Introduction + Conclusion** (PI-only; agent provides scaffold only)

---

## Remaining Artifacts to Generate

| Artifact | Source data | Script needed |
|----------|-------------|---------------|
| `tab4_summary_stats.tex` | exp2_summary_stats.parquet | New script |
| `tab6_hac_bandwidth.tex` | exp4_hac_bandwidth.parquet | New script |
| `tab_window_sensitivity.tex` | exp3_window_sensitivity.parquet | New script |
| `tab_alt_xt.tex` | exp5_alt_xt.parquet | New script |
| `fig7_pretrends_clean.pdf` | exp1b_pretrends_clean_window.parquet | New figure script |

All source data confirmed and committed. Table generation is mechanical (1–2 hours).
Fig 7 is the only remaining figure needed for the paper.
