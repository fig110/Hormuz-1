# Paper 1 — Readiness Assessment (2026-05-06)

Status legend: ✓ complete | ⚠ partial/needs refinement | ✗ not done | [PI] needs PI input

---

## DATA

| Item | Status | Notes |
|------|--------|-------|
| PortWatch daily tanker transits (Hormuz) | ✓ | parent manifest `imf_portwatch_chokepoints_daily` |
| FRED Brent daily (dcoilbrenteu) | ✓ | parent manifest `fred_brent_dcoilbrenteu` |
| CBOE OVX daily | ✓ | parent manifest |
| CBOE VIX daily | ✓ | parent manifest |
| ICE MOVE index | ✓ | parent manifest |
| STOXX 600 daily close | ✓ | parent manifest |
| EUR/USD daily | ✓ | parent manifest |
| GFW SAR vessel detections | ✓ | `data/processed/trapped_vessel_index_daily.parquet` |
| Transit collapse intensity X_t | ✓ | `data/processed/transit_collapse_intensity_daily.parquet` |
| OOS event windows (Suez/BAM/RU-UA) | ✓ | parent manifest; event_dates.yaml |

---

## ESTIMATION

| Item | Status | Notes |
|------|--------|-------|
| LP-IV Family B (Hormuz, 6 outcomes × 11 horizons) | ✓ | `hormuz_results_family_b.parquet` |
| LP-IV Family A (full-panel robustness baseline) | ✓ | `hormuz_results_family_a.parquet` |
| OOS replication (Suez/BAM/RU-UA, Family B) | ✓ | `oos_replication_results_family_b.parquet` |
| Cross-event consistency table | ✓ | `cross_event_consistency_family_b.parquet` |
| Formal first-stage F-statistic | ✗ | LP-IV collapses to LP-OLS (Z=X); need instrument strength metric |
| Pre-trends / parallel trends test | ✗ | Needed for credibility |
| Bandwidth sensitivity (BW = h+1 vs 2(h+1)) | ✗ | Robustness check |
| Alternative X_t variants (n_total, n_cargo) | ⚠ | X_PortWatch_total exists in parquet; needs family_b run |
| Heteroskedasticity check (HC3 vs HAC) | ✗ | Minor but expected by referees |
| Sample sensitivity (pre-event window 30/60/90 days) | ✗ | Important for event-window spec credibility |

---

## FIGURES

| Figure | Status | Path |
|--------|--------|------|
| Fig 1: 18-chokepoint placebo | ✓ locked | `results/exploratory/figures/fig1_eight_chokepoint_placebo.pdf` |
| Fig 2: Family B LP-IV IRFs (2×3 grid) | ✓ locked | `results/exploratory/figures/fig2_lp_iv_irfs_family_b.pdf` |
| Fig 3: Cross-event Brent h=1 | ✓ locked | `results/exploratory/figures/fig3_cross_event_brent_h1.pdf` |
| Fig 4: Brent event timeline | ✓ locked | `results/exploratory/figures/fig4_hormuz_event_timeline.pdf` |
| Fig 5: AIS transit collapse | ✓ locked | `results/exploratory/figures/fig5_ais_transit_collapse.pdf` |
| Fig 6: Trapped vessel dual-axis | ✓ locked | `results/exploratory/figures/fig6_trapped_vessel_index.pdf` |
| Fig 7: Pre-trends plot | ✗ | Needed for identification credibility |
| Fig 8: Bandwidth sensitivity IRFs | ✗ | Robustness appendix |

---

## TABLES

| Table | Status | Path |
|-------|--------|------|
| Tab 1: Family B LP-IV (6 outcomes × 8 horizons) | ⚠ exploratory | `results/exploratory/tables/tab1_lp_iv_family_b_hormuz.tex` |
| Tab 2: Cross-event h=1 | ⚠ exploratory | `results/exploratory/tables/tab2_cross_event_h1.tex` |
| Tab 3: Family A vs B comparison | ⚠ exploratory | `results/exploratory/tables/tab3_family_a_vs_b.tex` |
| Tab 4: Summary statistics | ✗ | Standard requirement |
| Tab 5: First-stage / instrument validity | ✗ | Needed for LP-IV credibility |
| Tab 6: Bandwidth sensitivity | ✗ | Robustness appendix |

---

## WRITING

| Section | Status | Notes |
|---------|--------|-------|
| Abstract | ✗ | AI draft ready once results frozen |
| Introduction | ✗ | [FLAG-FOR-PI-REVIEW: contribution framing + lit positioning] |
| Data | ✗ | Agent can draft fully; all sources provenance-tracked |
| Identification | ✗ | Agent drafts LP-IV mechanics; [FLAG: exclusion restriction narrative] |
| Results | ✗ | Agent drafts from confirmed numbers |
| Robustness | ✗ | Agent drafts; robustness experiments needed first |
| Conclusion | ✗ | Agent draft; [FLAG: policy/welfare implications for PI] |
| Data appendix | ✗ | Agent can write fully |
| Replication appendix | ✗ | Agent can write fully |

---

## PRIORITY NEXT STEPS (before submission-ready draft)

1. **Pre-trends test** (Fig 7): run LP on pre-event window only (2025-12-04 – 2026-02-27); β̂ should be near zero for all outcomes.
2. **Summary statistics table** (Tab 4): pre-event vs event-window means/SDs for all outcomes + X_t variants.
3. **Window sensitivity**: Family B re-estimated at pre-event window lengths {30, 45, 60, 90, 120} days; Brent h=1 β̂ range.
4. **HAC bandwidth sensitivity**: Family B re-estimated at BW = {h+1, h+2, int(2√T)}; β̂ stable, SE shifts.
5. **Alternative X_t**: re-estimate Family B with X_PortWatch_total; sign/magnitude comparison.
6. **Permutation test**: generate ~400 placebo event dates (2024-03-20 – 2025-12-01) using real PortWatch data; build null distribution of Brent h=1 β̂; report percentile of real +2.067 and p-value.
7. **PAP-horizon comparison**: compare Family B results at PAP horizon set {0,1,2,5,10} vs Amendment 8 extended set {0,1,2,3,5,7,10,15,20,25,30}; shows why extension was justified.

After 1–7 complete: all confirmed-fact LaTeX sections can be finalized.

**[PI] items (not in scope for session 7.1):**
- Identification narrative and contribution framing
- Literature: LP methodology, chokepoint economics papers
- Event date source verification (docs/verification/ files)
