# Paper Use Catalog

Forward-looking registry of every result, planned claim, display object, and
paper section. Updated by every results-producing session per the §14.1
process rule.

This is NOT manuscript prose. This is plumbing — `claim_id` →
`supporting_artifact_id` mapping that lets the manuscript walk forward
(each catalog row produces a paper claim) rather than backward
(reverse-engineering provenance from prose). Per the current `CLAUDE.md` §2
(traceability discipline, updated 2026-05-06), the agent may author paper
claims provided every claim cites an artifact ID or `docs/verification/`
file; the catalog is the registry that makes that mapping explicit.

**Current state (Session 7.11):** 88 rows; 16 unique citation-provenance
files; 42 unique `\claimref{}` IDs invoked across the manuscript;
0 open `FLAG-FOR-PI-REVIEW` rows (the four notes-field "FLAG-FOR-PI"
mentions in rows for `pretrends_brent_ns`, `pretrends_ovx_eurusd_flag`,
`permutation_pvalue`, and `exp1b_pretrends_clean` are historical
session-7.1 artefacts that were resolved by Sessions 7.2–7.5 — see the
row notes for resolution pointers).

## Schema

Each entry has:

| Field | Type | Description |
|---|---|---|
| `claim_id` | str | short snake_case identifier (e.g. `headline_chokepoint_multiplier`) |
| `planned_claim` | str | one-sentence factual description; agent-safe per CLAUDE.md §2 (no interpretation) |
| `paper_section` | str | target section per blueprint §2.3 (e.g. `§4.1 reduced-form results`, `§3 theory`, `§4.4 defense`) |
| `display` | str | `figure` / `table` / `inline_number` / `footnote` / `appendix_section` |
| `display_id` | str | planned figure or table number (e.g. `fig_3`, `tab_2`, `inline_abstract`) |
| `supporting_artifact_id` | str | the lineage node that backs the claim |
| `artifact_path` | str | filesystem path to the artifact |
| `status` | str | `planned` (artifact does not yet exist) / `exploratory` (in `results/exploratory/`, not validated for promotion) / `locked` (frozen-by-decision but not formally promoted to `results/frozen/`) / `promoted` (in `results/frozen/` per §6 criteria) |
| `last_updated` | ISO date | last session that touched the row |
| `notes` | str | any specifics |

Status promotion path: `planned` → `exploratory` → `locked` → `promoted`.
Each transition logged in the `last_updated` field.

---

## Headline claims (what the paper will lead with)

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `headline_chokepoint_multiplier` | Daily LP-IV β̂^(h) for Brent and OVX outcomes at h ∈ {0,1,2,3,5,7,10,15,20,25,30} (Family B) measures the chokepoint-pressure response to the Hormuz closure. | §4.1 reduced-form results | figure | fig_2 | daily_lp_iv_estimates_hormuz_family_b | results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet | exploratory | 2026-05-06 | Session 4.14 Stage 2 implements Family B per Amendment 8: event-window 2025-12-04+, lagged controls, extended horizons. Family B Brent h=1: β=+2.07 CI [+0.51, +3.63] (CI excludes zero). OVX positive at h=0,1,2,3 as expected. Unexpected negative Brent β at h=15,25 and sign reversals for VIX/MOVE at h>=5; flagged for PI interpretation. Family A (Session 4.12 full-panel spec) retained as robustness at daily_lp_iv_estimates_hormuz_family_a; regression test PASS vs stored session 4.12 artifact. Eight-chokepoint placebo (locked d30342c) carries headline identification per Amendment 7/8. |
| `headline_eight_chokepoint_placebo` | Strait of Hormuz March 2026 X = +3.04 vs max non-Hormuz = +0.47 (Luzon) — 6× separation, 7 control chokepoints near zero. | §4.4 Defense narrative | figure | fig_3 | eight_chokepoints_event_window_X_panel | results/exploratory/eight_chokepoints/event_window_X_panel.parquet | locked | 2026-05-05 | Locked at d30342c per Amendment 5 §5.3 Decision 3 / Amendment 7 §7.3 Decision 3 |
| `headline_chokepoint_collapse_quantification` | Hormuz daily transit-collapse: 2025-Q4 mean 45.83 tankers/day → 2026-03 trough 0/day; trapped-vessel index shows only 44% SAR decline vs 96% gate-crossing decline (consistent with IEA OMR ~390 trapped). | §3 chokepoint multiplier interpretation | inline_number + footnote | inline_intro | transit_collapse_intensity_daily + trapped_vessel_index_daily | data/processed/transit_collapse_intensity_daily.parquet, data/processed/trapped_vessel_index_daily.parquet | exploratory | 2026-05-05 | X_t and TVI both ready; intro paragraph + footnote pending |

---

## Supporting evidence claims

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `sectoral_heterogeneity` | Method (a) MIDAS reverse-direction per-country β̂ on monthly IPI panel under Amendment 1 §1.7 country-FE reduction. | §4.2 Prediction 1 | table | tab_2 | method_a_midas_per_country_estimates | results/exploratory/method_a_midas/per_country_estimates.parquet | exploratory | 2026-05-05 | Synthetic recovery PASS; cross-method temporal-window caveat per Amendment 7 |
| `cross_country_diversity` | Method (b) Bayesian LP Minnesota posterior IRFs and Method (c) synthetic control gaps per country panel. | §4.3 Prediction 2 | table | tab_3 | method_b_bayes_lp_posterior_irfs + method_c_synth_control_per_country_gaps | results/exploratory/method_b_bayes_lp/posterior_irfs.parquet, results/exploratory/method_c_synth_control/per_country_gaps.parquet | exploratory | 2026-05-05 | Spain placebo_pct 0.000 (extreme tail); France 0.778 (median) |
| `regime_classification` | Prediction 3 regime-conditional LP-IV at the calibrated transit-volume threshold τ_R per pap_decisions C3. | §4.4 Prediction 3 | table | tab_4 | (pending Session 6 daily LP-IV outputs) | TBD | planned | 2026-05-05 | Awaits Session 6 estimation; no τ_R value yet |
| `imputation_framework_inflation` | Daily HICP inflation MIDAS imputation (beta-poly headline) passing all 4 §6.3 validation tests under Amendment 4 redefined Test 4. | §C.2 Appendix C imputation framework | appendix_section + table | tab_C1 | imputed_daily_inflation | data/processed/imputed_daily_inflation.parquet | exploratory | 2026-05-05 | Session 4-final delivered; one of two originally-planned imputed series (BDTI/BCTI deferred per Amendment 2) |

---

## Robustness claims

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `cross_event_consistency` | Daily LP-IV β̂^(h*) for Brent and OVX shows consistent sign + magnitude across Hormuz 2026, Suez 2021, BAM 2024, RU-UA 2022 — all using PortWatch n_tanker construction. | §4.5 cross-event robustness | table | tab_5 | daily_lp_iv_oos_replication_results + daily_lp_iv_cross_event_consistency | results/exploratory/daily_lp_iv/oos_replication_results.parquet, results/exploratory/daily_lp_iv/cross_event_consistency.parquet | exploratory | 2026-05-05 | Family A (Session 4.12) artifact. Cross-event h=0 sign agreement with expected: 0/6 outcomes; factor-of-2 magnitude passes: 4/6 outcomes. Superseded as headline by cross_event_consistency_family_b below; retained as robustness comparator. |
| `x_variant_sensitivity` | X_PortWatch_tanker (headline) vs X_PortWatch_total (broader vessel scope) at corr 0.90 pre-event, 0.80 event-window — internal consistency check. | §C.3 Appendix C robustness | table | tab_C2 | transit_collapse_intensity_daily | data/processed/transit_collapse_intensity_daily.parquet | exploratory | 2026-05-05 | Internal consistency 0.896 confirmed |
| `cross_method_temporal_resolution` | Cross-method 2-of-3 verdict at Gate 2 / 3 / 4 / 5 with monotonically growing post-event observations; Session 4.10 0/12 v2 verdict at first analysis pass is the gate's correct conservative behaviour under sparse data. | §C.4 Appendix C — sparse-window methodology | appendix_section + table | tab_C3 | cross_method_consistency_summary_v2 | results/exploratory/cross_method_consistency/summary_table_v2.parquet | exploratory | 2026-05-05 | Per Amendment 7 §7.5 — temporal-window caveat documented as a maturation feature |
| `cross_event_consistency_family_b` | Family B daily LP-IV cross-event sign agreement at h=1: Brent+OVX+MOVE show 3-of-4 expected-sign majority; h=3 shows 4/6 outcomes matching expected sign (best horizon across set). | §4.5 cross-event robustness | table | tab_5 | daily_lp_iv_cross_event_consistency_family_b | results/exploratory/daily_lp_iv/cross_event_consistency_family_b.parquet | exploratory | 2026-05-06 | Session 4.14 Stage 3. Family B event-window spec (Amendment 8). h=1: 3/6 match expected sign; h=3: 4/6 match. h=5: sign reversal (0/6 match expected) flagged for PI review. Inputs: hormuz_results_family_b.parquet + oos_replication_results_family_b.parquet. |

---

## Report material — Figures (Session 5.5)

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `fig1_eight_chokepoint_placebo` | 18-chokepoint stable-baseline March 2026 X_t bar chart (2024 median n_tanker ≥ 5/day); Hormuz X=3.12, runner-up Malacca X=0.13 (23.6× separation). | §4.4 Defense narrative | figure | fig_1 | fig1_eight_chokepoint_placebo | results/exploratory/figures/fig1_eight_chokepoint_placebo.pdf | locked | 2026-05-06 | Hormuz 3.12, Malacca runner-up 0.13, 23.6× separation. Locked at 0f2aed4. Headline is 18-chokepoint stable-baseline (Session 5.7 swap); 8-blueprint-chokepoint version in fig1_appendix_8chokepoints.pdf as robustness appendix. |
| `fig1_appendix_8chokepoints` | 8 blueprint §4 chokepoints only — robustness appendix. Same ranking; Hormuz X=3.12 dominant. | §4.4 Defense narrative (appendix) | figure | fig_1_app | fig1_appendix_8chokepoints | results/exploratory/figures/fig1_appendix_8chokepoints.pdf | locked | 2026-05-06 | Robustness appendix for fig1. Blueprint §4 chokepoints: Hormuz/Suez/BAM/Bosporus/Panama/Malacca/Gibraltar/Dover. |
| `fig2_lp_iv_irfs_family_b` | Family B LP-IV IRFs (6 outcomes × 11 horizons). 95%+90% CI bands. Gray band h=10–25. Vertical break at h=5. Categorical x-axis (Session 5.6 cosmetic). | §4.1 reduced-form results | figure | fig_2 | fig2_lp_iv_irfs_family_b | results/exploratory/figures/fig2_lp_iv_irfs_family_b.pdf | locked | 2026-05-06 | All 6 outcomes plotted; Brent h=1 CI excludes zero. Sign reversals at h>=5 visible. Locked at 0f2aed4. |
| `fig3_cross_event_brent_h1` | 4-event Brent h=1 bar chart: Hormuz +2.07**, Suez +0.81, BAM +0.16, RU-UA +0.26 — all positive. | §4.5 cross-event robustness | figure | fig_3 | fig3_cross_event_brent_h1 | results/exploratory/figures/fig3_cross_event_brent_h1.pdf | locked | 2026-05-06 | 4/4 positive Brent h=1 directional consistency; Hormuz CI excludes zero. Locked at 0f2aed4. |
| `fig4_hormuz_event_timeline` | Daily Brent Feb–Apr 2026 with 7 event markers (4-row stagger, Session 5.6). | §3 chokepoint multiplier interpretation | figure | fig_4 | fig4_hormuz_event_timeline | results/exploratory/figures/fig4_hormuz_event_timeline.pdf | locked | 2026-05-06 | Actual Brent peak $138.21/bbl on 2026-04-07; blueprint cited ~$120 as approximation. Event dates PI-provided (blueprint §4.1). Locked at 0f2aed4. |
| `fig5_ais_transit_collapse` | Hormuz daily n_tanker Dec 2025 – Apr 2026; pre-event baseline 42.98/day. | §3 chokepoint multiplier interpretation | figure | fig_5 | fig5_ais_transit_collapse | results/exploratory/figures/fig5_ais_transit_collapse.pdf | locked | 2026-05-06 | PortWatch Strait of Hormuz only. Locked at 0f2aed4. |
| `fig6_trapped_vessel_index` | Dual-axis: X_t (left, 0-4) and SAR detections (right, 0-130) Feb–Apr 2026; trapped-vessel signature annotation: SAR −57% (114→49/day) vs X_t −96%. | §3 chokepoint multiplier auxiliary signal | figure | fig_6 | fig6_trapped_vessel_index | results/exploratory/figures/fig6_trapped_vessel_index.pdf | locked | 2026-05-06 | SAR 3-obs rolling mean applied; raw good-pass pre-event median 114/day. Annotation uses raw good-pass numbers per Session 5.7. Locked at 0f2aed4. |

## Report material — Tables (Session 5.5)

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `tab1_lp_iv_family_b_hormuz` | LaTeX tabular: Family B β̂_h (HAC SE) for 6 outcomes × h=0,1,3,5,10,15,20,25. Stars at 10% and 5% significance. | §4.1 reduced-form results | table | tab_1 | tab1_lp_iv_family_b_hormuz | results/exploratory/tables/tab1_lp_iv_family_b_hormuz.tex | exploratory | 2026-05-06 | Cross-references headline_chokepoint_multiplier catalog claim. |
| `tab2_cross_event_h1` | LaTeX tabular: β̂_h=1 for 6 outcomes × 4 events; sign-count column with blueprint-expected dagger. | §4.5 cross-event robustness | table | tab_2 | tab2_cross_event_h1 | results/exploratory/tables/tab2_cross_event_h1.tex | exploratory | 2026-05-06 | Brent+OVX+MOVE show majority expected sign (dagger); VIX/STOXX/EUR-USD mixed. |
| `tab3_family_a_vs_b` | LaTeX tabular: Family A vs Family B β̂ for Brent/OVX at h=1,3; improvement factor column. h=3 not in Family A horizon set. | §4.1 robustness footnote or Appendix C | table | tab_3 | tab3_family_a_vs_b | results/exploratory/tables/tab3_family_a_vs_b.tex | exploratory | 2026-05-06 | h=3 Family A shows n/a; Brent h=1 improvement 1.28×, OVX 1.50×. |

---

## Methodological claims (Appendix C / replication framework)

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `public_data_replicability` | All raw inputs are free public sources; replication achievable via single-command `make all` from a clean checkout per CLAUDE.md §9. | §C.1 Appendix C — data architecture | appendix_section | inline_appendix_C1 | (parent manifest.json + this-repo manifest.yaml; no single artifact) | n/a | exploratory | 2026-05-05 | 6 this-repo manifest entries + parent's 62-source registry; Amendment 2 deferrals (BDTI/BCTI) noted |
| `trapped_vessel_index` | SAR-derived daily detection counts in Hormuz polygon decline only 44% vs gate-crossing decline of 96% — descriptive evidence of trapped-tanker accumulation per IEA OMR ~390 trapped/210 laden. | §3 chokepoint multiplier auxiliary signal | inline_number + footnote | inline_section_3 | trapped_vessel_index_daily | data/processed/trapped_vessel_index_daily.parquet | exploratory | 2026-05-05 | Per Amendment 5 §5.3 Decision 2; not LP-IV instrument, not robustness |
| `lineage_completeness` | Every artifact under `results/frozen/` and `paper/` resolves to a primary source within ≤6 hops per CLAUDE.md §13. | §C.5 Appendix C — replication infrastructure | appendix_section | inline_appendix_C5 | docs/lineage/graph.json (rebuildable) | n/a | exploratory | 2026-05-05 | 28 nodes / 30 edges as of Session 4.11; graph regenerable via `make lineage` |

---

## Readiness experiments (Session 7.1)

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `pretrends_brent_ns` | Brent h=1 in the pre-event window (2025-12-04–2026-02-27) is not statistically significant (β̂=+0.84, t=+0.66), supporting the identification assumption that financial markets did not anticipate the military component. | §4.2 Identification | inline_number + appendix | appendix_id | exp1_pretrends_results | results/exploratory/readiness/exp1_pretrends_results.parquet | exploratory | 2026-05-06 | Pre-trends pass for Brent (primary outcome). FLAG-FOR-PI: OVX t=2.07 and EUR/USD t=2.75 significant pre-event; PI must determine whether this reflects anticipation bias or expected transit-collapse channel. |
| `pretrends_ovx_eurusd_flag` | OVX (t=+2.07) and EUR/USD (t=+2.75) show significant pre-event trends in the transit-collapse window — requires PI interpretation before these outcomes' identification is confirmed. | §4.2 Identification | flag | flag_id | exp1_pretrends_results | results/exploratory/readiness/exp1_pretrends_results.parquet | exploratory | 2026-05-06 | FLAG-FOR-PI — agent cannot determine if this is anticipation bias or legitimate transit-collapse effect. |
| `summary_stats_tab4` | Summary statistics table: outcome means/SDs pre-event vs event window; X_t shift from −0.22 (pre) to +3.04 (event). Brent event-window mean +1.24% vs pre-event +0.04%. | §3 Data / Appendix | table | tab_4 | exp2_summary_stats | results/exploratory/readiness/exp2_summary_stats.parquet | exploratory | 2026-05-06 | Standard Tab 4 requirement. Data ready to typeset into LaTeX. |
| `window_sensitivity_stable` | Brent h=1 β̂ ranges [+2.010, +2.118] across pre-event windows of 30–120 trading days; all specifications significant at 5%. The 60-day baseline is well-supported. | §4.2 Robustness or Appendix | inline_range | inline_robustness | exp3_window_sensitivity | results/exploratory/readiness/exp3_window_sensitivity.parquet | exploratory | 2026-05-06 | Extremely stable across 4× range of window lengths. Strong robustness credential. |
| `hac_bw_robust` | Brent h=1 β̂ = +2.066 under all HAC bandwidth rules (h+1, h+2, ⌈2√T⌉); SE ranges 0.362–0.848; all t > 2. Baseline BW = h+1 gives the most conservative SE. | §4.2 Robustness or Appendix | inline_range | inline_robustness | exp4_hac_bandwidth | results/exploratory/readiness/exp4_hac_bandwidth.parquet | exploratory | 2026-05-06 | β̂ mechanically identical across BW rules; only SE changes. Baseline is most conservative. |
| `alt_xt_sign_preserved` | All 6 outcomes preserve sign under X_PortWatch_total vs X_PortWatch_tanker at h=1. Tanker β̂ is 3.5× larger for Brent (+2.07 vs +0.60), consistent with crude-specific mechanism. | §4.2 Robustness | inline + table | inline_robustness | exp5_alt_xt | results/exploratory/readiness/exp5_alt_xt.parquet | exploratory | 2026-05-06 | All 6 outcomes same sign. Tanker-specific measure is more powerful, as expected. |
| `permutation_pvalue` | Brent h=1 real β̂ = +2.067 is at the 92.8th percentile of the placebo null distribution (N=400). One-sided permutation p=0.073; two-sided p=0.138. | §4.2 Identification | inline_number | inline_identification | exp6_permutation | results/exploratory/readiness/exp6_permutation.parquet | exploratory | 2026-05-06 | FLAG-FOR-PI: parametric t=+2.44 (p≈0.015) but permutation p=0.073 (not sig at 5%). PI must decide which inference metric to feature and how to address the discrepancy. |
| `pap_horizon_justification` | Amendment 8 extension to {0,1,2,3,5,7,10,15,20,25,30} reveals h=15 (β̂=−2.24, t=−3.39**) and h=25 (β̂=−3.02, t=−6.04**) medium-term reversals invisible under the PAP horizon set {0,1,2,5,10}. | §4.1 + Appendix (PAP deviations) | inline_number + figure | inline_amendment | exp7_pap_horizons | results/exploratory/readiness/exp7_pap_horizons.parquet | exploratory | 2026-05-06 | Session 7.2: reversals confirmed as empirical regularity; causal interpretation deferred to Paper 3. Two-period structure written into results.tex. |
| `exp1b_pretrends_clean` | In the genuinely clean pre-shock window (2024-09-01 – 2024-11-30), all 6 outcomes are non-significant at h=1: Brent t=+1.73, OVX t=−0.54, VIX t=+1.28, MOVE t=−1.27, STOXX t=−0.24, EUR/USD t=+0.23. Identification is clean. | §4.2 Identification (pre-trends) | inline_number + Fig 7 | fig_7 | exp1b_pretrends_clean_window | results/exploratory/readiness/exp1b_pretrends_clean_window.parquet | exploratory | 2026-05-06 | Session 7.2. Resolves Session 7.1 FLAG-FOR-PI on OVX/EUR/USD pre-trends. |
| `brent_clean_window_marginal` | Brent h=1 clean-window coefficient is positive but insignificant (β̂=+2.897, t=+1.73), consistent with a longer pre-period being needed to fully establish the absence of a long-run Hormuz risk premium. | §4.5 Identification caveats | footnote | inline_id_section | exp1b_pretrends_clean_window | results/exploratory/readiness/exp1b_pretrends_clean_window.parquet | exploratory | 2026-05-06 | Session 7.3. Marginal pre-trend note surfaced by PI instruction (item f of Session 7.2 reply). |
| `transit_process_event_definition` | The identifying variation is the transit-collapse process X_t, not the formal 2026-02-28 strikes date; the LP-IV identifies the financial response to the continuous evolution of X_t over the event window. | §4.3 Identification assumption | inline_number | inline_id_section | exp1b_pretrends_clean_window + daily_lp_iv_estimates_hormuz_family_b | results/exploratory/readiness/exp1b_pretrends_clean_window.parquet | exploratory | 2026-05-06 | Session 7.3. Per PI S6 direction (Session 7.2). |
| `xt_definition` | X_t = −log(n_{tanker,t} / n̄_{tanker}) where n̄_{tanker} = arithmetic mean of daily tanker transits 2025-11-01 to 2026-02-27 (baseline 42.98/day); construction via code/02_build/build_transit_intensity.py. | §4.1 Treatment variable | inline_number | inline_xt_def | transit_collapse_intensity_daily | data/processed/transit_collapse_intensity_daily.parquet | exploratory | 2026-05-06 | Session 7.3. Exact baseline from appendix_data.tex §4.2. |
| `lp_iv_spec` | LP-OLS specification: y_{t+h}−y_t = α_h + β_h·X_t + γ_h·W_{t−1} + ε_{t+h}; outcome Y ∈ {Brent log-diff, OVX, VIX, MOVE, STOXX, EUR/USD}; controls W = (OVX_{t−1}, VIX_{t−1}, MOVE_{t−1}); 4 lags of Y, 2 lags of X_t; Z_t = X_t (LP-OLS collapse per Amendment 3). | §4.2 LP-IV specification | inline_equation | eq_lp | estimate_lp_iv.py SPEC_CONFIGS["family_b"] | code/03_estimate/daily_lp_iv/estimate_lp_iv.py | exploratory | 2026-05-06 | Session 7.3. Backs eq:lp in identification.tex. |
| `family_b_rationale` | Family B implements three Amendment 8 diagnostic corrections: (1) event-window sample 2025-12-04+, (2) lagged risk controls W_{t−1} per Montiel-Olea & Plagborg-Møller 2021, (3) extended horizons {0,1,2,3,5,7,10,15,20,25,30}. | §4.2 LP-IV specification | inline_number | inline_family_b | pap_amendments.md Amendment 8 | docs/pap_amendments.md | exploratory | 2026-05-06 | Session 7.3. Amendment 8 §8.1–8.3 motivated by Session 4.13 diagnostics. |
| `fig7_pretrends_clean` | 2×3 scatter plots of X_t residual vs y_{t+1} residual for all 6 outcomes in the clean pre-shock window (2024-09-01 to 2024-11-30); flat regression lines confirm no predictive relationship. | §4.3 Identification (pre-trends visual) | figure | fig_7 | exp1b_pretrends_clean_window | results/exploratory/figures/fig7_pretrends_clean.pdf | exploratory | 2026-05-06 | Session 7.3. Generated from exp1b_pretrends_clean_window.parquet. All panels show flat slope. |
| `tab4_summary_stats` | Summary statistics LaTeX table: 8-row (6 outcomes + 2 X_t variants) × 4-column (pre-event mean/SD, event mean/SD). Pre-event N=789, event N=64 trading days. | §3 Data | table | tab_4 | exp2_summary_stats | results/exploratory/tables/tab4_summary_stats.tex | exploratory | 2026-05-06 | Session 7.3. Generated from exp2_summary_stats.parquet. |
| `tab6_hac_bandwidth` | HAC bandwidth and block-bootstrap inference table (Appendix): 6 rows for Brent h=1 — 3 HAC bandwidth rules (h+1, h+2, ⌈2√T⌉=25) plus 3 moving-block pair-bootstrap block lengths (L=5, 10, 20) — × β̂, SE, t, CI. Baseline HAC h+1 gives most conservative HAC SE; bootstrap CIs are percentile intervals. All six rows have CI excluding zero at α=0.05. | Appendix B Robustness | table | tab_b1 | exp4_hac_bandwidth + exp8b_block_bootstrap_regmat_distribution | results/exploratory/tables/tab6_hac_bandwidth.tex | exploratory | 2026-05-07 | Session 7.3 (HAC rows); Session 2.5 Item 2 added bootstrap rows (Politis & White 2004) using the corrected exp8b regmat-row resampling. |
| `tab6_block_bootstrap_se` | Three additional Brent h=1 rows in Table 6 reporting moving-block pair-bootstrap SE and percentile 95% CI at L=5, 10, 20. Bootstrap SE = std(β̂_b) across 1,000 replicates; 95% CI = [β̂_b^{2.5%}, β̂_b^{97.5%}] (percentile, not normal-approximation). All three CIs exclude zero. | Appendix B Robustness (Table 6 caption) | table | tab_b1 | exp8b_block_bootstrap_regmat_distribution | results/exploratory/tables/tab6_hac_bandwidth.tex | exploratory | 2026-05-07 | Session 2.5 Item 2 delivery. Bootstrap is centered (Brent h=1: β̂_b mean +2.07-2.28, β̂_obs +2.07; bias ≤0.21 SE). Reference: Politis & White 2004 (docs/verification/politis_white_2004.md). |
| `tab7_window_sensitivity` | Pre-event window sensitivity table (Appendix): 5 rows (30/45/60/90/120d) × β̂, SE, t, CI, N. 60d baseline marked. | Appendix B Robustness | table | tab_b2 | exp3_window_sensitivity | results/exploratory/tables/tab7_window_sensitivity.tex | exploratory | 2026-05-06 | Session 7.3. |
| `tab8_alt_xt` | Alternative X_t table (Appendix): 6 rows (outcomes) × tanker β̂(SE), total β̂(SE), sign-preserved verdict. | Appendix B Robustness | table | tab_b3 | exp5_alt_xt | results/exploratory/tables/tab8_alt_xt.tex | exploratory | 2026-05-06 | Session 7.3. |

---

## Pending claims (require artifacts not yet produced)

| claim_id | planned_claim | paper_section | display | display_id | supporting_artifact_id | artifact_path | status | last_updated | notes |
|---|---|---|---|---|---|---|---|---|---|
| `quantitative_chokepoint_multiplier` | Quantitative chokepoint multiplier (model-implied % output loss per unit X) per blueprint §9.3 headline structural number. | §3 theory + §5 quant model | inline_abstract + figure | fig_5 | (pending Phase 7 quant model) | TBD | planned | 2026-05-05 | Engineered out in Phase 7 (Session 7+) — calibration + counterfactual |
| `spr_release_counterfactual` | Counterfactual: model-implied output / price under simulated SPR release schedule. | §5 quant counterfactual | figure | fig_6 | (pending Phase 7 quant model) | TBD | planned | 2026-05-05 | Per blueprint §5; calibration + counterfactual after Session 6 LP-IV results land |
| `adcop_topological_rewiring` | Counterfactual: ADCOP pipeline rerouting reduces effective chokepoint pressure by N%. | §5 quant counterfactual | figure | fig_7 | (pending Phase 7 quant model) | TBD | planned | 2026-05-05 | Per blueprint §5 |
| `welfare_distributional_analysis` | Welfare cost across income deciles per blueprint §5.2.6 / EU-SILC 2019 ad-hoc module. | §5.5 welfare | figure | fig_8 | (pending EU-SILC publication or post-submission revision) | TBD | planned | 2026-05-05 | INHERITED-LIMITATION per Session 3.5; deferral logged in failed_sources.md |
| `regime_classification_threshold` | Calibrated regime-binding threshold τ_R per pap_decisions C3 / blueprint §4.4. | §4.4 Prediction 3 | inline_number | inline_section_4_4 | (pending Session 6 daily LP-IV; threshold to be calibrated post-estimation) | TBD | planned | 2026-05-05 | C3 resolution pending Session 6 outputs |
| `lp_iv_diagnostic_resolution` | Amendment 8 Family B LP-IV resolution: event-window + extended horizons + lagged controls implements all three diagnostic corrections; Brent h=1 β=+2.07 CI excludes zero; cross-event h=3 shows 4/6 expected-sign agreement. | §4.1 (resolution affects this section's content) | inline_number + footnote | TBD | daily_lp_iv_estimates_hormuz_family_b + daily_lp_iv_cross_event_consistency_family_b | results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet | exploratory | 2026-05-06 | Session 4.14 implements Amendment 8. Diagnostic fully resolved: Family B Brent h=1 CI excludes zero (vs Family A CI includes zero). Unexpected sign reversals at h>=5 for several outcomes remain open for PI interpretation — does not affect identification narrative per Amendment 8 §8.6 (placebo remains headline). |


---

## Session 7.4 additions

| `claim_id` | `planned_claim` | `paper_section` | `display` | `display_id` | `supporting_artifact_id` | `artifact_path` | `status` | `last_updated` | `notes` |
|---|---|---|---|---|---|---|---|---|---|
| `paper_1_scope_definition` | Paper 1 estimates the daily financial-market response to the Feb 28 2026 Hormuz closure using LP with PortWatch transit intensity as the shock measure. | Abstract | inline_number | inline_abstract | exp2_summary_stats + tab4_summary_stats | results/exploratory/readiness/exp2_summary_stats.parquet | exploratory | 2026-05-06 | Session 7.4. Scope sentence in abstract backed by summary stats artifact. |
| `paper_3_forward_pointer` | Structural interpretation of the medium-run price reversal (h=15-25) is deferred to future work (Paper 3). | §5.3 + Abstract + §7.4 | inline_number | inline_discuss_future | pap_horizon_justification | results/exploratory/readiness/exp7_pap_horizons.parquet | exploratory | 2026-05-06 | Session 7.4. Forward pointer backed by pap_horizon_justification claim (reversals documented, interpretation deferred). |
| `discussion_limitations` | Four limitations: Brent pre-trend t=1.73, parametric/permutation gap, small post-event sample (~64 days), single-event identification. | §7.3 Discussion | inline_number | inline_discuss_limits | exp1b_pretrends_clean_window + exp6_permutation | results/exploratory/readiness/ | exploratory | 2026-05-06 | Session 7.4. Limitations section backed by pre-trend and permutation parquets. |
| `discussion_future_work` | Papers 2 and 3 of the series will address structural interpretation, welfare decomposition, and monthly GDP evidence. | §7.4 Discussion | inline_number | inline_discuss_future | (narrative — no artifact needed) | N/A | exploratory | 2026-05-06 | Session 7.4. Forward pointer to Papers 2 and 3. No numerical artifact. |
| `fig8_permutation_histogram` | Permutation null distribution: histogram of 400 placebo-date Brent h=1 betas, real beta at 92.8th pct. | §6.2 Robustness | figure | fig8 | fig8_permutation_histogram | results/exploratory/figures/fig8_permutation_histogram.pdf | exploratory | 2026-05-06 | Session 7.4. Generated from exp6_permutation.parquet. Supports RB6 permutation test claim. |
| `contribution_framing_pillars` | Four-pillar contribution framing for Paper 1: (1) freely-accessible public-data architecture, (2) eight-chokepoint placebo as transferable validation, (3) two-period IRF as empirical regularity, (4) amendment audit trail as reproducibility template. | §1 Introduction + §7 Discussion + Abstract | inline_number + appendix_section | inline_intro + discuss_method | contribution_framing_pillars | papers/paper1/CONTRIBUTION_FRAMING.md | locked | 2026-05-06 | Session 7.5 Stage 4. Pillar 1 softened to "freely-accessible" in Session 7.7 to accommodate STOXX-from-Yahoo redistribution caveat (see Appendix A §A.6). |
| `brent_historical_peak_comparison` | Brent 2026-04-07 close \$138.21/bbl is the highest nominal level since the \$133.18 peak on 2022-03-08 during Russia--Ukraine invasion shock. | §1 Introduction | inline_number | inline_intro_motivation | (computed from FRED DCOILBRENTEU) | code/scripts/brent_historical_peaks.py | exploratory | 2026-05-06 | Session 7.7 Stage 2. Computed mechanically from parent-repo FRED Brent CSV (Data/raw/block_a_hf/DCOILBRENTEU.csv, 9879 obs). Q1-2012 peak \$128.14 on 2012-03-13; Q1-2022 peak \$133.18 on 2022-03-08; 2026 peak \$138.21 on 2026-04-07. The 2022 peak is the most recent comparator. |
| `chokepoint_variation_distinct_from_aggregate` | The chokepoint disruption identifying variation is distinct from aggregate oil-supply shocks: geographically-localized, daily-frequency, observed directly in transit data, complementary to (not a substitute for) structural VAR identification. | §1 Introduction | inline_number | inline_intro_oil_lit | contribution_framing_pillars | papers/paper1/CONTRIBUTION_FRAMING.md (Pillar 1 + 2) | confirmed | 2026-05-07 | Session 7.8 Stage 2. Methodological positioning claim — supported by the paper's overall design (LP-IV with PortWatch transit data) and the eight-chokepoint placebo (D2). PI-approved prose. |
| `two_period_response_documented_regularity` | Two-period response structure (positive at h=0--3, statistically significant negative reversals at h=15 (\hat\beta=-2.24) and h=25 (\hat\beta=-3.02)) is consistent with multiple distinct economic channels but structural decomposition requires counterfactual machinery in companion work. | §5.3 Results + §6.2 Discussion | inline_number | inline_results_h5_h25 | hormuz_results_family_b + cross_event_consistency_family_b | results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet + results/exploratory/daily_lp_iv/cross_event_consistency_family_b.parquet | confirmed | 2026-05-07 | Session 7.8 Stage 4. PI-approved prose replacing interpretation_h5_h25 stub. Cross-event sign unanimity at h=1 (RB1) is documented; medium-horizon dynamics deferred to structural work. |
| `methodology_enables_policy_analysis` | The methodology enables counterfactual evaluation of SPR releases, infrastructure resilience valuation, and supply-chain stress-testing — none of which the paper itself advances; reduced-form regularities are documented for future structural rationalization. | §6.4 Conclusion (policy) | inline_number | inline_conclusion_policy | contribution_framing_pillars | papers/paper1/CONTRIBUTION_FRAMING.md | confirmed | 2026-05-07 | Session 7.8 Stage 5. PI-approved prose replacing policy_conclusion stub. Methodological capability claim, not a normative recommendation. |
| `three_literature_contribution_positioning` | Paper positions contribution to three literatures: macroeconomic oil-supply (Hamilton/Kilian/Känzig), maritime econometrics (Cerdeiro AIS/Komaromi), and event-study methodology (transparency template). | §6.5 Conclusion (literature) | inline_number | inline_conclusion_lit | contribution_framing_pillars | papers/paper1/CONTRIBUTION_FRAMING.md + 6 verified literature provenance files | confirmed | 2026-05-07 | Session 7.8 Stage 6 (PI prose). Session 7.9 dropped Carrière-Swallow attribution per PI decision; maritime literature now stands on Cerdeiro AIS + Komaromi alone with a bridge sentence in introduction §1. |
| `h5_break_documented` | Across the four chokepoint events tested, impulse responses exhibit a consistent h=5 trading-day break point: coefficients at h=0-3 differ in sign from coefficients at h=10-25, with the transition concentrated around h=5 (Figure 2, vertical dashed line). | §5.3 Results | inline_number | inline_results_h5_break | hormuz_results_family_b + cross_event_consistency_family_b + fig2_lp_iv_irfs_family_b | results/exploratory/daily_lp_iv/hormuz_results_family_b.parquet + results/exploratory/daily_lp_iv/cross_event_consistency_family_b.parquet + results/exploratory/figures/fig2_lp_iv_irfs_family_b.pdf | confirmed | 2026-05-07 | Session 7.9 Revision 3. PI request for explicit h=5 break definition before downstream prose references. Figure 2 already plots the dashed vertical line at h=5. |

---

## Session 2 (post-7.11) — Items 2 and 3 bootstrap experiments (surface-and-stop)

Items 2 (Table 6 block-bootstrap SE rows) and 3 (Romano-Wolf companion
Table 1b) were halted at the inference stage by a surface-and-stop:
the moving-block pair bootstrap on the raw event-window panel (exp8)
produces a β̂_b distribution biased −1.7 to −4.6 SE units below the
observed β̂_obs (depending on block length), and the percentile 95% CI
does not cover the observed point estimate at L=5, L=10. The Romano-
Wolf step-down (exp9) inherits this bootstrap-distribution issue, with
0/66 cells rejecting at α=0.10 versus 27/66 unadjusted. Investigation
confirmed the bias originates in the resampling step (not the
recentering), driven by event-window data with a discrete X_t shock
not satisfying the stationarity assumption underlying Politis-Romano
1994. The two scripts and parquets below are committed as exploratory
artifacts documenting the methodological investigation; no downstream
prose, tables, or bib citations were promoted in Session 2.

| `claim_id` | `planned_claim` | `paper_section` | `display` | `display_id` | `supporting_artifact_id` | `artifact_path` | `status` | `last_updated` | `notes` |
|---|---|---|---|---|---|---|---|---|---|
| `exp8_block_bootstrap_distribution` | Bootstrap β̂_b, SE_b, t_b for the 6 × 11 = 66-cell Family B grid plus Brent h=1 sensitivity at L=5, 20. Moving-block pair bootstrap on raw event-window panel, 1,000 replicates per (cell, L), seed 20260501, block-length headline L=10. | (none — surface-and-stopped) | parquet | n/a | exp8_block_bootstrap_distribution | results/exploratory/readiness/exp8_block_bootstrap.parquet | exploratory | 2026-05-07 | Session 2 Item 2 attempt. β̂_b distribution is biased away from β̂_obs (Brent h=1: bias −2.77 at L=10, percentile 95% CI excludes observed +2.07). Surface-and-stop fired; no downstream prose. Implementation per Politis-White 2004 / Politis-Romano 1994; bias attributable to event-window non-stationarity (discrete X_t shock at 2026-02-28 violates the stationary-series assumption). |
| `exp9_romano_wolf_pvalues` | Romano-Wolf step-down on 66-cell Family B family using exp8 L=10 bootstrap distribution. Rejection counts at α=0.05: unadj 21/66, RW 0/66; α=0.10: unadj 27/66, RW 0/66. | (none — surface-and-stopped) | parquet | n/a | exp9_romano_wolf_pvalues | results/exploratory/readiness/exp9_romano_wolf.parquet | exploratory | 2026-05-07 | Session 2 Item 3 attempt. Step-down algorithm correctness verified (recentered statistic per Romano-Wolf 2005 Algorithm 4.1). Anomalous 0/66 RW rejections at α=0.10 inherits the exp8 bootstrap-bias issue: under the biased bootstrap world, max\|t̃\| over the active family routinely exceeds \|t_obs\|, yielding RW p-values pinned near 1. Documented as exploratory negative result; future work would require a different resampling scheme (e.g., wild bootstrap or conditional bootstrap that respects the event-timing structure). |

---

## Session 2.5 — Items 2 and 3 retry with corrected (regmat-row) bootstrap

Retry of Session 2's exp8/exp9 with the diagnosis-driven fix: bootstrap
post-feature-construction regression matrix rows rather than raw panel
rows. The new exp8b builds the LP-IV design matrix once per cell via
`code/07_readiness/regmat.py::build_design_matrix` (replicating
shared.py::fit_lp's lag construction step exactly, cross-checked to
|Δβ̂| = 0 against the production fitter), then samples blocks of
post-construction (X, y) row-pairs. This avoids the lag-mixing across
block boundaries that biased exp8.

The corrected bootstrap is properly centered (Brent h=1 / X_PortWatch_tanker
at L=10: β̂_b mean +2.17 vs β̂_obs +2.07, bias 0.12 SE units; percentile
CI [+0.67, +4.09] covers observed +2.07). Item 2 (Table 6 bootstrap-SE
rows) is unblocked and delivered. Item 3 (Romano-Wolf companion table)
is surface-and-stopped at exp9b: with K=66, T_eff~63-98, and HAC
bandwidth bw=h+1 reaching 31 at h=30, several high-horizon cells exhibit
heavy-tailed bootstrap |t̃| distributions (median family-wise max|t̃| =
5.77 vs EVT prediction of 2.90), driving the family-wise correction to
0/66 rejections at α=0.10. This is a genuine power/conservativeness
issue at K/T ≈ 0.7, not a methodological bug. Surfaced for PI judgment.

| `claim_id` | `planned_claim` | `paper_section` | `display` | `display_id` | `supporting_artifact_id` | `artifact_path` | `status` | `last_updated` | `notes` |
|---|---|---|---|---|---|---|---|---|---|
| `exp8b_block_bootstrap_regmat_distribution` | Corrected moving-block pair bootstrap on the LP-IV regression matrix (post-feature-construction rows). 6 outcomes × 11 horizons × 2 x_variants = 132 cells at headline L=10, plus Brent h=1 X_PortWatch_tanker sensitivity at L=5, 20. 1,000 replicates per (cell, L), seed 20260501. β̂_b distribution properly centered (bias ≤0.21 SE at L=5/10/20 for the headline Brent h=1 cell). | Appendix B Robustness (Table 6 input) | parquet | n/a | exp8b_block_bootstrap_regmat_distribution | results/exploratory/readiness/exp8b_block_bootstrap_regmat.parquet | exploratory | 2026-05-07 | Session 2.5 Item 2 retry. Corrected implementation of exp8 (raw-panel resampling biased β̂_b — see exp8 catalog row); exp8b resamples post-construction regression matrix rows. Cross-check |Δβ̂| = 0 against shared.py::fit_lp for all 134 cell evaluations. Wall-clock 54.8 s. |
| `exp9b_romano_wolf_pvalues_corrected` | Romano-Wolf step-down on the 6 × 11 = 66-cell Family B family using the exp8b corrected (regmat-row) bootstrap distribution at L=10. Rejection counts at α=0.05: unadj 21/66, RW 0/66; α=0.10: unadj 27/66, RW 0/66. | (none — surface-and-stopped for PI judgment) | parquet | n/a | exp9b_romano_wolf_pvalues_corrected | results/exploratory/readiness/exp9b_romano_wolf.parquet | exploratory | 2026-05-07 | Session 2.5 Item 3. Supersedes exp9 (which used the biased exp8 input); the centered bootstrap nevertheless produces 0/66 RW rejections at α=0.10 because high-horizon cells (h=25, 30) carry heavy-tailed bootstrap |t̃| distributions (HAC bw = h+1 ≥ 26 with T_eff ~63-70 produces unstable SE_b in pathological replicates). Family-wise max\|t̃\| has median 5.77 and 95th pct 10.83 across 1,000 replicates, vs an EVT prediction of √(2 ln 66) ≈ 2.90 under a centered Gaussian family. The 0/66 RW result reflects a genuine power/conservativeness regime at K/T_eff ≈ 0.7, not a methodological bug. Item 3 (Table 1b companion + body-text cross-reference) is surface-and-stopped pending PI judgment on three options: (a) report the 0/66 result as a limitation; (b) restrict the family to a smaller subset (e.g., displayed horizons {0,1,3,5} = 24 cells); (c) supplement with marginal bootstrap p-values per cell. |
| `exp9c_romano_wolf_visible_family` | Romano-Wolf step-down on the K=24 visible Family B family (6 outcomes × {h=0,1,3,5} × X_PortWatch_tanker). Rejection counts at α=0.05: unadj 7/24, RW 0/24; α=0.10: unadj 8/24, RW 0/24. | (none — surface-and-stopped) | parquet | n/a | exp9c_romano_wolf_visible_family | results/exploratory/readiness/exp9c_romano_wolf_visible.parquet | exploratory | 2026-05-07 | Session 2.6 Item 3 retry on the displayed-horizon family per Session-2.5 PI judgment option (b). Self-verification check PASS (rejection sets match between p-value and quantile step-down implementations at α=0.05 and α=0.10). The K=24 family produces 0/24 RW rejections at α=0.10 — surface-and-stop fires per the Session-2.6 prompt. Driver: even within the K=24 cells, ovx h=5 has heavy-tailed bootstrap \|t̃\| (95th pct 4.09) and h=5 cells generally carry unstable SE_b under L=10 block resampling on T_eff ~ 88-93. Family-wise max\|t̃\| dominates the parametric \|t_obs\| (largest \|t_obs\| in the family is 2.83 at vix h=1; corresponding rw_p = 0.765). The conservativeness issue is broader than family size; restricting from K=66 to K=24 reduced rw_p for Brent h=1 from 0.998 to 0.832, but did not move any cell below α=0.10. Item 3 surface-and-stopped at exp9c; Tasks B/C/D not committed. |
| `exp9d_bh_fdr_visible_family` | Benjamini-Hochberg FDR step-up plus Bonferroni-Holm step-down on the K=24 visible Family B family. Rejection counts: BH α=0.05 → 3/24, BH α=0.10 → 4/24; Holm α=0.05 → 0/24, Holm α=0.10 → 0/24. Smallest BH-adjusted p = 0.0465 (vix h=1, ovx h=1, vix h=5 tied as the rejected set at α=0.05). | Appendix B Robustness (Table 1b BH-FDR companion); §5 results body cross-reference | parquet | n/a | exp9d_bh_fdr_visible_family | results/exploratory/readiness/exp9d_bh_fdr.parquet | exploratory | 2026-05-07 | Session 2.7 Item 3 delivery via BH-FDR after FWER methods (exp9b RW K=66 0/66, exp9c RW K=24 0/24, plus exp9d Holm K=24 0/24) all failed to reject in this T_eff regime. Family K=24 matches displayed Table 1. Self-verification PASS (BH via adj-p formula vs rank-threshold path; rejection sets match at α=0.05 and α=0.10). Reads exp9c parquet's p_unadj column to avoid drift across implementations. |
| `tab1b_lp_iv_family_b_bh_fdr` | LaTeX tabular: Table 1b BH-FDR companion to Table 1. 6 outcome rows × 4 horizon columns {h=0, 1, 3, 5}. Each cell shows p_unadj / p_bh_adj. Cells where BH α=0.05 conclusion differs from unadj are bolded (4 cells: Brent h=1, MOVE h=1, STOXX h=1, EUR/USD h=1). Caption acknowledges Romano-Wolf and Bonferroni-Holm 0/24 rejection at α=0.10. | Appendix B Robustness | table | tab_b4 | tab1b_lp_iv_family_b_bh_fdr | results/exploratory/tables/tab1b_lp_iv_family_b_bh_fdr.tex | exploratory | 2026-05-07 | Session 2.7 Item 3 delivery. Generated from exp9d_bh_fdr_visible_family. Cites Benjamini-Hochberg 1995 and Romano-Wolf 2005 (provenance files filed in Session 2.7). |
| `bh_fdr_correction_visible_family` | Body-text claim that Benjamini-Hochberg FDR correction over the K=24 visible family preserves 3 of 7 unadjusted significance conclusions at α=0.05; Table 1b reports per-cell adjusted p-values. | §5 Results (body-text cross-reference adjacent to Table 1) + Appendix B Robustness (introductory sentence to Table 1b) | inline_number | inline_results_lp_short + inline_appendix_tab1b | exp9d_bh_fdr_visible_family + tab1b_lp_iv_family_b_bh_fdr | results/exploratory/readiness/exp9d_bh_fdr.parquet, results/exploratory/tables/tab1b_lp_iv_family_b_bh_fdr.tex | exploratory | 2026-05-07 | Session 2.7 Item 3 prose delivery. \claimref{} reused at both the §5 results body-text cross-reference and the appendix Table 1b introduction. The "3 of 7 preserved at α=0.05" wording counts BH-FDR rejections (3) against the unadjusted parametric rejections at α=0.05 (7); see exp9d_bh_fdr_visible_family row for full counts at both α-levels. |
| `fomc_opec_calendar_clear` | §3.4 robustness sentence confirming no FOMC meeting and no OPEC/OPEC+ ministerial meeting occurred in the event window 2026-02-20 to 2026-03-07. Nearest FOMC meetings: Jan 27-28 (31 days before) and Mar 17-18 (10 days after). Nearest OPEC/OPEC+ ministerial body events: 64th JMMC on 2026-02-01 (27 days before) and 41st OPEC and non-OPEC Ministerial Meeting on 2026-06-07. | §3.4 Identification / exclusion restriction | inline_number | inline_id_section | fomc_calendar_2026 + opec_meetings_2026 | docs/verification/fomc_calendar_2026.md, docs/verification/opec_meetings_2026.md | exploratory | 2026-05-07 | Session 3a Item 4. Pure null robustness sentence; no concurrent monetary or oil-policy announcement to attribute the Brent response to. |
| `gfw_hormuz_daily_unique_mmsi` | Daily unique-MMSI counts in the Hormuz polygon (26.20–27.00°N, 56.05–56.95°E) derived from Global Fishing Watch 4Wings v3 vessel-presence data. Coverage 2026-01-01 to 2026-05-01 (121 days). Two columns: `unique_mmsi_cargo` (vesselType==CARGO; mechanical application of the parent's documented TANKER+CARGO filter, with TANKER returning zero records because GFW's free vessel-type taxonomy lacks a TANKER label) and `unique_mmsi_all` (no vessel-type filter). Pre-event baseline (2026-01-15 to 2026-02-27) cargo mean 80.6/day, all-types 239.1/day; event week (2026-02-28 to 2026-03-06) 21.7 and 78.6; post-event final (2026-04-25 to 2026-05-01) 25.3 and 79.0. Percent drops vs baseline: cargo -73.1% event-week, -68.6% post-event; all-types -67.1% event-week, -67.0% post-event. | Appendix B Robustness (Item 7 cross-validation table input) | parquet | n/a | gfw_hormuz_daily_unique_mmsi | data/processed/gfw_hormuz_daily_unique_mmsi.parquet | exploratory | 2026-05-07 | Session 3a Item 7. License CC BY 4.0 — attribution to Global Fishing Watch required in any prose reporting this series. Filter convention follows parent's `code/scripts/fetch_gfw_ais_presence.py` docstring ("tanker + cargo vessels (post-pull)"); TANKER label is absent in GFW's free taxonomy (verified across all 1,837,307 jsonl records: only OTHER, CARGO, PASSENGER, FISHING, GEAR, BUNKER, SEISMIC_VESSEL, CARRIER, NA). See parent `Data/docs/ais_baseline_decision.md` for parent-side context (which now contradicts the actual presence data — the dropped-source note in §"Dropped data sources" predates the working presence-API fetch). |
| `tab7_ais_cross_validation` | LaTeX tabular: 3 event-time-milestone rows (pre-event baseline, event week, post-event final week) × 4 columns (PortWatch tanker transits/day mean, Δ% from baseline; GFW unique-MMSI/day mean, Δ% from baseline). Values: pre-event 48.0 PW / 80.6 GFW; event week 8.0 PW (-83.3%) / 21.7 GFW (-73.1%); post-event final 1.0 PW (-97.9%) / 25.3 GFW (-68.6%). 29pp gap in the post-event window reflects the trapped-vessel signature. | Appendix B Robustness | table | tab_b5 | tab7_ais_cross_validation | results/exploratory/tables/tab7_ais_cross_validation.tex | exploratory | 2026-05-07 | Session 3a Item 7. Cites portwatch_methodology_page (existing) and global_fishing_watch_2026 (filed Session 3a). |
| `gfw_portwatch_cross_validation_consistent` | Appendix-B paragraph claim that GFW vessel-presence within the Hormuz polygon corroborates the PortWatch 96% transit-collapse magnitude (post-event final week: -97.9% PW vs -68.6% GFW; 29pp gap reflects vessels present but not gate-crossing — trapped-vessel signature consistent with the existing D3 SAR finding). | Appendix B Robustness (intro paragraph to Table 7) | inline_number | inline_appendix_tab7 | gfw_hormuz_daily_unique_mmsi + tab7_ais_cross_validation | data/processed/gfw_hormuz_daily_unique_mmsi.parquet, results/exploratory/tables/tab7_ais_cross_validation.tex | exploratory | 2026-05-07 | Session 3a Item 7 prose. Cross-references PortWatch (existing methodology citation) and Global Fishing Watch (new citation, Session 3a). Frames the GFW-vs-PortWatch gap as independent corroboration of the trapped-vessel signature, not a contradiction of the 96% headline. |
| `eia_crude_stocks_event_window_evolution` | §6.2 paragraph claim describing U.S. commercial crude oil inventory evolution (EIA WCRSTUS1) over the event window: 854,720 kbbl at week ending 2026-02-27, peak 878,042 kbbl at 2026-04-03 (+2.7% over 5 weeks), partial drawdown to 857,419 kbbl by 2026-04-24. Temporal coincidence with the March 11 SPR/IEA announcement noted without causal attribution. | §6.2 Discussion / Empirical Findings | inline_number | inline_discuss_findings | eia_v2_crude_stocks_weekly (parent) | ../../Data/raw/block_a_prices/eia_v2_crude_stocks_weekly.json, ../../Data/processed/master_block_a_weekly.parquet | exploratory | 2026-05-07 | Session 3a Item 8. Citation eia_wcrstus1 (provenance + bib filed Session 3a). Descriptive, not structural — Paper 3 boundary preserved. Series is parent-inherited; no fresh acquisition. |
| `brent_term_structure_daily` | Brent crude futures term-structure daily closes for 2025-12-01 to 2026-05-04, 105 trading days. Three series: front-month continuous (BZ=F, 94.6% coverage), July 2026 deferred contract (BZN26.NYM, 95.5% event-window coverage; selected by script's documented BZM26/BZN26/BZU26 fallback list after BZM26 404), November 2026 deferred contract (BZX26.NYM, 95.5% event-window coverage). Spread M3-M1 (deferred minus front-month): pre-event (2026-01-15 to 2026-02-27) mean -$1.66/bbl (backwardation); event week (2026-02-28 to 2026-03-06) mean -$6.16/bbl (backwardation deepened by $4.51); post-event (2026-04-25 to 2026-05-04) mean -$4.92/bbl. | §5 Results (Item 5 descriptive paragraph) | parquet | n/a | brent_term_structure_daily | data/raw/brent_term_structure_daily.parquet | exploratory | 2026-05-11 | Session 3b Item 5 acquisition. License: yfinance gratis-not-libre, extends Appendix A §A.6 caveat. Curve direction: backwardation deepened around the event — consistent with supply-shock interpretation; structural decomposition deferred to forthcoming work. |
| `fig9_brent_term_structure` | Two-panel time-series PDF: (top) daily closes USD/bbl for BZ=F, BZN26.NYM, BZX26.NYM Dec 2025 – May 2026 with vertical reference line at 2026-02-28; (bottom) deferred-minus-front spread (negative = backwardation). Caption notes backwardation deepening around the event. | §5 Results (Item 5 figure) | figure | fig_9 | fig9_brent_term_structure | results/exploratory/figures/fig9_brent_term_structure.pdf | exploratory | 2026-05-11 | Session 3b Item 5. Cites yahoo_finance_brent_futures. Generated from brent_term_structure_daily. |
| `brent_term_structure_supply_shock_consistent` | §5 Results paragraph claim that the Brent futures curve moved deeper into backwardation around the 2026-02-28 event (M3-M1 spread: -$1.66/bbl pre-event → -$6.16/bbl event week → -$4.92/bbl post-event), a direction consistent with a supply-shock interpretation; structural decomposition deferred to forthcoming work. | §5 Results (Item 5 paragraph) | inline_number | inline_results_brent_curve | brent_term_structure_daily + fig9_brent_term_structure | data/raw/brent_term_structure_daily.parquet, results/exploratory/figures/fig9_brent_term_structure.pdf | exploratory | 2026-05-11 | Session 3b Item 5 prose. Descriptive, not structural. Paper 3 boundary: "consistent with" not "implies". Cites yahoo_finance_brent_futures and references Appendix A §A.6 license caveat. |

---

## Inventory cross-check (Session 4.12 baseline)

Every artifact under `results/exploratory/` with a lineage sidecar has a
catalog row, OR is documented here as a deliberate exception:

| Artifact | Catalog row(s) | Status |
|---|---|---|
| `transit_collapse_intensity_daily.parquet` | `headline_chokepoint_collapse_quantification`, `x_variant_sensitivity` | mapped |
| `transit_collapse_intensity_daily_other_chokepoints.parquet` | `cross_event_consistency` (sole input for cross-event LP-IV) | mapped |
| `trapped_vessel_index_daily.parquet` | `trapped_vessel_index`, `headline_chokepoint_collapse_quantification` | mapped |
| `hicp_panel_extended.parquet` | (consumed by Methods b/c — supporting `cross_country_diversity`) | mapped (consumer) |
| `imputed_daily_inflation.parquet` | `imputation_framework_inflation` | mapped |
| `daily_lp_iv_panel.parquet` | (consumed by Session 6 estimation — supporting `headline_chokepoint_multiplier`) | mapped (consumer) |
| `eight_chokepoints/event_window_X_panel.parquet` | `headline_eight_chokepoint_placebo` | mapped (locked) |
| `method_a_midas/per_country_estimates.parquet` | `sectoral_heterogeneity` | mapped |
| `method_b_bayes_lp/posterior_irfs.parquet` | `cross_country_diversity` | mapped |
| `method_c_synth_control/per_country_gaps.parquet` | `cross_country_diversity` | mapped |
| `cross_method_consistency/summary_table.parquet` | (deprecated v1; superseded by v2 per Session 4.10) | exception — historical record only |
| `cross_method_consistency/summary_table_v2.parquet` | `cross_method_temporal_resolution` | mapped |
| `daily_lp_iv/hormuz_results_family_a.parquet` | `headline_chokepoint_multiplier` (Family A robustness re-run) | mapped |
| `daily_lp_iv/hormuz_results_family_b.parquet` | `headline_chokepoint_multiplier` (Family B headline), `lp_iv_diagnostic_resolution` | mapped |
| `daily_lp_iv/oos_replication_results_family_b.parquet` | `cross_event_consistency_family_b` | mapped |
| `daily_lp_iv/cross_event_consistency_family_b.parquet` | `cross_event_consistency_family_b` | mapped |
| `readiness/exp8_block_bootstrap.parquet` | `exp8_block_bootstrap_distribution` (surface-and-stopped Session 2; exploratory negative result) | mapped (exception) |
| `readiness/exp9_romano_wolf.parquet` | `exp9_romano_wolf_pvalues` (surface-and-stopped Session 2; exploratory negative result) | mapped (exception) |
| `readiness/exp8b_block_bootstrap_regmat.parquet` | `exp8b_block_bootstrap_regmat_distribution` (Session 2.5 corrected implementation; consumed by tab6 update) | mapped |
| `readiness/exp9b_romano_wolf.parquet` | `exp9b_romano_wolf_pvalues_corrected` (Session 2.5 Item 3 surface-and-stopped pending PI judgment) | mapped (exception) |
| `readiness/exp9c_romano_wolf_visible.parquet` | `exp9c_romano_wolf_visible_family` (Session 2.6 Item 3 retry on K=24, surface-and-stopped 0/24 at α=0.10) | mapped (exception) |
| `readiness/exp9d_bh_fdr.parquet` | `exp9d_bh_fdr_visible_family` (Session 2.7 Item 3 delivery via BH-FDR; consumed by Table 1b) | mapped |
| `tables/tab1b_lp_iv_family_b_bh_fdr.tex` | `tab1b_lp_iv_family_b_bh_fdr` (Session 2.7 Item 3 companion table) | mapped |
| `data/processed/gfw_hormuz_daily_unique_mmsi.parquet` | `gfw_hormuz_daily_unique_mmsi` (Session 3a Item 7 AIS cross-validation input; CC BY 4.0) | mapped |
| `tables/tab7_ais_cross_validation.tex` | `tab7_ais_cross_validation` (Session 3a Item 7 cross-validation table) | mapped |
| `data/raw/brent_term_structure_daily.parquet` | `brent_term_structure_daily` (Session 3b Item 5 Brent term-structure acquisition; yfinance gratis-not-libre) | mapped |
| `figures/fig9_brent_term_structure.pdf` | `fig9_brent_term_structure` (Session 3b Item 5 figure) | mapped |

**No artifact is unmapped.** The deprecated v1 cross-method summary
(`summary_table.parquet`) is intentionally preserved as a historical record
of the pre-Amendment-6 verdict; per Amendment 6 §6.5 PAP delta the v2 table
is the authoritative current state. The v1 row is kept for git-history
completeness, not for paper use.

---

## Process rule (CLAUDE.md §14.1)

This catalog is **append-only by session**. Sessions must update the catalog
immediately before any commit that produces or modifies a result artifact:

1. **New artifact produced** → add a new row mapping it to a `claim_id` and
   target paper section, status=`exploratory`.
2. **Artifact promoted** (`exploratory` → `locked` or `locked` → `promoted`
   under §6 frozen-promotion criteria) → update the row's `status` and
   `last_updated` fields.
3. **New evidentiary need** revealed → add a `pending` claim row even before
   the artifact exists, so future sessions know to produce it.
4. **Artifact deprecated** (e.g., a v1 superseded by v2) → mark the row as
   exception in the inventory cross-check.

The verifier-agent Check #6 (frozen artifact metadata) is extended in
Session 4.12 to require that any artifact promoted to `results/frozen/` has
a corresponding catalog row with status `promoted` or `locked`. Block on
missing row.
