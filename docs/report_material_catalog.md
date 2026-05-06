# Report Material Catalog

Every figure and table produced for the Binding Bottlenecks working paper.
Generated in Session 5.5 (2026-05-06). All artifacts currently at status `exploratory`.

Schema: `id | path | status | description | catalog_claim_id | produced_by`

---

## Figures

| id | path | status | description | catalog_claim_id | produced_by |
|----|------|--------|-------------|-----------------|-------------|
| fig1_eight_chokepoint_placebo | results/exploratory/figures/fig1_eight_chokepoint_placebo.pdf | exploratory | Horizontal bar chart: 28 PortWatch chokepoints ranked by March 2026 mean transit-collapse intensity; Hormuz highlighted as top disruptor — placebo check | fig1_chokepoint_placebo | code/05_figures/fig01_eight_chokepoint_placebo.py |
| fig2_lp_iv_irfs_family_b | results/exploratory/figures/fig2_lp_iv_irfs_family_b.pdf | exploratory | 2×3 IRF grid for 6 outcomes across h=0–30; Family B spec; 90/95% CI bands; identifies Brent and OVX as significant at short horizons | fig2_lp_iv_irfs | code/05_figures/fig02_lp_iv_irfs.py |
| fig3_cross_event_brent_h1 | results/exploratory/figures/fig3_cross_event_brent_h1.pdf | exploratory | 4-event bar chart of Brent β̂_h=1: Hormuz 2026 (+2.067**), Suez 2021 (+0.805), BAM 2024 (+0.159), RU-UA 2022 (+0.264); all positive | fig3_cross_event_brent | code/05_figures/fig03_cross_event_brent.py |
| fig4_hormuz_event_timeline | results/exploratory/figures/fig4_hormuz_event_timeline.pdf | exploratory | Daily Brent price Feb–Apr 2026 with 7 annotated Hormuz crisis event markers from blueprint §4.1 | fig4_event_timeline | code/05_figures/fig04_event_timeline.py |
| fig5_ais_transit_collapse | results/exploratory/figures/fig5_ais_transit_collapse.pdf | exploratory | Daily PortWatch tanker transits Dec 2025–Apr 2026 with baseline (42.98/day Nov–Feb average) and event-date annotation showing transit collapse | fig5_ais_collapse | code/05_figures/fig05_ais_transit_collapse.py |
| fig6_trapped_vessel_index | results/exploratory/figures/fig6_trapped_vessel_index.pdf | exploratory | Dual-axis: daily X_t transit-collapse intensity (left) vs SAR-detected trapped vessel counts (right), Feb–Apr 2026; validates X_t as shock proxy | fig6_trapped_vessel | code/05_figures/fig06_trapped_vessel_index.py |

---

## Tables

| id | path | status | description | catalog_claim_id | produced_by |
|----|------|--------|-------------|-----------------|-------------|
| tab1_lp_iv_family_b_hormuz | results/exploratory/tables/tab1_lp_iv_family_b_hormuz.tex | exploratory | LaTeX table: Family B LP-IV β̂_h (HAC SE) for 6 outcomes × h=0,1,3,5,10,15,20,25; significance stars * p<0.10, ** p<0.05 | tab1_lp_iv_family_b | code/06_tables/tab01_lp_iv_family_b.py |
| tab2_cross_event_h1 | results/exploratory/tables/tab2_cross_event_h1.tex | exploratory | LaTeX table: LP-IV β̂_h=1 for 6 outcomes × 4 chokepoint events (Hormuz, Suez, BAM, RU-UA); sign-agreement count with dagger | tab2_cross_event | code/06_tables/tab02_cross_event.py |
| tab3_family_a_vs_b | results/exploratory/tables/tab3_family_a_vs_b.tex | exploratory | LaTeX table: Family A vs Family B β̂ (SE) for Brent/OVX at h=1,3; improvement factor = \|β̂_B\|/\|β̂_A\| | tab3_family_ab | code/06_tables/tab03_family_ab.py |

---

## Status progression

`exploratory` → `locked` → `promoted`

All figures and tables in this catalog are `exploratory`. Promotion to `results/frozen/` requires:
- Verifier-agent PASS (Check #9 lineage sidecar for figures/tables)
- Matching `paper_use_catalog.md` row with status `locked` or `promoted`
- Full lineage sidecar with `pap_version: pap-v1.0` (not `exploratory`)

---

## Cross-reference to paper_use_catalog.md

Every row above maps to a corresponding row in `docs/paper_use_catalog.md` under sections
"Report material — Figures (Session 5.5)" and "Report material — Tables (Session 5.5)".
The `catalog_claim_id` column here matches the `claim_id` column there.
